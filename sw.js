const CORE_CACHE='toeic940-core-8a96d4e43a';const AUDIO_CACHE='toeic940-audio-v1';
const CORE=["./", "index.html", "manifest.webmanifest", "fonts/barlow-400.woff2", "fonts/barlow-500.woff2", "fonts/barlow-600.woff2", "fonts/barlow-700.woff2", "fonts/saira-stencil.woff2", "fonts/share-tech-mono.woff2", "icons/apple-touch-icon.png", "icons/favicon-64.png", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-192.png", "icons/maskable-512.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CORE_CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CORE_CACHE&&k!==AUDIO_CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
async function ranged(resp,range){const buf=await resp.arrayBuffer();const n=buf.byteLength;const m=/bytes=(\d*)-(\d*)/.exec(range||'');
  if(!m)return new Response(buf,{status:200,headers:{'Content-Type':'audio/mpeg','Content-Length':String(n),'Accept-Ranges':'bytes'}});
  let s=m[1]?+m[1]:0,e=m[2]?+m[2]:n-1;if(e>=n)e=n-1;
  return new Response(buf.slice(s,e+1),{status:206,headers:{'Content-Type':'audio/mpeg','Content-Range':'bytes '+s+'-'+e+'/'+n,'Content-Length':String(e-s+1),'Accept-Ranges':'bytes'}})}
async function audioFetch(req){const url=new URL(req.url);url.search='';const key=url.href;const c=await caches.open(AUDIO_CACHE);
  let r=await c.match(key);if(!r){const net=await fetch(key);if(!net.ok)return net;await c.put(key,net.clone());r=net}
  return ranged(r,req.headers.get('range'))}
async function pageFetch(req){try{const net=await fetch(req);if(net.ok){const c=await caches.open(CORE_CACHE);c.put('index.html',net.clone())}return net}
  catch(e){return (await caches.match('index.html'))||(await caches.match('./'))||Response.error()}}
async function staticFetch(req){const hit=await caches.match(req);if(hit)return hit;const net=await fetch(req);
  if(net.ok){const c=await caches.open(CORE_CACHE);c.put(req,net.clone())}return net}
self.addEventListener('fetch',e=>{const req=e.request;if(req.method!=='GET')return;const url=new URL(req.url);if(url.origin!==location.origin)return;
  if(url.pathname.includes('/audio/'))e.respondWith(audioFetch(req));
  else if(req.mode==='navigate'||url.pathname.endsWith('/index.html'))e.respondWith(pageFetch(req));
  else e.respondWith(staticFetch(req))});
let running=null;
self.addEventListener('message',e=>{const d=e.data||{};if(d.type!=='cache-audio'||!Array.isArray(d.urls))return;const src=e.source;
  const post=(done,total)=>{try{src&&src.postMessage({type:'audio-progress',done,total})}catch(x){}};
  if(running){running.then(()=>post(d.urls.length,d.urls.length));return}
  running=(async()=>{const c=await caches.open(AUDIO_CACHE);const total=d.urls.length;let done=0;const todo=[];
    for(const u of d.urls){const abs=new URL(u,self.registration.scope).href;if(await c.match(abs))done++;else todo.push(abs)}
    post(done,total);
    for(let i=0;i<todo.length;i+=6){await Promise.all(todo.slice(i,i+6).map(async u=>{try{const r=await fetch(u);if(r.ok){await c.put(u,r);done++}}catch(x){}}));post(done,total)}
    post(done,total)})().finally(()=>{running=null});
  e.waitUntil(running)});
