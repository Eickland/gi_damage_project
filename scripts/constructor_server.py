#!/usr/bin/env python3
"""HTTP-микросервис конструктора отрядов.

    python -m scripts.constructor_server
    python -m scripts.constructor_server --port 8091

Эндпоинты:
    GET  /health          — живость и число отрядов;
    GET  /catalog         — список отрядов;
    GET  /catalog?team=ID — опции выбранного отряда;
    POST /card            — {team, characters:{...}} ->
                            {summary_html, summary_css, card, warnings}.

Сервер не отдаёт готовую страницу: Go-сервер gi_web получает HTML/CSS
обычной карточки (``gi_damage.visual.cards.render_card``) и JSON подробной
боевой карточки.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing
import sys
import time
import traceback
from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor, TimeoutError as FutureTimeout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore, Lock
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.visual.constructor import build_card, catalog_team
from gi_damage.teams.catalog import card_slugs
from scripts.paths import LIYUE_DIR, STAR_TEAMS_DIR


DEFAULT_CARDS = (
    STAR_TEAMS_DIR / "star_teams_combat_cards.json",
    LIYUE_DIR / "liyue_combat_cards.json",
)
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8091

_pool_lock = Lock()


def _child_limits(cpu_seconds: int, memory_mb: int) -> None:
    """Жёсткие лимиты ОС для дочернего процесса-вычислителя."""
    try:
        import resource
    except ImportError:  # Windows: лимиты задаёт контейнер
        return
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
        if memory_mb > 0:
            limit = memory_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    except (ValueError, OSError):
        pass


def _new_pool(max_workers: int, cpu_seconds: int, memory_mb: int) -> ProcessPoolExecutor:
    return ProcessPoolExecutor(
        max_workers=max_workers,
        mp_context=multiprocessing.get_context("spawn"),
        initializer=_child_limits,
        initargs=(cpu_seconds, memory_mb),
    )


def _warmup() -> bool:
    # При spawn дочерний процесс заново импортирует модуль; прогреваем
    # импорт карточки до первого пользовательского запроса.
    from gi_damage.visual.constructor import build_card as _build  # noqa: F401
    return True


def _load_team_index_file(path: str | Path) -> list[dict]:
    file = Path(path)
    if not file.is_file():
        return []
    data = json.loads(file.read_text(encoding="utf-8"))
    return [
        {
            "id": team["id"],
            "name": team["name"],
            "short_name": team.get("short_name") or team["name"],
            "characters": [
                character["name"]
                for character in team.get("characters", [])
                if character.get("name")
            ],
        }
        for team in data.get("teams", [])
        if team.get("id") and team.get("name")
    ]


def load_team_index(paths) -> list[dict]:
    """Список уже посчитанных отрядов: id + имя для выпадающего списка.

    ``paths`` — один JSON или несколько (например, звёздные + Ли Юэ).
    """
    if isinstance(paths, (str, Path)):
        paths = [paths]
    out: list[dict] = []
    seen: set[str] = set()
    for path in paths:
        for row in _load_team_index_file(path):
            if row["id"] not in seen:
                seen.add(row["id"])
                out.append(row)
    if out:
        return out
    # Резервный вариант: все звёздные отряды из каталога, даже если карточки
    # ещё не собраны. Именами будут id папок.
    try:
        return [{"id": team_id, "name": team_id} for team_id in card_slugs()]
    except Exception:
        return []


class ComputeMetrics:
    """Счётчики Prometheus для конструктора."""

    buckets = (0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 8.0)

    def __init__(self):
        self._lock = Lock()
        self.results: dict[str, int] = {}
        self.duration_sum = 0.0
        self.duration_count = 0
        self.bucket_counts = [0] * (len(self.buckets) + 1)
        self.cache_hits = 0
        self.teams = 0

    def record(self, result: str, seconds: float = 0.0) -> None:
        with self._lock:
            self.results[result] = self.results.get(result, 0) + 1
            if result in ("ok", "timeout", "error"):
                self.duration_sum += seconds
                self.duration_count += 1
                for i, le in enumerate(self.buckets):
                    if seconds <= le:
                        self.bucket_counts[i] += 1
                self.bucket_counts[-1] += 1

    def hit(self) -> None:
        with self._lock:
            self.cache_hits += 1

    def render(self) -> str:
        with self._lock:
            lines = [
                "# HELP constructor_requests_total Запросы конструктора по результату.",
                "# TYPE constructor_requests_total counter",
            ]
            for result, count in sorted(self.results.items()):
                lines.append(
                    f'constructor_requests_total{{result="{result}"}} {count}')
            lines += [
                "# HELP constructor_cache_hits_total Попадания в кэш карточек.",
                "# TYPE constructor_cache_hits_total counter",
                f"constructor_cache_hits_total {self.cache_hits}",
                "# HELP constructor_compute_duration_seconds Длительность расчёта.",
                "# TYPE constructor_compute_duration_seconds histogram",
            ]
            for i, le in enumerate(self.buckets):
                lines.append(
                    f'constructor_compute_duration_seconds_bucket{{le="{le:g}"}} '
                    f"{self.bucket_counts[i]}")
            lines.append(
                f'constructor_compute_duration_seconds_bucket{{le="+Inf"}} '
                f"{self.bucket_counts[-1]}")
            lines += [
                f"constructor_compute_duration_seconds_sum {self.duration_sum:g}",
                f"constructor_compute_duration_seconds_count {self.duration_count}",
                "# HELP constructor_teams Количество отрядов в каталоге.",
                "# TYPE constructor_teams gauge",
                f"constructor_teams {self.teams}",
            ]
            return "\n".join(lines) + "\n"


class CardCache:
    def __init__(self, limit: int = 256):
        self.limit = max(1, limit)
        self._lock = Lock()
        self._data: OrderedDict[str, dict] = OrderedDict()

    def get(self, key: str):
        with self._lock:
            item = self._data.get(key)
            if item is not None:
                self._data.move_to_end(key)
            return item

    def put(self, key: str, value: dict) -> None:
        with self._lock:
            self._data[key] = value
            self._data.move_to_end(key)
            while len(self._data) > self.limit:
                self._data.popitem(last=False)


class Handler(BaseHTTPRequestHandler):
    server_version = "gi-constructor/1.0"
    team_index: list[dict] = []
    cache = CardCache()
    metrics = ComputeMetrics()
    pool: ProcessPoolExecutor | None = None
    pool_factory = None
    slots = BoundedSemaphore(1)
    compute_timeout = 8.0

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _log_calc(self, team: str, selection: dict, result: str,
                  seconds: float, cached: bool = False) -> None:
        payload = {
            "event": "constructor_compute",
            "team": team,
            "characters": len(selection or {}),
            "result": result,
            "duration_ms": round(seconds * 1000, 1),
            "cached": cached,
        }
        print(json.dumps(payload, ensure_ascii=False), flush=True)

    def _send_json(self, payload, status: int = 200, headers=None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    @classmethod
    def reset_pool(cls) -> None:
        """Убить зависший вычислитель и поднять новый."""
        with _pool_lock:
            old = cls.pool
            cls.pool = None
            if old is not None:
                for process in list(getattr(old, "_processes", {}).values()):
                    try:
                        process.terminate()
                    except Exception:
                        pass
                try:
                    old.shutdown(wait=False, cancel_futures=True)
                except Exception:
                    pass
            if cls.pool_factory is not None:
                cls.pool = cls.pool_factory()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json({
                "status": "ok",
                "teams": len(self.team_index),
                "busy": self.slots._value == 0,  # noqa: SLF001
            })
            return
        if parsed.path == "/metrics":
            body = self.metrics.render().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type",
                             "text/plain; version=0.0.4; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/catalog":
            query = parse_qs(parsed.query)
            team_id = (query.get("team") or [""])[0]
            if not team_id:
                self._send_json({"teams": self.team_index})
                return
            try:
                self._send_json(catalog_team(team_id))
            except Exception as exc:
                self._send_json({"error": str(exc)}, 400)
            return
        self._send_json({"error": "not found"}, 404)

    def do_POST(self) -> None:  # noqa: N802
        if urlparse(self.path).path != "/card":
            self._send_json({"error": "not found"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > 2 * 1024 * 1024:
            self._send_json({"error": "пустой или слишком большой запрос"}, 400)
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception as exc:
            self._send_json({"error": f"некорректный JSON: {exc}"}, 400)
            return
        team_id = str(payload.get("team") or "")
        selection = payload.get("characters") or {}
        if not team_id or not isinstance(selection, dict):
            self._send_json({"error": "нужны team и characters"}, 400)
            return

        cache_key = team_id + "|" + json.dumps(selection, sort_keys=True,
                                               ensure_ascii=False)
        started = time.monotonic()
        cached = self.cache.get(cache_key)
        if cached is not None:
            elapsed = time.monotonic() - started
            self.metrics.hit()
            self._log_calc(team_id, selection, "cached", elapsed, True)
            self._send_json(cached)
            return

        # Один тяжёлый расчёт на воркер. Если занят — сразу отказ, без
        # очереди: иначе наплыв пользователей копит память и потоки.
        if not self.slots.acquire(blocking=False):
            self.metrics.record("busy")
            self._log_calc(team_id, selection, "busy", 0.0)
            self._send_json(
                {"error": "конструктор занят, повторите через пару секунд"},
                429, {"Retry-After": "2"},
            )
            return
        try:
            if self.pool is None:
                self.reset_pool()
            future = self.pool.submit(build_card, team_id, selection)
            try:
                result = future.result(timeout=self.compute_timeout)
            except FutureTimeout:
                future.cancel()
                elapsed = time.monotonic() - started
                self.metrics.record("timeout", elapsed)
                self._log_calc(team_id, selection, "timeout", elapsed)
                self.reset_pool()
                self._send_json(
                    {"error": "расчёт превысил лимит времени"},
                    504, {"Retry-After": "5"},
                )
                return
            except ValueError as exc:
                self.metrics.record("invalid")
                self._log_calc(team_id, selection, "invalid",
                               time.monotonic() - started)
                self._send_json({"error": str(exc)}, 400)
                return
            except Exception as exc:
                traceback.print_exc()
                elapsed = time.monotonic() - started
                self.metrics.record("error", elapsed)
                self._log_calc(team_id, selection, "error", elapsed)
                self.reset_pool()
                self._send_json(
                    {"error": f"{type(exc).__name__}: {exc}"}, 500)
                return
        finally:
            self.slots.release()

        elapsed = time.monotonic() - started
        self.metrics.record("ok", elapsed)
        self._log_calc(team_id, selection, "ok", elapsed)
        self.cache.put(cache_key, result)
        self._send_json(result)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--cards", nargs="+", default=list(DEFAULT_CARDS),
                        help="JSON боевых карточек со списком отрядов (можно несколько)")
    parser.add_argument("--cache", type=int, default=128,
                        help="сколько карточек держать в памяти")
    parser.add_argument("--max-concurrent", type=int, default=1,
                        help="одновременных тяжёлых расчётов (по умолчанию 1)")
    parser.add_argument("--compute-timeout", type=float, default=8.0,
                        help="жёсткий таймаут одного расчёта, секунды")
    parser.add_argument("--cpu-seconds", type=int, default=10,
                        help="RLIMIT_CPU для дочернего процесса")
    parser.add_argument("--memory-mb", type=int, default=512,
                        help="RLIMIT_AS для дочернего процесса, МБ (0 — без лимита)")
    args = parser.parse_args()

    Handler.team_index = load_team_index(args.cards)
    Handler.cache = CardCache(args.cache)
    Handler.metrics = ComputeMetrics()
    Handler.metrics.teams = len(Handler.team_index)
    Handler.compute_timeout = args.compute_timeout
    Handler.slots = BoundedSemaphore(max(1, args.max_concurrent))
    Handler.pool_factory = lambda: _new_pool(
        max(1, args.max_concurrent), args.cpu_seconds, args.memory_mb)
    Handler.pool = Handler.pool_factory()
    if not Handler.team_index:
        print("Внимание: список отрядов пуст. Проверьте --cards.", file=sys.stderr)
    try:
        Handler.pool.submit(_warmup).result(timeout=30)
        print("вычислитель прогрет", file=sys.stderr)
    except Exception as exc:
        print(f"прогрев вычислителя не удался: {exc}", file=sys.stderr)

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"конструктор слушает http://{args.host}:{args.port} "
          f"(отрядов: {len(Handler.team_index)}, одновременно: "
          f"{args.max_concurrent}, таймаут: {args.compute_timeout:g} с)",
          file=sys.stderr)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
