# Bereitet Rohbilder zu Spielkacheln auf und trägt sie ins Spiel ein.
# Aufruf (aus dem Repo-Wurzelordner):
#   python3 tools/build_tiles.py quellen/fluss/grasland_fluss_acker.png grasland_fluss_acker [quelle name ...]
# Optional: --geom QUELLE  -> alle Bilder dieses Aufrufs mit der Geometrie von QUELLE vermessen
#           (für Bilder, deren Silhouette ein Aufbau überragt, z. B. Mühle mit Flügeln)
# Schritte: vermessen + normalisieren (norm.py), weicher Saum (apron.py), WebP-Export,
#           meta.json zusammenführen, const IMG in site/index.html aktualisieren.
import sys, os, json, re, tempfile
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import norm, apron

def main(argv):
    geom = None
    if '--geom' in argv:
        i = argv.index('--geom'); geom = os.path.abspath(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    pairs = list(zip(argv[0::2], argv[1::2]))
    tiles = os.path.join(ROOT, 'site', 'tiles')
    meta_path = os.path.join(tiles, 'meta.json')
    meta = json.load(open(meta_path))
    if geom:
        g = norm.measure(geom); orig = norm.measure; norm.measure = lambda p: g
    work = tempfile.mkdtemp()
    for src, name in pairs:
        src = os.path.abspath(src)
        v = norm.normalize(src, os.path.join(work, name + '.png'))
        apron.apron(os.path.join(work, name + '.png'), os.path.join(work, 'a_' + name + '.png'))
        for pre, suf in (('', ''), ('a_', '_s')):
            a = np.asarray(Image.open(os.path.join(work, pre + name + '.png')).convert('RGBA')).copy()
            a[a[:, :, 3] < 10] = 0
            im = Image.fromarray(a); bb = im.getbbox(); im = im.crop(bb)
            im.save(os.path.join(tiles, name + suf + '.webp'), 'WEBP', quality=80, method=6)
            meta[name + suf] = [im.width, im.height, round(v['ax'] - bb[0], 1), round(v['ay'] - bb[1], 1)]
            meta['_geo_' + name + suf] = dict(W=v['W'], sy=v['sy'], bbx=bb[0], bby=bb[1])
        print(name, 'W=%.0f sy=%.3f' % (v['W'], v['sy']))
    if geom: norm.measure = orig
    json.dump(meta, open(meta_path, 'w'))
    write_img(meta)

def write_img(meta):
    p = os.path.join(ROOT, 'site', 'index.html'); s = open(p).read()
    img = {k: v for k, v in meta.items() if not k.startswith('_')}
    s = re.sub(r'const IMG=\{.*?\};', lambda m: 'const IMG=' + json.dumps(img, separators=(',', ':')) + ';', s, count=1, flags=re.S)
    open(p, 'w').write(s)

if __name__ == '__main__':
    main(sys.argv[1:])
