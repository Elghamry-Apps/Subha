const C='subha-1.32.12';
const CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./bg/haram.jpg','./bg/nabawi.jpg','./bg/aqsa.jpg','./bg/nabawi2.jpg','./bg/aqsa2.jpg'];
const EXTRA=['https://cdn.jsdelivr.net/gh/rn0x/hisn_almuslim_json@main/hisn_almuslim.json','https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json','https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/chapters/18.json','https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/chapters/67.json'];
self.addEventListener('install',e=>{e.waitUntil((async()=>{const c=await caches.open(C);await c.addAll(CORE);
  for(const u of EXTRA){try{const old=await caches.match(u);if(old){await c.put(u,old);continue}const r=await fetch(u,{mode:'cors'});if(r.ok)await c.put(u,r)}catch(x){}}
  self.skipWaiting()})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==C)await caches.delete(k);await self.clients.claim()})())});
self.addEventListener('fetch',e=>{
  const req=e.request;if(req.method!=='GET')return;
  // recitation audio is streamed straight from the network (large files + range requests), never cached
  if(req.destination==='audio'||req.headers.get('range')||/mp3quran\.net|\.mp3(\?|$)/.test(req.url))return;
  e.respondWith((async()=>{
    const c=await caches.open(C);
    if(req.mode==='navigate'){
      const net=fetch(req,{cache:'no-cache'}).then(r=>{if(r&&r.ok)c.put('./index.html',r.clone());return r}).catch(()=>null);
      const t=new Promise(ok=>setTimeout(()=>ok(null),3000));
      const r=await Promise.race([net,t]);if(r&&r.ok)return r;
      const hit=await c.match('./index.html');if(hit){e.waitUntil(net);return hit}
      return (await net)||new Response('',{status:504})}
    const hit=await c.match(req,{ignoreSearch:req.mode==='navigate'})||(req.mode==='navigate'?await c.match('./index.html'):null);
    const net=fetch(req).then(r=>{if(r&&(r.ok||r.type==='opaque'))c.put(req,r.clone());return r}).catch(()=>null);
    if(hit){e.waitUntil(net);return hit}
    const r=await net;return r||new Response('',{status:504});
  })());
});
self.addEventListener('notificationclick',e=>{e.notification.close();const u=new URL('./#jumdua',self.registration.scope).href;
  e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws){if('focus' in w){w.postMessage('jumdua');return w.focus()}}return clients.openWindow(u)}))});

self.addEventListener('message',e=>{if(e.data==='ver'&&e.ports&&e.ports[0])e.ports[0].postMessage(C)});
