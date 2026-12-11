const CACHE='nsedesk-v1';
const SHELL=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim()});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  // Network first, fall back to cache (so data is fresh online and the app still opens offline)
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();const key=u.pathname.includes('/data/')?new Request(u.origin+u.pathname):e.request;caches.open(CACHE).then(ca=>ca.put(key,c));return r})
    .catch(()=>caches.match(u.pathname.includes('/data/')?new Request(u.origin+u.pathname):e.request).then(r=>r||caches.match('index.html'))));
});
