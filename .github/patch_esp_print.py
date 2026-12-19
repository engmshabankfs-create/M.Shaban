# Patch: one print button (PDF / Excel) in the ESP app bar, old print cards hidden.
# Runs identically locally and in CI. Touches no calculation code.
import io, re, sys

STYLE = '''<style id="ms-print-css">
/* one print button in the app bar; the old Print PDF / Excel cards are hidden, Reset stays */
.esp-actions .file-button[data-ms-hidden="1"]{ display:none !important; }
#btnPrint{ display:inline-flex; align-items:center; justify-content:center; height:33px; width:33px; min-width:33px; padding:0; border:0; border-radius:17px; background:var(--fill,rgba(120,120,128,.12)); color:var(--text,#1c1c1e); cursor:pointer; }
#btnPrint svg{ width:15px; height:15px; }
#btnPrint:active{ transform:scale(.94); }
.ms-print-ov{ position:fixed; inset:0; z-index:2147483200; background:rgba(0,0,0,.38); -webkit-backdrop-filter:blur(4px); backdrop-filter:blur(4px); display:flex; align-items:flex-end; justify-content:center; opacity:0; pointer-events:none; transition:opacity .18s ease; }
.ms-print-ov.open{ opacity:1; pointer-events:auto; }
@media (min-width:560px){ .ms-print-ov{ align-items:center; } }
.ms-print-sheet{ background:var(--card,#fff); color:var(--text,#1c1c1e); width:100%; max-width:360px; border-radius:20px 20px 0 0; padding:16px 14px 18px; box-shadow:0 -8px 30px rgba(0,0,0,.25); transform:translateY(14px); transition:transform .22s cubic-bezier(.32,.72,0,1); }
@media (min-width:560px){ .ms-print-sheet{ border-radius:18px; } }
.ms-print-ov.open .ms-print-sheet{ transform:none; }
.ms-print-title{ font:800 15px/1.3 -apple-system,system-ui,"Segoe UI",sans-serif; margin:0 2px 10px; }
.ms-print-opt{ display:flex; align-items:center; gap:10px; width:100%; border:0; background:var(--fill,rgba(120,120,128,.12)); color:var(--text,#1c1c1e); border-radius:12px; padding:12px 14px; margin:0 0 8px; font:700 14px/1 -apple-system,system-ui,"Segoe UI",sans-serif; cursor:pointer; text-align:start; }
.ms-print-opt:active{ transform:scale(.98); }
.ms-print-opt svg{ width:17px; height:17px; color:var(--blue,#007aff); flex:none; }
.ms-print-x{ width:100%; border:0; background:transparent; color:var(--secondary,#8a8a8e); font:700 13px/1 -apple-system,system-ui,"Segoe UI",sans-serif; padding:10px; cursor:pointer; }
@media print{ #btnPrint,.ms-print-ov{ display:none !important; } }
</style>
'''

