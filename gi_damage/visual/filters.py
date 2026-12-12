"""Общий фильтр по персонажам для больших HTML-отчётов.

Фильтр поддерживает три состояния каждого персонажа:
* включён — отряд должен содержать этого персонажа;
* исключён — отряда с этим персонажем быть не должно;
* не выбран — не влияет.

Состояние живёт в URL (`?inc=Одетта&exc=Алеша`), поэтому ссылку можно
переслать. Дополнительно есть поиск по списку персонажей.
"""

from __future__ import annotations


FILTER_CSS = """
#char-filter-bar{
  position:sticky;top:0;z-index:50;padding:8px 14px 9px;margin:0 0 12px;
  background:rgba(18,23,30,.97);border-bottom:1px solid #34404d;
  box-shadow:0 4px 14px rgba(0,0,0,.28);font:13px/1.35 system-ui,sans-serif;
  color:#dce6ef;backdrop-filter:blur(6px)
}
#char-filter-top{display:flex;gap:8px 12px;align-items:center;flex-wrap:wrap;margin-bottom:7px}
#char-filter-top b{color:#f0f5fa;white-space:nowrap}
#char-filter-search{
  min-width:140px;flex:0 1 200px;padding:4px 8px;border-radius:6px;
  border:1px solid #455566;background:#18212b;color:#e9f1f8;font:inherit
}
#char-filter-search::placeholder{color:#7f95aa}
#char-filter-hint{font-size:12px;color:#8fa6bb}
#char-filter-count{font-size:12px;color:#9fb2c5;white-space:nowrap;margin-left:auto}
#char-filter-bar button{
  font:inherit;color:#e9f1f8;background:#2c3b4b;border:1px solid #455566;
  border-radius:6px;padding:4px 10px;cursor:pointer
}
#char-filter-bar button:hover{background:#374b60}
#char-filter-list{display:flex;flex-wrap:wrap;gap:5px;max-height:112px;overflow:auto}
.char-pill{
  display:inline-flex;align-items:center;gap:5px;padding:3px 9px;
  border:1px solid #405061;border-radius:999px;background:#222d39;
  color:#cbd8e5;cursor:pointer;user-select:none;white-space:nowrap;
  font:inherit;line-height:1.25
}
.char-pill:hover{border-color:#67839e;background:#2a3847}
.char-pill b{font-size:10px;font-weight:600;color:#8fa6bb}
.char-pill[data-state="inc"]{background:#31506c;border-color:#78a8d8;color:#fff}
.char-pill[data-state="inc"] b{color:#d8ebff}
.char-pill[data-state="exc"]{background:#4a252b;border-color:#c76b75;color:#ffd9dd;text-decoration:line-through}
.char-pill[data-state="exc"] b{color:#ffb3bb}
.char-pill[hidden]{display:none!important}
[data-filter-block][hidden]{display:none!important}
@media(max-width:640px){
  #char-filter-bar{padding:7px 10px 8px}
  #char-filter-hint{display:none}
  #char-filter-count{margin-left:0}
  #char-filter-list{max-height:132px}
}
@media print{#char-filter-bar{display:none!important}}
"""

FILTER_HTML = """
<div id="char-filter-bar">
  <div id="char-filter-top">
    <b>Персонажи:</b>
    <input id="char-filter-search" type="search" placeholder="поиск…" autocomplete="off" aria-label="Поиск персонажа">
    <button id="char-filter-reset" type="button">Сбросить</button>
    <span id="char-filter-hint">клик: включить → исключить → сброс</span>
    <span id="char-filter-count" aria-live="polite"></span>
  </div>
  <div id="char-filter-list" role="group" aria-label="Персонажи в отряде"></div>
</div>
"""

