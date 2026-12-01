"""Construit l'application à partir de la banque d'exercices.

    python3 source/construire.py                    -> index.html, sw.js, manifest.webmanifest à la racine du dépôt
    python3 source/construire.py --fichier-unique   -> source/sortie/Objectif-TOEIC-940.html (un seul fichier, audio inclus)
    python3 source/construire.py --artefact         -> source/sortie/artefact.html (version pour claude.ai)

Les exercices invalides ou en double sont écartés et signalés ; rien n'est modifié dans data/.
"""
import json, glob, re, sys, os, base64, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
from commun import SOURCE, RACINE, DATA, AUDIO

SORTIE = os.path.join(SOURCE, 'sortie')

# ---------- 1. Lecture et contrôle de la banque ----------
PATS = {'p5': 'p5_*.json', 'p6': 'p6_*.json', 'p7': 'p7_*.json', 'p2': 'p2_*.json', 'p3': 'p3_*.json', 'p4': 'p4_*.json',
        's_read': 's_read*.json', 's_resp': 's_resp*.json', 's_info': 's_info*.json', 's_opin': 's_opin*.json',
        'w_sent': 'w_sent*.json', 'w_mail': 'w_mail*.json', 'w_essay': 'w_essay*.json', 'voc': 'voc_*.json'}
S = lambda x: isinstance(x, str) and len(x.strip()) > 0


def okqs(q, needq=True):
    return isinstance(q, list) and len(q) > 0 and all(isinstance(z, dict) and isinstance(z.get('o'), list) and len(z['o']) == 4
        and len(set(z['o'])) == 4 and all(S(o) for o in z['o']) and (not needq or S(z.get('q'))) for z in q)


V = {
 'p5': lambda x: S(x.get('s')) and len(re.findall(r'_{2,}', x['s'])) == 1 and isinstance(x.get('o'), list) and len(x['o']) == 4 and len(set(x['o'])) == 4,
 'p2': lambda x: S(x.get('q')) and isinstance(x.get('r'), list) and len(x['r']) == 3 and len(set(x['r'])) == 3,
 'p3': lambda x: isinstance(x.get('lines'), list) and len(x['lines']) >= 2 and all(isinstance(l, list) and len(l) == 2 and S(l[1]) for l in x['lines']) and okqs(x.get('qs')),
 'p4': lambda x: S(x.get('text')) and okqs(x.get('qs')),
 'p6': lambda x: S(x.get('text')) and all(('[%d]' % i) in x['text'] for i in (1, 2, 3, 4)) and okqs(x.get('qs'), False) and len(x['qs']) == 4,
 'p7': lambda x: isinstance(x.get('docs'), list) and len(x['docs']) > 0 and all(S(d.get('text')) for d in x['docs']) and okqs(x.get('qs')),
 's_read': lambda x: S(x.get('text')),
 's_resp': lambda x: isinstance(x.get('qs'), list) and len(x['qs']) == 3 and all(S(q) for q in x['qs']),
 's_info': lambda x: isinstance(x.get('doc'), dict) and isinstance(x['doc'].get('rows'), list) and all(isinstance(r, list) and len(r) >= 2 for r in x['doc']['rows']) and isinstance(x.get('qs'), list) and len(x['qs']) == 3,
 's_opin': lambda x: S(x.get('q')),
 'w_sent': lambda x: S(x.get('scene')) and isinstance(x.get('w'), list) and len(x['w']) == 2,
 'w_mail': lambda x: S(x.get('body')) and S(x.get('task')),
 'w_essay': lambda x: S(x.get('q')),
 'voc': lambda x: S(x.get('t')) and S(x.get('fr')) and S(x.get('ex')),
}
K = {'p5': lambda x: x['s'], 'p2': lambda x: x['q'], 'p3': lambda x: x['lines'][0][1], 'p4': lambda x: x['text'][:80], 'p6': lambda x: x['text'][:80],
     'p7': lambda x: x['docs'][0]['text'][:80], 's_read': lambda x: x['text'][:80], 's_resp': lambda x: x['qs'][0], 's_info': lambda x: x['doc'].get('title', '') + x['qs'][0],
     's_opin': lambda x: x['q'], 'w_sent': lambda x: x['scene'] + '|'.join(x['w']), 'w_mail': lambda x: x['body'][:80], 'w_essay': lambda x: x['q'], 'voc': lambda x: x['t'].lower()}

