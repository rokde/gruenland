# Erzeugt site/sw.js: legt alle Dateien des Spiels beim Installieren in den Cache (offline spielbar).
# Die Cache-Version ist ein Hash über alle Dateien, damit jede Änderung ein Update auslöst.
import os, hashlib, json
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
files, h = [], hashlib.sha256()
for d, _, fs in sorted(os.walk(ROOT)):
    for f in sorted(fs):
        rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
        if rel == 'sw.js' or f.startswith('.') or rel == 'tiles/meta.json': continue
        files.append(rel); h.update(rel.encode()); h.update(open(os.path.join(d, f), 'rb').read())
ver = h.hexdigest()[:12]
js = """// Automatisch erzeugt von tools/make_sw.py – nicht von Hand ändern
const CACHE='gruenland-%s';
const FILES=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['./',...FILES])).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('gruenland-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  // Seite selbst: online immer frisch laden (höchstens 4 s warten), offline aus dem Speicher
  if(r.mode==='navigate'){
    e.respondWith(Promise.race([fetch(r,{cache:'no-store'}),new Promise((_,no)=>setTimeout(no,4000))])
      .then(res=>{if(res.ok){const c=res.clone();caches.open(CACHE).then(x=>x.put('./',c))}return res})
      .catch(()=>caches.match('./')));
    return;
  }
  // Bilder, Schriften usw.: aus dem Speicher, sonst aus dem Netz
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r)));
});
""" % (ver, json.dumps(files, separators=(',', ':')))
open(os.path.join(ROOT, 'sw.js'), 'w').write(js)
print('sw.js', ver, len(files), 'Dateien')