FILTER_JS = """
<script>
(function(){
  const bar = document.getElementById('char-filter-bar');
  if(!bar) return;
  const list = document.getElementById('char-filter-list');
  const reset = document.getElementById('char-filter-reset');
  const count = document.getElementById('char-filter-count');
  const search = document.getElementById('char-filter-search');
  const blocks = Array.from(document.querySelectorAll('[data-filter-block]'));

  const counts = new Map();
  for(const block of blocks){
    for(const name of new Set((block.dataset.chars || '').split('|'))){
      if(name) counts.set(name, (counts.get(name) || 0) + 1);
    }
  }

  const state = { inc: new Set(), exc: new Set() };
  const pills = new Map();

  function readURL(){
    const params = new URLSearchParams(location.search);
    state.inc = new Set();
    state.exc = new Set();
    params.getAll('inc').forEach(name => { if(counts.has(name)) state.inc.add(name); });
    params.getAll('exc').forEach(name => { if(counts.has(name)) state.exc.add(name); });
  }

  function writeURL(){
    const params = new URLSearchParams(location.search);
    params.delete('inc');
    params.delete('exc');
    Array.from(state.inc).sort().forEach(name => params.append('inc', name));
    Array.from(state.exc).sort().forEach(name => params.append('exc', name));
    const query = params.toString();
    history.replaceState(null, '', location.pathname + (query ? '?' + query : '') + location.hash);
  }

  function stateOf(name){
    if(state.inc.has(name)) return 'inc';
    if(state.exc.has(name)) return 'exc';
    return '';
  }

  function paint(){
    for(const [name, pill] of pills){
      const value = stateOf(name);
      pill.dataset.state = value;
      pill.setAttribute('aria-pressed', value ? 'true' : 'false');
      const n = counts.get(name) || 0;
      let title = name + ': ' + n + ' отрядов. Нажмите, чтобы включить.';
      if(value === 'inc') title = name + ': включён. Нажмите, чтобы исключить.';
      if(value === 'exc') title = name + ': исключён. Нажмите, чтобы сбросить.';
      pill.title = title;
    }
  }

  function matches(block){
    const chars = new Set((block.dataset.chars || '').split('|'));
    for(const name of state.inc) if(!chars.has(name)) return false;
    for(const name of state.exc) if(chars.has(name)) return false;
    return true;
  }

  function apply(){
    let shown = 0;
    for(const block of blocks){
      const ok = matches(block);
      block.hidden = !ok;
      if(ok) shown++;
    }
    const parts = ['Показано ' + shown + ' из ' + blocks.length];
    if(state.inc.size) parts.push('включено: ' + state.inc.size);
    if(state.exc.size) parts.push('исключено: ' + state.exc.size);
    count.textContent = parts.join(' · ');

    document.querySelectorAll('.group').forEach(group => {
      group.hidden = !Array.from(group.querySelectorAll('[data-filter-block]')).some(b => !b.hidden);
    });
    document.querySelectorAll('h2.grp').forEach(heading => {
      let node = heading.nextElementSibling;
      let has = false;
      while(node && !node.matches('h2.grp')){
        if(node.matches('[data-filter-block]') && !node.hidden) has = true;
        node = node.nextElementSibling;
      }
      heading.hidden = !has;
    });
    writeURL();
  }

  function cycle(name){
    const value = stateOf(name);
    state.inc.delete(name);
    state.exc.delete(name);
    if(value === '') state.inc.add(name);
    else if(value === 'inc') state.exc.add(name);
    paint();
    apply();
  }

  for(const [name, n] of Array.from(counts.entries()).sort((a, b) => a[0].localeCompare(b[0], 'ru'))){
    const pill = document.createElement('button');
    pill.type = 'button';
    pill.className = 'char-pill';
    pill.dataset.char = name;
    pill.setAttribute('aria-pressed', 'false');
    const label = document.createElement('span');
    label.textContent = name;
    const badge = document.createElement('b');
    badge.textContent = n;
    pill.append(label, badge);
    pill.addEventListener('click', () => cycle(name));
    list.appendChild(pill);
    pills.set(name, pill);
  }

  function filterPills(){
    const query = (search.value || '').trim().toLocaleLowerCase('ru');
    for(const [name, pill] of pills){
      pill.hidden = !!query && !name.toLocaleLowerCase('ru').includes(query);
    }
  }

  function resetAll(){
    state.inc.clear();
    state.exc.clear();
    search.value = '';
    filterPills();
    paint();
    apply();
  }

  reset.addEventListener('click', resetAll);
  search.addEventListener('input', filterPills);
  document.addEventListener('keydown', event => {
    if(event.key === 'Escape') resetAll();
  });
  window.addEventListener('popstate', () => {
    readURL();
    paint();
    apply();
  });

  readURL();
  paint();
  filterPills();
  apply();
})();
</script>
"""
