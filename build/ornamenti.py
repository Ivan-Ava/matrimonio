"""Genera gli ornamenti SVG dell'invito (deterministici, senza casualita' reale).

- arco di salici intrecciati in oro (copertina)
- rametto di salice per i divisori
- sigillo di ceralacca bordeaux con monogramma I&J
- foglia singola per gli elenchi

Uso: python3 -I ornamenti.py <cartella_assets>
"""
import math
import os
import sys

# ---------------------------------------------------------------- utilita'

def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
    return x, y


def bezier_tan(p0, p1, p2, p3, t):
    u = 1 - t
    dx = 3 * u * u * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
    dy = 3 * u * u * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def catmull_rom(points, closed=False):
    """Converte una polilinea in un path di curve cubiche morbide."""
    pts = list(points)
    if closed:
        pts = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        pts = [pts[0]] + pts + [pts[-1]]
    d = [f"M{fmt(pts[1][0])} {fmt(pts[1][1])}"]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{fmt(c1[0])} {fmt(c1[1])} {fmt(c2[0])} {fmt(c2[1])} {fmt(p2[0])} {fmt(p2[1])}")
    if closed:
        d.append("Z")
    return "".join(d)


class Rng:
    """Generatore pseudo-casuale fisso (LCG): stesso disegno a ogni build."""

    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFF

    def r(self):
        self.s = (1664525 * self.s + 1013904223) & 0xFFFFFFFF
        return self.s / 0xFFFFFFFF

    def tra(self, a, b):
        return a + (b - a) * self.r()


