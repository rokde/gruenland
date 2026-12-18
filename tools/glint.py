# Sucht auf einer Kachel Punkte mitten in Wasserflächen (Fluss, Teich, Oase) für das Glitzern.
# Ergebnis in Spielkoordinaten (Ursprung = Mitte der Deckfläche); leere Liste, wenn kaum Wasser da ist.
import math
import numpy as np, cv2
from PIL import Image
R = 50

def find(path, v, TW, n=6, seed=1):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(np.int16)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    water = ((b > r + 20) & (b > g - 5) & (al > 200)).astype(np.uint8)
    ppu = TW / (R * math.sqrt(3))
    k = max(3, int(ppu * 1.6))                      # nur Punkte mit Abstand zum Ufer
    core = cv2.erode(water, np.ones((k, k), np.uint8))
    ys, xs = np.nonzero(core)
    if len(xs) < 50: return []
    rng = np.random.default_rng(seed); pts = []
    for i in rng.permutation(len(xs)):
        x, y = xs[i], ys[i]
        if all((x - px) ** 2 + (y - py) ** 2 > (9 * ppu) ** 2 for px, py in pts): pts.append((x, y))
        if len(pts) >= n: break
    return [[round((x - v['ax']) / ppu, 1), round((y - v['ay']) / ppu, 1)] for x, y in pts]
