"""Общий фильтр по персонажам для больших HTML-отчётов.

Фильтр работает как чек-лист: можно выбрать нескольких персонажей.
Показываются отряды, в которых есть **все** выбранные персонажи.
"""

from __future__ import annotations


FILTER_CSS = """
#char-filter-bar{
  position:sticky;top:0;z-index:50;padding:7px 14px 8px;margin:0 0 10px;
  background:rgba(18,23,30,.96);border-bottom:1px solid #34404d;
  box-shadow:0 4px 14px rgba(0,0,0,.28);font:13px/1.3 system-ui,sans-serif;
  color:#dce6ef;backdrop-filter:blur(6px)
}
#char-filter-top{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:6px}
#char-filter-top b{color:#f0f5fa}
#char-filter-count{font-size:12px;color:#9fb2c5;white-space:nowrap}
#char-filter-bar button{
  font:inherit;color:#e9f1f8;background:#2c3b4b;border:1px solid #455566;
  border-radius:6px;padding:4px 10px;cursor:pointer
}
#char-filter-bar button:hover{background:#374b60}
#char-filter-list{display:flex;flex-wrap:wrap;gap:5px;max-height:92px;overflow:auto}
.char-pill{
  display:inline-flex;align-items:center;gap:4px;padding:3px 8px;
  border:1px solid #405061;border-radius:999px;background:#222d39;
  color:#cbd8e5;cursor:pointer;user-select:none;white-space:nowrap
}
.char-pill:hover{border-color:#67839e;background:#2a3847}
.char-pill input{display:none}
.char-pill b{font-size:10px;font-weight:600;color:#8fa6bb}
.char-pill:has(input:checked){background:#31506c;border-color:#78a8d8;color:#fff}
.char-pill:has(input:checked) b{color:#d8ebff}
[data-filter-block][hidden]{display:none!important}
@media print{#char-filter-bar{display:none!important}}
"""

FILTER_HTML = """
<div id="char-filter-bar">
  <div id="char-filter-top">
    <b>Персонажи:</b>
    <button id="char-filter-reset" type="button">Сбросить</button>
    <span id="char-filter-count"></span>
  </div>
  <div id="char-filter-list"></div>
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
  const blocks = Array.from(document.querySelectorAll('[data-filter-block]'));
  const counts = new Map();
  for(const b of blocks){
    for(const n of new Set((b.dataset.chars || '').split('|'))){
      if(n) counts.set(n, (counts.get(n) || 0) + 1);
    }
  }
  for(const [n, c] of Array.from(counts.entries()).sort((a,b)=>a[0].localeCompare(b[0],'ru'))){
    const label = document.createElement('label');
    label.className = 'char-pill';
    label.title = n + ': ' + c + ' отрядов';
    const cb = document.createElement('input');
    cb.type = 'checkbox'; cb.value = n;
    const span = document.createElement('span'); span.textContent = n;
    const b = document.createElement('b'); b.textContent = c;
    label.append(cb, span, b);
    list.appendChild(label);
  }
  function selected(){
    return new Set(Array.from(list.querySelectorAll('input:checked'), e=>e.value));
  }
  function apply(){
    const who = selected();
    let shown = 0;
    for(const b of blocks){
      const chars = new Set((b.dataset.chars || '').split('|'));
      const ok = Array.from(who).every(n=>chars.has(n));
      b.hidden = !ok;
      if(ok) shown++;
    }
    count.textContent = 'Показано ' + shown + ' из ' + blocks.length +
      (who.size ? ' · выбрано: ' + who.size : '');
    document.querySelectorAll('.group').forEach(g=>{
      g.hidden = !Array.from(g.querySelectorAll('[data-filter-block]')).some(b=>!b.hidden);
    });
    document.querySelectorAll('h2.grp').forEach(h=>{
      let n = h.nextElementSibling, has = false;
      while(n && !n.matches('h2.grp')){
        if(n.matches('[data-filter-block]') && !n.hidden) has = true;
        n = n.nextElementSibling;
      }
      h.hidden = !has;
    });
  }
  list.addEventListener('change', apply);
  reset.addEventListener('click', ()=>{
    list.querySelectorAll('input:checked').forEach(e=>{ e.checked = false; });
    apply();
  });
  document.addEventListener('keydown', e=>{
    if(e.key==='Escape'){
      list.querySelectorAll('input:checked').forEach(x=>{ x.checked = false; });
      apply();
    }
  });
  apply();
})();
</script>
"""