def foglia(x, y, ang_deg, lun, larg):
    """Foglia lanceolata di salice, base in (x, y), orientata di ang_deg."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def tr(px, py):
        return x + px * ca - py * sa, y + px * sa + py * ca

    p = [
        tr(0, 0),
        tr(lun * 0.28, -larg), tr(lun * 0.72, -larg * 0.62), tr(lun, 0),
        tr(lun * 0.72, larg * 0.62), tr(lun * 0.28, larg), tr(0, 0),
    ]
    return (f"M{fmt(p[0][0])} {fmt(p[0][1])}"
            f"C{fmt(p[1][0])} {fmt(p[1][1])} {fmt(p[2][0])} {fmt(p[2][1])} {fmt(p[3][0])} {fmt(p[3][1])}"
            f"C{fmt(p[4][0])} {fmt(p[4][1])} {fmt(p[5][0])} {fmt(p[5][1])} {fmt(p[6][0])} {fmt(p[6][1])}Z")


GRAD_ORO = (
    '<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
    '<stop offset="0" stop-color="#7d5b22"/>'
    '<stop offset=".22" stop-color="#b08a43"/>'
    '<stop offset=".42" stop-color="#e7d29a"/>'
    '<stop offset=".58" stop-color="#c9a457"/>'
    '<stop offset=".8" stop-color="#9c7531"/>'
    '<stop offset="1" stop-color="#d9bd78"/>'
    '</linearGradient>'
)


# ---------------------------------------------------------------- arco di salici

def arco_salici():
    W, H = 600, 330
    rng = Rng(26062027)
    curve_sx = ((86, 322), (64, 176), (170, 44), (300, 30))
    curve_dx = tuple((W - x, y) for x, y in curve_sx)
    steli, foglie, gocce = [], [], []

    for lato, cur in ((-1, curve_sx), (1, curve_dx)):
        p0, p1, p2, p3 = cur
        # due steli che si avvolgono uno sull'altro: l'intreccio
        for fase in (0.0, math.pi):
            pts = []
            n = 140
            for i in range(n + 1):
                t = i / n
                x, y = bezier(p0, p1, p2, p3, t)
                tx, ty = bezier_tan(p0, p1, p2, p3, t)
                nx, ny = -ty, tx
                amp = 5.2 * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.8
                off = amp * math.sin(t * 2 * math.pi * 3.5 + fase)
                pts.append((x + nx * off, y + ny * off))
            steli.append(catmull_rom(pts))
        # foglie lungo l'arco, alternate e piegate verso il basso come nel salice
        t = 0.05
        k = 0
        while t < 0.965:
            x, y = bezier(p0, p1, p2, p3, t)
            tx, ty = bezier_tan(p0, p1, p2, p3, t)
            ang_t = math.degrees(math.atan2(ty, tx))
            verso = 1 if k % 2 == 0 else -1
            apertura = rng.tra(28, 46)
            ang = ang_t + verso * apertura
            # gravita': le foglie si piegano un po' verso il basso
            giu = 90.0
            delta = ((giu - ang + 180) % 360) - 180
            ang += delta * 0.22
            lun = (27 - 12 * t) * rng.tra(0.86, 1.1)
            foglie.append(foglia(x, y, ang, lun, lun * 0.19))
            if k % 3 == 1:
                lun2 = lun * 0.72
                foglie.append(foglia(x, y, ang + verso * 18, lun2, lun2 * 0.18))
            k += 1
            t += rng.tra(0.036, 0.05)
        # gemme in punta
        gx, gy = bezier(p0, p1, p2, p3, 0.0)
        gocce.append((gx, gy + 3))

    # rami ricadenti dall'alto, dentro e fuori dalla cupola
    for lato in (-1, 1):
        for j, (t0, lun_r, curva) in enumerate(((0.62, 92, 16), (0.74, 72, 12), (0.84, 54, 9), (0.47, 66, 22))):
            cur = curve_sx if lato == -1 else curve_dx
            x0, y0 = bezier(*cur, t0)
            dentro = 1 if j < 3 else -1
            pts = []
            for i in range(31):
                s = i / 30
                x = x0 + (-lato) * dentro * curva * math.sin(s * math.pi * 0.5) + lato * 4 * s
                y = y0 + lun_r * s
                pts.append((x, y))
            steli.append(catmull_rom(pts))
            s = 0.16
            m = 0
            while s < 1.0:
                i = min(30, int(s * 30))
                x, y = pts[i]
                verso = 1 if m % 2 == 0 else -1
                ang = 90 + verso * rng.tra(26, 40)
                lun = rng.tra(10, 15) * (1.05 - 0.35 * s)
                foglie.append(foglia(x, y, ang, lun, lun * 0.2))
                m += 1
                s += rng.tra(0.11, 0.16)
            gocce.append(pts[-1])

    # ciuffo al vertice, dove i due lati si incontrano
    for ang, lun in ((-90, 17), (-122, 14), (-58, 14), (-150, 10), (-30, 10)):
        foglie.append(foglia(W / 2, 31, ang, lun, lun * 0.2))
    grad = GRAD_ORO.format(id="oroArco", x1=0, y1=0, x2=W, y2=H)
    parti = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="arco-salici" aria-hidden="true" focusable="false">',
        f"<defs>{grad}</defs>",
        '<g fill="none" stroke="url(#oroArco)" stroke-width="1.35" stroke-linecap="round">',
        "".join(f'<path d="{d}"/>' for d in steli),
        "</g>",
        f'<path fill="url(#oroArco)" d="{"".join(foglie)}"/>',
        '<g fill="url(#oroArco)">',
        "".join(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="2.1"/>' for x, y in gocce),
        "</g>",
        "</svg>",
    ]
    return "".join(parti)


# ---------------------------------------------------------------- rametto divisore

def rametto(id_grad="oroRametto"):
    W, H = 240, 36
    rng = Rng(2027)
    cx = W / 2
    path_steli, foglie = [], []
    for lato in (-1, 1):
        p0 = (cx - lato * 6, H / 2)
        p3 = (cx + lato * 104, H / 2 + 2)
        p1 = (cx + lato * 30, H / 2 - 7)
        p2 = (cx + lato * 74, H / 2 + 6)
        pts = [bezier(p0, p1, p2, p3, i / 40) for i in range(41)]
        path_steli.append(catmull_rom(pts))
        t = 0.12
        k = 0
        while t < 0.95:
            x, y = bezier(p0, p1, p2, p3, t)
            tx, ty = bezier_tan(p0, p1, p2, p3, t)
            ang_t = math.degrees(math.atan2(ty, tx))
            verso = 1 if k % 2 == 0 else -1
            ang = ang_t + verso * rng.tra(30, 42)
            lun = (15 - 6 * t) * rng.tra(0.9, 1.08)
            foglie.append(foglia(x, y, ang, lun, lun * 0.2))
            k += 1
            t += rng.tra(0.1, 0.13)
    grad = GRAD_ORO.format(id=id_grad, x1=0, y1=0, x2=W, y2=H)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="rametto" aria-hidden="true" focusable="false">'
        f"<defs>{grad}</defs>"
        f'<g fill="none" stroke="url(#{id_grad})" stroke-width="1.1" stroke-linecap="round">'
        + "".join(f'<path d="{d}"/>' for d in path_steli)
        + "</g>"
        f'<path fill="url(#{id_grad})" d="{"".join(foglie)}"/>'
        f'<circle cx="{cx}" cy="{H / 2}" r="2.6" fill="url(#{id_grad})"/>'
        "</svg>"
    )


# ---------------------------------------------------------------- sigillo

def sigillo(id_pref="s"):
    R = 50.0
    cx = cy = 60.0
    pts = []
    n = 96
    for i in range(n):
        a = 2 * math.pi * i / n
        r = R * (1 + 0.034 * math.sin(5 * a + 1.1) + 0.024 * math.sin(9 * a + 2.3)
                 + 0.014 * math.sin(14 * a + 0.4) + 0.01 * math.sin(21 * a + 1.7))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    bordo = catmull_rom(pts, closed=True)
    g = id_pref
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" class="sigillo-svg" aria-hidden="true" focusable="false">'
        "<defs>"
        f'<radialGradient id="{g}Cera" cx="38%" cy="32%" r="78%">'
        '<stop offset="0" stop-color="#a23a52"/><stop offset=".38" stop-color="#7c1a30"/>'
        '<stop offset=".78" stop-color="#5a0f21"/><stop offset="1" stop-color="#3f0817"/></radialGradient>'
        f'<radialGradient id="{g}Conca" cx="50%" cy="50%" r="50%">'
        '<stop offset="0" stop-color="#6a1428"/><stop offset=".82" stop-color="#5c1022"/>'
        '<stop offset="1" stop-color="#4a0b1b"/></radialGradient>'
        + GRAD_ORO.format(id=f"{g}Oro", x1=30, y1=30, x2=92, y2=92)
        + f'<filter id="{g}Ombra" x="-20%" y="-20%" width="140%" height="140%">'
        '<feDropShadow dx="0" dy="2.2" stdDeviation="2.4" flood-color="#2a0510" flood-opacity=".45"/></filter>'
        "</defs>"
        f'<path d="{bordo}" fill="url(#{g}Cera)" filter="url(#{g}Ombra)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="37.5" fill="url(#{g}Conca)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="37.5" fill="none" stroke="#3a0613" stroke-opacity=".55" stroke-width="2.2"/>'
        f'<circle cx="{cx}" cy="{cy}" r="35.6" fill="none" stroke="#c46a7d" stroke-opacity=".35" stroke-width=".9"/>'
        f'<circle cx="{cx}" cy="{cy}" r="31.5" fill="none" stroke="url(#{g}Oro)" stroke-width=".8" stroke-dasharray="1.2 2.6" opacity=".9"/>'
        f'<text x="{cx + 0.6}" y="{cy + 12.4}" text-anchor="middle" font-family="Pinyon Script, cursive" font-size="35" fill="#2c0410" fill-opacity=".55">I&amp;J</text>'
        f'<text x="{cx}" y="{cy + 11.6}" text-anchor="middle" font-family="Pinyon Script, cursive" font-size="35" fill="url(#{g}Oro)">I&amp;J</text>'
        f'<path d="M30 40 Q38 26 54 22" fill="none" stroke="#ffffff" stroke-opacity=".22" stroke-width="2.4" stroke-linecap="round"/>'
        "</svg>"
    )


# ---------------------------------------------------------------- foglia per elenchi

def foglia_elenco():
    d = foglia(3, 15, -34, 19, 4.4)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 18" class="foglia-elenco" aria-hidden="true" focusable="false">'
        f'<path d="{d}" fill="#a07c3b"/>'
        '<path d="M3 15 Q9 11 16 6" fill="none" stroke="#7d5b22" stroke-width=".7" stroke-linecap="round"/></svg>'
    )


def favicon_data_uri():
    import urllib.parse
    svg = sigillo("f").replace(' class="sigillo-svg" aria-hidden="true" focusable="false"', "")
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe=" =:/,'\"")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "../assets"
    os.makedirs(out, exist_ok=True)
    files = {
        "arco_salici.svg": arco_salici(),
        "rametto.svg": rametto(),
        "sigillo.svg": sigillo(),
        "foglia_elenco.svg": foglia_elenco(),
    }
    for nome, svg in files.items():
        with open(os.path.join(out, nome), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"{nome}: {len(svg):,} caratteri")
    with open(os.path.join(out, "favicon.txt"), "w", encoding="utf-8") as fh:
        fh.write(favicon_data_uri())
    print("favicon.txt scritto")
