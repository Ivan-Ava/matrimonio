"""Controlla che due versioni dell'invito siano identiche per chi lo riceve.

Uso: python3 -I confronta_invitati.py <invito_vecchio.html> <invito_nuovo.html> [--report file.txt]
Per vari link personali, larghezze e temi confronta, pixel per pixel, la busta e l'invito aperto,
tutti i testi visibili, i link (WhatsApp, mappe, calendari) e le etichette per i lettori di schermo.
La parte «Crea i link» (#crea) resta fuori: gli invitati non la vedono.
Esce con codice 1 se trova una differenza.
"""
import argparse
import datetime as dt
import io
import os
import pathlib
import sys
from zoneinfo import ZoneInfo

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")
from PIL import Image, ImageChops  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

LINK = ["", "#cari-mario-e-lucia", "#caro-marco", "#cara-famiglia-rossi", "#Care-Anna-e-Giulia-De-Santis", "#x-4e69636f6cc3b2"]
VISTE = [(390, 844, True, "light"), (390, 844, True, "dark"), (1366, 900, False, "light")]
ORA = dt.datetime(2027, 3, 1, 10, 0, tzinfo=ZoneInfo("Europe/Rome"))
JS = """() => ({
  testo: document.body.innerText,
  link: Array.from(document.querySelectorAll('a[href]')).filter(a => !a.closest('#crea')).map(a => a.getAttribute('href')),   // come scritti: i .ics sono relativi alla cartella
  etichette: Array.from(document.querySelectorAll('[aria-label],[title],[alt],[placeholder]')).filter(e => !e.closest('#crea')).map(e => [e.getAttribute('aria-label'), e.getAttribute('title'), e.getAttribute('alt'), e.getAttribute('placeholder')].join('|'))
})"""


def immagine(pg):
    return Image.open(io.BytesIO(pg.screenshot(full_page=True))).convert("RGB")


def stato(browser, url, w, h, mobile, tema):
    ctx = browser.new_context(viewport={"width": w, "height": h}, is_mobile=mobile, has_touch=mobile, locale="it-IT",
                              timezone_id="Europe/Rome", reduced_motion="reduce", color_scheme=tema)
    ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "blob:", "about:")) else r.abort())
    pg = ctx.new_page()
    pg.clock.set_fixed_time(ORA)
    pg.goto(url)
    pg.evaluate("document.fonts.ready.then(() => true)")
    pg.wait_for_timeout(300)
    busta = immagine(pg)
    dati_busta = pg.evaluate(JS)
    if pg.is_visible("#busta"):
        pg.click("#sigillo")
        pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    pg.wait_for_timeout(500)
    aperto = immagine(pg)
    dati = pg.evaluate(JS)
    ctx.close()
    return busta, aperto, dati_busta, dati


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vecchio")
    ap.add_argument("nuovo")
    ap.add_argument("--report", default=None)
    a = ap.parse_args()
    u1 = pathlib.Path(os.path.realpath(a.vecchio)).as_uri()
    u2 = pathlib.Path(os.path.realpath(a.nuovo)).as_uri()
    esiti = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for link in LINK:
            for w, h, mobile, tema in VISTE:
                v = stato(browser, u1 + link, w, h, mobile, tema)
                n = stato(browser, u2 + link, w, h, mobile, tema)
                nome = f"{link or '(senza nome)'} a {w}px, tema {'scuro' if tema == 'dark' else 'chiaro'}"
                for i, parte in ((0, "busta"), (1, "invito aperto")):
                    a_, b_ = v[i], n[i]
                    uguali = a_.size == b_.size and ImageChops.difference(a_, b_).getbbox() is None
                    esiti.append((uguali, f"{nome}: {parte} identica pixel per pixel", "" if uguali else f"{a_.size} {b_.size}"))
                for i, parte in ((2, "busta"), (3, "invito aperto")):
                    for chiave in ("testo", "link", "etichette"):
                        uguali = v[i][chiave] == n[i][chiave]
                        esiti.append((uguali, f"{nome}: {parte}, {chiave} identici", ""))
        browser.close()
    falliti = [e for e in esiti if not e[0]]
    righe = [("OK      " if e else "ERRORE  ") + n + (("  →  " + d) if d else "") for e, n, d in esiti]
    testo = "\n".join(righe) + f"\n\n{len(esiti) - len(falliti)}/{len(esiti)} confronti uguali, {len(falliti)} diversi"
    print(testo if falliti else testo.split("\n")[-1])
    if a.report:
        os.makedirs(os.path.dirname(os.path.realpath(a.report)), exist_ok=True)
        open(a.report, "w", encoding="utf-8").write(testo + "\n")
    sys.exit(1 if falliti else 0)


if __name__ == "__main__":
    main()
