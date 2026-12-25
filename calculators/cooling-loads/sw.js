const CACHE="cooling-loads-1.14";
const SHELL=["./", "./index.html", "./cooling-loads.html", "./cooling-loads-mobile.html", "./manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-192.png", "icons/maskable-512.png", "icons/apple-touch-icon.png"];
const MEDIA=/\.(mp4|m4v|webm|mov|ogv|mp3|m4a|aac|wav|ogg)(\?.*)?$/i;
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL.map(u=>new Request(new URL(u,self.location.href).href,{cache:"reload"})))))});
self.addEventListener("message",e=>{if(e.data==="SKIP_WAITING")self.skipWaiting()});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.indexOf("cooling-loads-")===0&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  if(e.request.method!=="GET")return;
  const url=new URL(e.request.url);
  if(url.origin!==location.origin||MEDIA.test(url.pathname))return;
  const NET=req=>fetch(req).then(res=>{if(res&&res.ok){const cp=res.clone();caches.open(CACHE).then(c=>c.put(req,cp))}return res});
  if(e.request.mode==="navigate"){
    e.respondWith(NET(e.request).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match("./index.html"))));
    return;
  }
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||NET(e.request)).catch(()=>undefined));
});
