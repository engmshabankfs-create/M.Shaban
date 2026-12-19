# Patch: small install button in the tool's app bar, old install banner gone.
# Same block as the other tools. Runs identically locally and in CI.
import io, re, sys

STYLE = '<style id="install-icon-css">\n/* install: icon in the top bar instead of the floating banner */\n#swb #swi{ display:none !important; }\n#swb:not(:has(#swu)):not(.inst-open){ display:none !important; }\n#swb.inst-open #swi{ display:flex !important; }\n.inst-wrap{ position:relative; display:none; align-items:center; }\n#btnInstall{ display:inline-flex; align-items:center; justify-content:center; height:33px; width:33px; min-width:33px; padding:0; border:0; border-radius:17px; background:var(--fill,rgba(120,120,128,.12)); color:var(--text,#1c1c1e); cursor:pointer; }\n#btnInstall svg{ width:15px; height:15px; }\n#btnInstall:active{ transform:scale(.95); }\n.inst-tip{ position:absolute; top:calc(100% + 8px); inset-inline-end:0; background:rgba(15,23,42,.95); color:#fff; font:600 11.5px/1.35 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Arial,sans-serif; padding:6px 10px; border-radius:9px; white-space:nowrap; opacity:0; transform:translateY(-3px); pointer-events:none; transition:opacity .12s ease, transform .12s ease; z-index:9; box-shadow:0 6px 18px rgba(0,0,0,.18); }\n.inst-wrap:hover .inst-tip,.inst-wrap:focus-within .inst-tip{ opacity:1; transform:none; }\n@media (max-width:560px){ .inst-tip{ display:none; } }\n</style>\n'

SCRIPT = '<script id="install-icon">\n(function(){\n  var AR=\'\\u064a\\u0645\\u0643\\u0646\\u0643 \\u0627\\u0644\\u062a\\u062b\\u0628\\u064a\\u062a \\u0644\\u0644\\u0639\\u0645\\u0644 \\u0628\\u062f\\u0648\\u0646 \\u0625\\u0646\\u062a\\u0631\\u0646\\u062a\';\n  var EN=\'You can install it to work without internet\';\n  var IK=\'__KEY__\';\n  var PATH=\'__PATH__\';\n  var wrap=null, bip=null;\n  function isAr(){ var h=document.documentElement; return (h.getAttribute(\'lang\')||\'\').toLowerCase().indexOf(\'ar\')===0||h.getAttribute(\'dir\')===\'rtl\'; }\n  function paint(){ var b=document.getElementById(\'btnInstall\'),t=document.getElementById(\'instTip\'); var txt=isAr()?AR:EN; if(t)t.textContent=txt; if(b)b.setAttribute(\'aria-label\',txt); }\n  /* installed state is remembered: set when the app is installed or opened as an app,\n     cleared when the browser offers the install prompt again (= it was uninstalled) */\n  function flag(v){ try{ if(v)localStorage.setItem(IK,\'1\'); else localStorage.removeItem(IK); }catch(x){} }\n  function flagged(){ try{ return localStorage.getItem(IK)===\'1\'; }catch(x){ return false; } }\n  function isStd(){ return !!((window.matchMedia&&(matchMedia(\'(display-mode: standalone)\').matches||matchMedia(\'(display-mode: minimal-ui)\').matches||matchMedia(\'(display-mode: fullscreen)\').matches||matchMedia(\'(display-mode: window-controls-overlay)\').matches))||navigator.standalone===true); }\n  /* browsers that install from the browser menu but never fire beforeinstallprompt (iOS Safari) */\n  function manualOk(){ return (\'standalone\' in navigator); }\n  function showInst(on){ if(isStd()) on=false; if(wrap) wrap.style.display=on?\'inline-flex\':\'none\'; }\n  /* installed apps reported by the browser, kept to THIS tool\'s own path only\n     (several installable tools share the same domain) */\n  function related(){\n    try{\n      if(!navigator.getInstalledRelatedApps||isStd()) return;\n      navigator.getInstalledRelatedApps().then(function(a){\n        var mine=false; (a||[]).forEach(function(x){ var s=((x&&x.url)||\'\')+\' \'+((x&&x.id)||\'\'); if(s.indexOf(PATH)>-1) mine=true; });\n        if(mine){ flag(true); showInst(false); }\n      }).catch(function(){});\n    }catch(x){}\n  }\n  window.addEventListener(\'beforeinstallprompt\',function(e){ if(isStd()) return; bip=e; flag(false); showInst(true); });\n  window.addEventListener(\'appinstalled\',function(){ flag(true); showInst(false); });\n  /* keep the icon right after the theme button (same slot as the HAP tool) */\n  function place(){\n    var bar=document.getElementById(\'appbar\'); if(!bar||!wrap) return;\n    var g=bar.querySelector(\'.ab-end\')||bar;\n    var th=bar.querySelector(\'#btnPrint\')||document.getElementById(\'themeBtn\')||document.getElementById(\'themeToggle\')||bar.querySelector(\'.esp-themebtn\');\n    if(th&&th.parentNode===g){ if(wrap.previousElementSibling!==th) g.insertBefore(wrap,th.nextSibling); }\n    else { if(wrap.parentNode!==g||wrap.nextElementSibling) g.appendChild(wrap); }\n  }\n  function boot(){\n    var bar=document.getElementById(\'appbar\'); if(!bar) return setTimeout(boot,250);\n    if(document.getElementById(\'instWrap\')){ paint(); place(); return; }\n    wrap=document.createElement(\'span\'); wrap.className=\'inst-wrap\'; wrap.id=\'instWrap\';\n    wrap.innerHTML=\'<button type="button" id="btnInstall"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3.5v10.5"/><path d="M8 10.5l4 4 4-4"/><path d="M4.5 17v1.5a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V17"/></svg></button><span class="inst-tip" id="instTip"></span>\';\n    var g=bar.querySelector(\'.ab-end\')||bar;\n    g.appendChild(wrap);\n    if(isStd()){ flag(true); showInst(false); }\n    else if(flagged()&&!bip){ showInst(false); }\n    else if(bip||manualOk()){ showInst(true); }\n    else { showInst(false); }\n    related();\n    wrap.querySelector(\'#btnInstall\').addEventListener(\'click\',function(){\n      var ev=bip;\n      if(ev&&typeof ev.prompt===\'function\'){ try{ ev.prompt(); if(ev.userChoice) ev.userChoice.then(function(c){ bip=null; if(c&&c.outcome===\'accepted\'){ flag(true); showInst(false); } }); return; }catch(x){} }\n      var sb=document.getElementById(\'swb\'); if(sb) sb.classList.add(\'inst-open\');\n      var i=document.querySelector(\'#swi button.i\'); if(i){ try{ i.click(); }catch(x){} }\n    });\n    paint();\n    try{ new MutationObserver(function(){ paint(); place(); }).observe(document.documentElement,{attributes:true,attributeFilter:[\'lang\',\'dir\']}); }catch(x){}\n    try{ new MutationObserver(place).observe(bar,{childList:true,subtree:true}); }catch(x){}\n    var n=0,iv=setInterval(function(){ place(); if(++n>40)clearInterval(iv); },150);\n  }\n  boot();\n})();\n</script>\n'

