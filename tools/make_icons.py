"""Génère les icônes de l'app (public/icons/) à partir du tracé de la lettre « l » dans data/."""
import json, glob, re, os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG, INK, LINE, DOT = (254, 246, 228), (23, 44, 102), (245, 130, 174), (34, 197, 94)

def latest_data():
    fs = glob.glob(os.path.join(ROOT, 'data', 'liee-lettres-*.json'))
    return max(fs, key=lambda f: int(re.findall(r'(\d+)\.json$', f)[0]))

def bez(p, t):
    a, b, c, d = p; u = 1 - t
    return (u**3*a[0] + 3*u*u*t*b[0] + 3*u*t*t*c[0] + t**3*d[0],
            u**3*a[1] + 3*u*u*t*b[1] + 3*u*t*t*c[1] + t**3*d[1])

def letter_points(letter='l'):
    g = json.load(open(latest_data()))['glyphs'][letter]
    pts = []
    for piece in g['pieces']:
        for b in piece.get('bez', []):
            pts += [bez(b, i / 40) for i in range(41)]
    return pts

def render(size, safe):
    """safe = part de l'icône occupée par le dessin (petite pour les icônes « maskable »)."""
    S = 4 * size  # sur-échantillonnage pour l'antialiasing
    im = Image.new('RGB', (S, S), BG); dr = ImageDraw.Draw(im)
    pts = letter_points()
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sc = safe * S / max(x1 - x0, y1 - y0)
    ox = S / 2 - sc * (x0 + x1) / 2; oy = S / 2 - sc * (y0 + y1) / 2
    T = lambda p: (ox + sc * p[0], oy + sc * p[1])
    w = max(2, int(S * 0.012))
    # lignes du cahier : ligne de base, hauteur d'x, hampes
    for y in (0, -412, -820):
        yy = oy + sc * y
        dr.line([(0, yy), (S, yy)], fill=LINE if y == 0 else (236, 214, 196), width=w)
    q = [T(p) for p in pts]
    lw = S * 0.065
    # trait épais = disques posés tout le long du tracé (pas de défauts aux jointures)
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        n = max(1, int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 / (lw / 8)))
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            dr.ellipse([x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2], fill=INK)
    r = lw * 0.9  # pastille verte = point de départ
    dr.ellipse([q[0][0] - r, q[0][1] - r, q[0][0] + r, q[0][1] + r], fill=DOT)
    return im.resize((size, size), Image.LANCZOS)

if __name__ == '__main__':
    out = os.path.join(ROOT, 'public', 'icons'); os.makedirs(out, exist_ok=True)
    for n in (192, 512):
        render(n, 0.78).save(os.path.join(out, f'icon-{n}.png'))
        render(n, 0.56).save(os.path.join(out, f'maskable-{n}.png'))
    render(180, 0.74).save(os.path.join(out, 'apple-touch-icon.png'))
    render(32, 0.9).save(os.path.join(out, 'favicon-32.png'))
    print('icônes écrites dans', out)