SCRIPT = '''<script id="ms-print-button">
(function(){
  var HID='data-ms-hidden';
  var ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3.5h12V9"/><path d="M6 18H4.5A1.5 1.5 0 0 1 3 16.5v-5A1.5 1.5 0 0 1 4.5 10h15A1.5 1.5 0 0 1 21 11.5v5a1.5 1.5 0 0 1-1.5 1.5H18"/><rect x="6" y="14" width="12" height="6.5" rx="1"/></svg>';
  function isAr(){ var h=document.documentElement; return (h.getAttribute('lang')||'').toLowerCase().indexOf('ar')===0||h.getAttribute('dir')==='rtl'; }
  /* the page's own Print PDF / Excel buttons, found by label in either language */
  function oldButtons(){
    var out={};
    var acts=document.querySelectorAll('.esp-actions');
    for(var i=0;i<acts.length;i++){
      var bs=acts[i].querySelectorAll('.file-button');
      for(var j=0;j<bs.length;j++){
        var t=(bs[j].textContent||'').toLowerCase();
        if(/excel|\\u0625\\u0643\\u0633\\u0644/.test(t)){ if(!out.xls) out.xls=bs[j]; }
        else if(/pdf/.test(t)){ if(!out.pdf) out.pdf=bs[j]; }
      }
    }
    return out;
  }
  function hideOld(){
    var o=oldButtons();
    if(o.pdf) o.pdf.setAttribute(HID,'1');
    if(o.xls) o.xls.setAttribute(HID,'1');
  }
  var btn=null,ov=null;
  function label(){ var b=document.getElementById('btnPrint'); if(!b) return; var t=isAr()?'\\u0637\\u0628\\u0627\\u0639\\u0629':'Print'; b.title=t; b.setAttribute('aria-label',t); }
  function place(){
    var bar=document.getElementById('appbar'); if(!bar||!btn) return;
    var g=bar.querySelector('.ab-end')||bar;
    var th=bar.querySelector('.esp-themebtn');
    if(btn.parentNode!==g) g.appendChild(btn);
    if(th&&th.parentNode===g){ if(btn.previousElementSibling!==th) g.insertBefore(btn,th.nextSibling); }
    else if(btn.nextElementSibling) g.appendChild(btn);
  }
  function closeMenu(){ if(!ov) return; var o=ov; ov=null; o.classList.remove('open'); setTimeout(function(){ if(o.parentNode) o.parentNode.removeChild(o); },200); }
  function openMenu(){
    if(ov){ closeMenu(); return; }
    var ar=isAr();
    ov=document.createElement('div'); ov.className='ms-print-ov';
    ov.innerHTML='<div class="ms-print-sheet" role="dialog" aria-modal="true"><div class="ms-print-title">'+(ar?'\\u0637\\u0628\\u0627\\u0639\\u0629':'Print')+'</div>'
      +'<button type="button" class="ms-print-opt" data-k="pdf">'+ICON+'PDF</button>'
      +'<button type="button" class="ms-print-opt" data-k="xls">'+ICON+'Excel</button>'
      +'<button type="button" class="ms-print-x">'+(ar?'\\u0625\\u0644\\u063a\\u0627\\u0621':'Cancel')+'</button></div>';
    ov.addEventListener('click',function(e){
      if(e.target===ov||(e.target.closest&&e.target.closest('.ms-print-x'))){ closeMenu(); return; }
      var pick=e.target.closest?e.target.closest('[data-k]'):null; if(!pick) return;
      var o=oldButtons(), tgt=o[pick.getAttribute('data-k')];
      closeMenu();
      if(tgt) setTimeout(function(){ try{ tgt.click(); }catch(x){} },80);
    });
    document.body.appendChild(ov);
    requestAnimationFrame(function(){ if(ov) ov.classList.add('open'); });
    document.addEventListener('keydown',function esc(e){ if(e.key==='Escape'){ closeMenu(); document.removeEventListener('keydown',esc); } });
  }
  function build(){
    var bar=document.getElementById('appbar'); if(!bar) return setTimeout(build,250);
    if(document.getElementById('btnPrint')){ btn=document.getElementById('btnPrint'); place(); label(); return; }
    btn=document.createElement('button'); btn.type='button'; btn.id='btnPrint'; btn.className='ab-item ab-round'; btn.innerHTML=ICON;
    btn.addEventListener('click',openMenu);
    (bar.querySelector('.ab-end')||bar).appendChild(btn);
    place(); label(); hideOld();
    try{ new MutationObserver(function(){ place(); label(); }).observe(document.documentElement,{attributes:true,attributeFilter:['lang','dir']}); }catch(x){}
    try{ new MutationObserver(function(){ place(); hideOld(); }).observe(bar,{childList:true,subtree:true}); }catch(x){}
    try{ new MutationObserver(hideOld).observe(document.body,{childList:true,subtree:true}); }catch(x){}
    var n=0,iv=setInterval(function(){ place(); hideOld(); if(++n>40)clearInterval(iv); },150);
  }
  build();
})();
</script>
'''

ANCHOR = '</body>'


def patch(path):
    s = io.open(path, encoding='utf-8').read()
    if 'id="ms-print-button"' in s:
        return 'already patched'
    i = s.rfind(ANCHOR)
    if i < 0:
        raise SystemExit('no </body> in ' + path)
    block = STYLE + SCRIPT
    s2 = s[:i] + block + s[i:]
    io.open(path, 'w', encoding='utf-8', newline='').write(s2)
    return 'patched +%d bytes' % (len(s2.encode('utf-8')) - len(s.encode('utf-8')))


def bump_sw(path):
    s = io.open(path, encoding='utf-8').read()
    m = re.search(r'const CACHE="esp-([0-9.]+)";', s)
    if not m:
        return 'cache line not found'
    old = m.group(1)
    parts = old.split('.')
    new = '.'.join(parts[:-1] + [str(int(parts[-1]) + 1)]) if len(parts) > 1 else str(int(old) + 1)
    s2 = s.replace('const CACHE="esp-%s";' % old, 'const CACHE="esp-%s";' % new, 1)
    io.open(path, 'w', encoding='utf-8', newline='').write(s2)
    return 'cache esp-%s -> esp-%s' % (old, new)


if __name__ == '__main__':
    root = sys.argv[1]
    print('esp.html:', patch(root + '/calculators/esp-pwa/esp.html'))
    print('esp-mobile.html:', patch(root + '/calculators/esp-pwa/esp-mobile.html'))
    print('sw.js:', bump_sw(root + '/calculators/esp-pwa/sw.js'))
