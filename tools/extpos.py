# Sucht auf einer Wohnhaus-Kachel freie Plätze für die Erweiterungen (Zisterne, Gemüsegarten).
# Bewertet die Deckfläche nach "Unruhe" (Kanten von Gebäuden, Felsen, Bäumen) und Wasser
# und liefert je Erweiterung die ruhigste Stelle in Spielkoordinaten (Ursprung = Mitte der Deckfläche).
import math
import numpy as np, cv2
from PIL import Image

R = 50
SIZES = {'garten': (28, 17), 'zisterne': (20, 13)}   # Breite, Tiefe des Fußabdrucks in Spieleinheiten
FACE_SY = 0.8                                          # Höhenstauchung der Deckfläche (wie norm.TSY)

def find(path, v, TW):
    a = np.asarray(Image.open(path).convert('RGBA'))
    rgb = a[:, :, :3].astype(np.float32); al = a[:, :, 3] > 128
    ppu = TW / (R * math.sqrt(3))                     # Pixel je Spieleinheit
    ax, ay = v['ax'], v['ay']
    g = cv2.cvtColor(a[:, :, :3], cv2.COLOR_RGB2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 1.6)
    mag = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    clutter = cv2.GaussianBlur(np.minimum(mag, 120), (0, 0), 3) / 120
    r, gg, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    water = ((b > r + 20) & (b > gg - 5)).astype(np.float32)
    dark = (rgb.mean(2) < 70).astype(np.float32)        # Schatten unter Gebäuden
    bad = clutter + 2.5 * water + 0.8 * dark
    bad[~al] = 3
    res = {}
    for ext, (fw, fd) in SIZES.items():
        best = None
        for ly in np.arange(-22, 24, 1.5):
            for lx in np.arange(-34, 34.5, 1.5):
                # ganz in der Deckfläche bleiben (Sechseck, spitze Ecken oben/unten)
                rr = 33 - max(fw, fd * 1.6) / 2
                hy = ly / FACE_SY
                if abs(lx) > rr * math.sqrt(3) / 2 or abs(hy) + abs(lx) / math.sqrt(3) > rr: continue
                cx, cy = int(ax + lx * ppu), int(ay + ly * ppu)
                hw, hd = int(fw / 2 * ppu), int(fd / 2 * ppu)
                if cy - hd < 0 or cx - hw < 0: continue
                win = bad[cy - hd:cy + hd, cx - hw:cx + hw]
                yy, xx = np.mgrid[-hd:hd, -hw:hw]
                m = (np.abs(xx) / max(hw, 1) + np.abs(yy) / max(hd, 1)) <= 1   # Rautenform
                sc = float(win[m].mean()) - 0.004 * ly          # leicht nach vorn ziehen
                if best is None or sc < best[0]: best = (sc, round(float(lx), 1), round(float(ly), 1))
        res[ext] = [best[1], best[2]] if best else None
    return res
