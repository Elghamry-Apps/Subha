const C='subha-1.51.1';
const CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./bg/haram.jpg','./bg/nabawi.jpg','./bg/aqsa.jpg','./bg/nabawi2.jpg','./bg/aqsa2.jpg','./asbab.js','./surnames.js'];
const EXTRA=['https://cdn.jsdelivr.net/gh/rn0x/hisn_almuslim_json@main/hisn_almuslim.json','https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json','https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/chapters/18.json','https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/chapters/67.json'];
self.addEventListener('install',e=>{e.waitUntil((async()=>{const c=await caches.open(C);await c.addAll(CORE);
  for(const u of EXTRA){try{const old=await caches.match(u);if(old){await c.put(u,old);continue}const r=await fetch(u,{mode:'cors'});if(r.ok)await c.put(u,r)}catch(x){}}
  self.skipWaiting()})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==C&&k!=='subha-audio'&&!k.startsWith('aud|'))await caches.delete(k);await self.clients.claim()})())});
self.addEventListener('fetch',e=>{
  const req=e.request;if(req.method!=='GET')return;
  // recitation audio: served from the user's own download (cache 'subha-audio') when present, with range support; otherwise straight from the network
  if(/(cdn\.mp3quran\.net\/audio|archive\.org\/download)\/.+\.mp3(\?|$)/.test(req.url)){e.respondWith(audResp(req));return}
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

let ADBp=null;
function ADB(){return ADBp||(ADBp=new Promise((ok,no)=>{const r=indexedDB.open('subha-aud',1);r.onupgradeneeded=()=>{const d=r.result;if(!d.objectStoreNames.contains('m'))d.createObjectStore('m');if(!d.objectStoreNames.contains('c'))d.createObjectStore('c')};r.onsuccess=()=>{const d=r.result;d.onversionchange=()=>{d.close();ADBp=null};ok(d)};r.onerror=()=>{ADBp=null;no(r.error)}}))}
async function aGet(st,k){const d=await ADB();return new Promise((ok,no)=>{const q=d.transaction(st).objectStore(st).get(k);q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)})}
function rng(req,n){const rg=/bytes=(\d*)-(\d*)/.exec(req.headers.get('range')||'');if(!rg)return null;let st=rg[1]===''?Math.max(0,n-(+rg[2]||0)):+rg[1],en=rg[1]===''||rg[2]===''?n-1:Math.min(+rg[2],n-1);return [st,en]}
async function audResp(req){const url=req.url.split('#')[0],H={'Content-Type':'audio/mpeg','Accept-Ranges':'bytes'};
  // 1) IndexedDB (current storage)
  try{const m=await aGet('m',url);if(m){const n=m.size,ch=m.ch;let r=rng(req,n),st=0,en=n-1;if(r){[st,en]=r;if(st>=n)return new Response('',{status:416,headers:{'Content-Range':'bytes */'+n}});if(en-st+1>4*ch)en=st+4*ch-1}
      const i0=Math.floor(st/ch),i1=Math.floor(en/ch),parts=[];for(let i=r?i0:0;i<=(r?i1:m.n-1);i++){const b=await aGet('c',url+'#'+i);if(!(b instanceof Blob))throw 0;parts.push(b)}
      const all=new Blob(parts);if(!r)return new Response(all,{status:200,headers:{...H,'Content-Length':String(all.size)}});
      const b=all.slice(st-i0*ch,en-i0*ch+1);return new Response(b,{status:206,headers:{...H,'Content-Length':String(b.size),'Content-Range':'bytes '+st+'-'+en+'/'+n}})}}catch(x){}
  // 2) older Cache Storage formats
  try{const nm='aud|'+url;if(await caches.has(nm)){const c=await caches.open(nm),mr=await c.match('https://a/meta');
    if(mr){const m=await mr.json(),n=m.size,ch=m.ch;let r=rng(req,n),st=0,en=n-1;if(r){[st,en]=r;if(st>=n)return new Response('',{status:416,headers:{'Content-Range':'bytes */'+n}});if(en-st+1>4*ch)en=st+4*ch-1}
      const i0=Math.floor(st/ch),parts=[];for(let i=i0;i<=Math.floor(en/ch);i++){const x=await c.match('https://a/c'+i);if(!x)throw 0;parts.push(await x.blob())}
      const b=new Blob(parts).slice(st-i0*ch,en-i0*ch+1);if(!r)return new Response(b,{status:200,headers:{...H,'Content-Length':String(n)}});
      return new Response(b,{status:206,headers:{...H,'Content-Length':String(b.size),'Content-Range':'bytes '+st+'-'+en+'/'+n}})}}}catch(x){}
  let hit=null;try{if(await caches.has('subha-audio')){const c=await caches.open('subha-audio');hit=await c.match(url)}}catch(x){}
  if(!hit)return fetch(req);
  const b=await hit.blob(),n=b.size,r=rng(req,n);
  if(!r)return new Response(b,{status:200,headers:{...H,'Content-Length':String(n)}});
  const[st,en]=r;if(st>=n)return new Response('',{status:416,headers:{'Content-Range':'bytes */'+n}});
  return new Response(b.slice(st,en+1),{status:206,headers:{...H,'Content-Length':String(en-st+1),'Content-Range':'bytes '+st+'-'+en+'/'+n}})}
