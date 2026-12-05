"""Fotogrammi dell'apertura della busta con il tempo reale trascorso dal tocco.

Uso: python3 -I sequenza.py <file.html> <uscita.png> [--hash cari-mario-e-lucia] [--larghezza 390]
"""
import argparse
import io
import os
import pathlib

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("uscita")
    ap.add_argument("--hash", default="cari-mario-e-lucia")
    ap.add_argument("--larghezza", type=int, default=390)
    a = ap.parse_args()
    url = pathlib.Path(os.path.realpath(a.html)).as_uri() + "#" + a.hash
    fotogrammi = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": a.larghezza, "height": 844}, device_scale_factor=1)
        pg.goto(url)
        pg.evaluate("document.fonts.ready.then(() => 1)")
        pg.wait_for_timeout(200)
        pg.evaluate("document.getElementById('sigillo').addEventListener('click', () => { window.__t0 = performance.now(); }, {capture: true})")
        fotogrammi.append(("prima", Image.open(io.BytesIO(pg.screenshot()))))
        pg.click("#sigillo")
        while True:
            ms = pg.evaluate("Math.round(performance.now() - window.__t0)")
            img = Image.open(io.BytesIO(pg.screenshot()))
            fotogrammi.append((f"{ms} ms", img))
            if ms > 2500 or len(fotogrammi) > 40:
                break
        b.close()
    scelti = [fotogrammi[0]] + fotogrammi[1:][::max(1, len(fotogrammi[1:]) // 7)][:7]
    w, h = scelti[0][1].size
    s = 0.5
    tw, th = int(w * s), int(h * s)
    tela = Image.new("RGB", (len(scelti) * (tw + 8), th + 26), "white")
    d = ImageDraw.Draw(tela)
    for i, (etichetta, img) in enumerate(scelti):
        tela.paste(img.convert("RGB").resize((tw, th)), (i * (tw + 8), 26))
        d.text((i * (tw + 8) + 6, 6), etichetta, fill="black")
    tela.save(a.uscita)
    print(", ".join(e for e, _ in fotogrammi))


if __name__ == "__main__":
    main()
