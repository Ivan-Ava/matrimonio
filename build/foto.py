"""Fotografie di controllo dell'invito con Playwright (Chromium).

Uso: python3 -I foto.py <file.html> <cartella_uscita> [--larghezze 390,1366] [--hash cari-mario-e-lucia] [--scuro]
Per ogni larghezza salva: la busta chiusa, la busta a meta' apertura, la pagina intera dopo l'apertura.
"""
import argparse
import os
import pathlib

from playwright.sync_api import sync_playwright

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")


def scatta(html, uscita, larghezze, hash_="", scuro=False, solo_pagina=False, mobile_da=600):
    url = pathlib.Path(os.path.realpath(html)).as_uri() + (("#" + hash_) if hash_ else "")
    os.makedirs(uscita, exist_ok=True)
    errori = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w in larghezze:
            mobile = w < mobile_da
            ctx = browser.new_context(
                viewport={"width": w, "height": 844 if mobile else 900},
                device_scale_factor=2 if mobile else 1,
                is_mobile=mobile, has_touch=mobile,
                color_scheme="dark" if scuro else "light",
                locale="it-IT", timezone_id="Europe/Rome",
            )
            pg = ctx.new_page()
            pg.on("console", lambda m: errori.append(f"{w}px console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda ex: errori.append(f"{w}px pageerror: {ex}"))
            pg.goto(url)
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            suff = ("_" + hash_[:18] if hash_ else "") + ("_scuro" if scuro else "")
            if not solo_pagina and pg.is_visible("#busta"):
                pg.screenshot(path=os.path.join(uscita, f"{w}{suff}_1_busta.png"))
                pg.click("#sigillo")
                pg.wait_for_timeout(1100)
                pg.screenshot(path=os.path.join(uscita, f"{w}{suff}_2_apertura.png"))
                pg.wait_for_timeout(2300)
                pg.screenshot(path=os.path.join(uscita, f"{w}{suff}_2b_rivela.png"))
                pg.wait_for_timeout(3600)
            else:
                pg.wait_for_timeout(4200)
            pg.screenshot(path=os.path.join(uscita, f"{w}{suff}_3_pagina.png"), full_page=True)
            larg = pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            if larg[0] > larg[1]:
                errori.append(f"{w}px: trabocco orizzontale {larg[0]} > {larg[1]}")
            ctx.close()
        browser.close()
    return errori


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("uscita")
    ap.add_argument("--larghezze", default="390,1366")
    ap.add_argument("--hash", default="")
    ap.add_argument("--scuro", action="store_true")
    ap.add_argument("--solo-pagina", action="store_true")
    a = ap.parse_args()
    err = scatta(a.html, a.uscita, [int(x) for x in a.larghezze.split(",")], a.hash, a.scuro, a.solo_pagina)
    print("\n".join(err) if err else "nessun errore in console, nessun trabocco")
