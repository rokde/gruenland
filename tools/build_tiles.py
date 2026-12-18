# Bereitet Rohbilder zu Spielkacheln auf und trägt sie ins Spiel ein.
# Aufruf (aus dem Repo-Wurzelordner):
#   python3 tools/build_tiles.py --all                       alle Kacheln aus tools/tiles.json neu bauen
#   python3 tools/build_tiles.py NAME [NAME ...]             nur diese Kacheln aus tools/tiles.json
# Neue Kachel: Eintrag in tools/tiles.json ergänzen ({"src": "<ordner>/<datei>.png", "name": "<gelände>_<gebäude>"},
#   optional "geom": Quelle, deren Silhouette zum Vermessen dient, z. B. die Mühle ohne Flügel).
# Schritte: vermessen + normalisieren (norm.py), weicher Saum (apron.py), WebP-Export,
#           meta.json, freie Plätze für Zisterne/Garten (extpos), const IMG/EXTPOS in site/index.html.
import sys, os, json, re, tempfile
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import norm, apron, extpos, glint

TW = 640                      # Kachelbreite in Pixeln (Spiel: IK = R*sqrt(3)/TW)
norm.TW = TW
apron.B = round(30 * TW / 400)
TILES = os.path.join(ROOT, 'site', 'tiles')

def build(entries):
    meta_path = os.path.join(TILES, 'meta.json')
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    work = tempfile.mkdtemp(); orig = norm.measure
    for e in entries:
        src = os.path.join(ROOT, 'quellen', e['src']); name = e['name']
        if e.get('geom'):
            g = orig(os.path.join(ROOT, 'quellen', e['geom'])); norm.measure = lambda p: g
        v = norm.normalize(src, os.path.join(work, name + '.png')); norm.measure = orig
        apron.apron(os.path.join(work, name + '.png'), os.path.join(work, 'a_' + name + '.png'))
        for pre, suf in (('', ''), ('a_', '_s')):
            a = np.asarray(Image.open(os.path.join(work, pre + name + '.png')).convert('RGBA')).copy()
            a[a[:, :, 3] < 10] = 0
            im = Image.fromarray(a); bb = im.getbbox(); im = im.crop(bb)
            im.save(os.path.join(TILES, name + suf + '.webp'), 'WEBP', quality=78, method=6)
            meta[name + suf] = [im.width, im.height, round(v['ax'] - bb[0], 1), round(v['ay'] - bb[1], 1)]
            meta['_geo_' + name + suf] = dict(W=v['W'], sy=v['sy'], bbx=bb[0], bby=bb[1], src=e['src'])
            if not suf:
                pts = glint.find(os.path.join(work, name + '.png'), v, TW)
                if pts: meta['_glint_' + name] = pts
                else: meta.pop('_glint_' + name, None)
            if not suf and re.search(r'_(zelt|lehmhaus|hofhaus)', name) and '_fluss' not in name: meta['_ext_' + name] = extpos.find(os.path.join(work, name + '.png'), v, TW)
        print(name, 'W=%.0f sy=%.3f' % (v['W'], v['sy']))
    json.dump(meta, open(meta_path, 'w'))
    write_game(meta)

def write_game(meta):
    p = os.path.join(ROOT, 'site', 'index.html'); s = open(p).read()
    img = {k: v for k, v in meta.items() if not k.startswith('_')}
    ext = {k[5:]: v for k, v in meta.items() if k.startswith('_ext_') and v}
    gl = {k[7:]: v for k, v in meta.items() if k.startswith('_glint_')}
    s = re.sub(r'const IMG=\{.*?\};', lambda m: 'const IMG=' + json.dumps(img, separators=(',', ':')) + ';', s, count=1, flags=re.S)
    s = re.sub(r'const EXTPOS=\{.*?\};', lambda m: 'const EXTPOS=' + json.dumps(ext, separators=(',', ':')) + ';', s, count=1, flags=re.S)
    s = re.sub(r'const GLINT=\{.*?\};', lambda m: 'const GLINT=' + json.dumps(gl, separators=(',', ':')) + ';', s, count=1, flags=re.S)
    open(p, 'w').write(s)

if __name__ == '__main__':
    man = json.load(open(os.path.join(ROOT, 'tools', 'tiles.json')))['tiles']
    args = sys.argv[1:]
    build(man if args == ['--all'] else [e for e in man if e['name'] in args])