bank, sans_audio = {}, 0
for t, pat in PATS.items():
    items, bad, seen = [], 0, set()
    for f in sorted(glob.glob(os.path.join(DATA, pat))):
        try:
            data = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            print('ILLISIBLE', os.path.basename(f), e); continue
        for n, x in enumerate(data):
            try:
                ok = isinstance(x, dict) and V[t](x)
            except Exception:
                ok = False
            if not ok:
                bad += 1; print(f'  écarté (format) : {os.path.basename(f)} n°{n + 1}'); continue
            k = K[t](x).strip().lower()
            if k in seen:
                bad += 1; print(f'  écarté (doublon) : {os.path.basename(f)} n°{n + 1}'); continue
            seen.add(k)
            try: x['lv'] = max(1, min(5, int(x.get('lv', 3))))
            except Exception: x['lv'] = 3
            items.append(x)
    if t in ('p2', 'p3', 'p4'):
        for x in items:
            name = t + '_' + commun.hid(t, x)
            if os.path.exists(os.path.join(AUDIO, name + '.mp3')):
                x['au'] = name
                if t == 'p2': x['ord'] = commun.PERMS[commun.h32(t, x) % 6]
            else:
                sans_audio += 1
    bank[t] = items
    lv = [sum(1 for x in items if x['lv'] == i) for i in range(1, 6)]
    print(f'{t:8s} {len(items):4d} retenus, {bad} écartés, par palier {lv}')
print('TOTAL', sum(len(v) for k, v in bank.items() if k != 'voc'), 'exercices')
if sans_audio:
    print(f'ATTENTION : {sans_audio} exercice(s) d\'écoute sans enregistrement. Lancez source/voix.py puis reconstruisez.')