ANCHOR = '</body>'


def patch(path, key, toolpath):
    s = io.open(path, encoding='utf-8').read()
    if 'id="install-icon"' in s:
        return 'already patched'
    i = s.rfind(ANCHOR)
    if i < 0:
        raise SystemExit('no </body> in ' + path)
    block = STYLE + SCRIPT.replace('__KEY__', key).replace('__PATH__', toolpath)
    s2 = s[:i] + block + s[i:]
    io.open(path, 'w', encoding='utf-8', newline='').write(s2)
    return 'patched +%d bytes' % (len(s2.encode('utf-8')) - len(s.encode('utf-8')))


def bump_sw(path, prefix):
    s = io.open(path, encoding='utf-8').read()
    m = re.search(r'const CACHE="' + prefix + r'-([0-9.]+)";', s)
    if not m:
        return 'cache line not found'
    old = m.group(1)
    parts = old.split('.')
    new = '.'.join(parts[:-1] + [str(int(parts[-1]) + 1)]) if len(parts) > 1 else str(int(old) + 1)
    s2 = s.replace('const CACHE="%s-%s";' % (prefix, old), 'const CACHE="%s-%s";' % (prefix, new), 1)
    io.open(path, 'w', encoding='utf-8', newline='').write(s2)
    return 'cache %s-%s -> %s-%s' % (prefix, old, prefix, new)


if __name__ == '__main__':
    root = sys.argv[1]
    print('esp.html:', patch(root + '/calculators/esp-pwa/esp.html', 'espInstalledApp', '/calculators/esp-pwa/'))
    print('esp-mobile.html:', patch(root + '/calculators/esp-pwa/esp-mobile.html', 'espInstalledApp', '/calculators/esp-pwa/'))
    print('ai/index.html:', patch(root + '/calculators/ai/index.html', 'aiInstalledApp', '/calculators/ai/'))
    print('esp sw.js:', bump_sw(root + '/calculators/esp-pwa/sw.js', 'esp'))
    print('ai sw.js:', bump_sw(root + '/calculators/ai/sw.js', 'ai'))