js = json.dumps(bank, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('\u2028', ' ').replace('\u2029', ' ')
tpl = open(os.path.join(SOURCE, 'app.html'), encoding='utf-8').read()
assert '/*__BANK__*/{}' in tpl
body = tpl.replace('/*__BANK__*/{}', js)

SKEL = ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>')

if '--artefact' in sys.argv or '--fichier-unique' in sys.argv:
    os.makedirs(SORTIE, exist_ok=True)
    if '--artefact' in sys.argv:
        open(os.path.join(SORTIE, 'artefact.html'), 'w', encoding='utf-8').write(body)
        print('écrit source/sortie/artefact.html')
    if '--fichier-unique' in sys.argv:
        au = {x['au']: 'data:audio/mpeg;base64,' + base64.b64encode(open(os.path.join(AUDIO, x['au'] + '.mp3'), 'rb').read()).decode()
              for t in ('p2', 'p3', 'p4') for x in bank[t] if 'au' in x}
        off = SKEL + body.replace('/*__AUDIO__*/null', json.dumps(au, separators=(',', ':'))) + '</body></html>'
        open(os.path.join(SORTIE, 'Objectif-TOEIC-940.html'), 'w', encoding='utf-8').write(off)
        print('écrit source/sortie/Objectif-TOEIC-940.html (%.1f Mo)' % (len(off.encode('utf-8')) / 1e6))
    sys.exit(0)

# ---------- 2. Version installable (GitHub Pages) ----------
for l in [l for l in body.split('\n')[:6] if 'fonts.googleapis' in l]:
    body = body.replace(l + '\n', '', 1)
fonts_css = """<style>
@font-face{font-family:"Saira Stencil One";src:url(fonts/saira-stencil.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Barlow Semi Condensed";src:url(fonts/barlow-400.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Barlow Semi Condensed";src:url(fonts/barlow-500.woff2) format("woff2");font-weight:500;font-display:swap}
@font-face{font-family:"Barlow Semi Condensed";src:url(fonts/barlow-600.woff2) format("woff2");font-weight:600;font-display:swap}
@font-face{font-family:"Barlow Semi Condensed";src:url(fonts/barlow-700.woff2) format("woff2");font-weight:700;font-display:swap}
@font-face{font-family:"Share Tech Mono";src:url(fonts/share-tech-mono.woff2) format("woff2");font-weight:400;font-display:swap}
</style>"""
body = body.replace("Pour être corrigé par Claude (en ligne), dictez", "Pour vous auto-évaluer, dictez", 1)

audio = sorted(f for f in os.listdir(AUDIO) if f.endswith('.mp3'))
fonts = sorted(os.listdir(os.path.join(RACINE, 'fonts')))
icons = sorted(os.listdir(os.path.join(RACINE, 'icons')))

boot = """<script>
(function(){
  var AUDIO=%s;
  window.__offst=function(){var el=document.getElementById("offst");if(!el)return;var p=window.__audioProg;
    if(!("serviceWorker" in navigator)){el.textContent="Ce navigateur ne permet pas le mode hors ligne.";return}
    el.textContent=!p?"Préparation du mode hors ligne…":p.done>=p.total?("Mode hors ligne prêt : les "+p.total+" enregistrements sont sur votre téléphone."):("Téléchargement des voix pour le hors-ligne : "+p.done+" / "+p.total+". Gardez l'application ouverte, en wifi de préférence.")};
  if(!("serviceWorker" in navigator))return;
  navigator.serviceWorker.addEventListener("message",function(e){if(e.data&&e.data.type==="audio-progress"){window.__audioProg=e.data;window.__offst()}});
  window.addEventListener("load",function(){
    navigator.serviceWorker.register("sw.js").then(function(){return navigator.serviceWorker.ready}).then(function(reg){
      try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist()}catch(e){}
      if(reg.active)reg.active.postMessage({type:"cache-audio",urls:AUDIO.map(function(f){return "audio/"+f})});
    }).catch(function(){});
  });
})();
</script>""" % json.dumps(audio)

head = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#11140e">
<meta name="description" content="Entraînement au TOEIC visant 940 : Listening, Reading, Speaking et Writing.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" href="icons/favicon-64.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="TOEIC 940">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>
""" + fonts_css + "\n</head><body>\n"

doc = head + body + "\n" + boot + "\n</body></html>\n"
open(os.path.join(RACINE, 'index.html'), 'w', encoding='utf-8').write(doc)

manifest = {
    "id": "./", "name": "Objectif TOEIC 940", "short_name": "TOEIC 940",
    "description": "Entraînement au TOEIC visant 940 : Listening, Reading, Speaking et Writing.",
    "lang": "fr", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
    "background_color": "#11140e", "theme_color": "#11140e",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/maskable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
    ]
}
open(os.path.join(RACINE, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(manifest, ensure_ascii=False, indent=2))

# Service worker : son nom de cache dépend du contenu, pour que chaque mise à jour remplace l'ancienne
core = ['./', 'index.html', 'manifest.webmanifest'] + ['fonts/' + f for f in fonts] + ['icons/' + f for f in icons]
ver = hashlib.sha1(doc.encode('utf-8')).hexdigest()[:10]
sw = """const CORE_CACHE='toeic940-core-%s';const AUDIO_CACHE='toeic940-audio-v1';
const CORE=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(CORE_CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CORE_CACHE&&k!==AUDIO_CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
async function ranged(resp,range){const buf=await resp.arrayBuffer();const n=buf.byteLength;const m=/bytes=(\\d*)-(\\d*)/.exec(range||'');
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
""" % (ver, json.dumps(core))
open(os.path.join(RACINE, 'sw.js'), 'w', encoding='utf-8').write(sw)
print('écrit index.html, sw.js et manifest.webmanifest à la racine (%d enregistrements audio)' % len(audio))
