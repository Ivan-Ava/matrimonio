"""Crea le versioni da inviare come file: immagine per WhatsApp, anteprima del link, PDF A5 di 3 pagine.

Uso: python3 -I build_export.py <versione> [--url URL_INVITO] [--template ../src/export_template_v1.html]
Scrive in out/<versione>/export/ (cartella nuova: niente viene sovrascritto).
"""
import argparse
import io
import os
import pathlib
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")

import segno  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

import comune as C  # noqa: E402
import ornamenti as O  # noqa: E402

TESTO_WA = {
    "ivan": "Ciao Ivan! Rispondo al vostro invito per il 26 giugno: ",
    "jessica": "Ciao Jessica! Rispondo al vostro invito per il 26 giugno: ",
}


def qr_svg(dati):
    q = segno.make(dati, error="m")
    svg = q.svg_inline(scale=1, border=0, dark="#3a0914", light=None, omitsize=True)
    return svg.replace('class="segno"', 'class="segno" aria-hidden="true" focusable="false"'), q.designator


NOMI_BREVI = {"parco": "Parco Pandora Capannori", "bardotto": "Il Bardotto Nozzano", "comune": "Palazzo comunale Capannori"}


def mappa_breve(chiave):
    """Indirizzo Google Maps corto (nome breve + place_id): QR meno fitto e piu' facile da inquadrare."""
    l = C.LUOGHI[chiave]
    return ("https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote_plus(NOMI_BREVI[chiave])
            + "&query_place_id=" + l["place_id"])


def wa(numero, chi):
    return f"https://wa.me/{numero}?text=" + urllib.parse.quote(TESTO_WA[chi], safe="")


def messaggio(url):
    righe = [
        "Ciao! 💛",
        "Con tanta gioia vi invitiamo al nostro matrimonio:",
        "sabato 26 giugno 2027 alle 11 al Parco Pandora di Segromigno in Monte (Capannori),",
        "e a seguire pranzo e festa al Bardotto, a Nozzano.",
        "",
    ]
    if url:
        righe += ["Qui trovate l’invito completo, con le mappe, il calendario e la conferma della presenza:", url, ""]
    righe += ["Vi chiediamo di farci sapere se ci sarete entro lunedì 31 maggio.", "Un abbraccio,", "Ivan e Jessica"]
    return "\n".join(righe) + "\n"


def costruisci(versione, url="", template=None):
    template = template or os.path.join(C.RADICE, "src", "export_template_v1.html")
    cartella = os.path.join(C.RADICE, "out", versione, "export")
    if os.path.exists(cartella):
        raise SystemExit(f"{cartella} esiste gia': le versioni non si sovrascrivono")
    t = C.leggi(template)
    t = C.rep(t, "/*@@FONTS@@*/", C.leggi(os.path.join(C.RADICE, "assets", "fonts.css")), "font")
    arco = O.arco_salici()
    t = C.rep(t, "@@ARCO@@", arco, "arco immagine")
    t = C.rep(t, "@@ARCO_PDF@@", arco.replace("oroArco", "oroArcoPdf"), "arco PDF")
    t = C.rep(t, "@@SIGILLO_OG@@", O.sigillo("so"), "sigillo anteprima")
    t = C.rep(t, "@@SIGILLO_PDF@@", O.sigillo("sp"), "sigillo PDF")
    for n in "ABCDE":
        if f"@@RAMETTO_{n}@@" in t:   # E dal modello v3 (pagina 4)
            t = C.rep(t, f"@@RAMETTO_{n}@@", O.rametto(f"oroE{n}"), f"rametto {n}")
    foglie = t.count("@@FOGLIA@@")
    if foglie not in (4, 5):
        raise SystemExit(f"foglie dell'elenco: {foglie} (attese 4 o 5)")
    t = C.rep_n(t, "@@FOGLIA@@", O.foglia_elenco(), "foglie", foglie)
    mappe = {k: mappa_breve(k) for k in ("parco", "bardotto", "comune")}
    t = C.rep(t, "@@MAPPA_COMUNE@@", C.e(mappe["comune"]), "mappa comune")
    t = C.rep(t, "@@MAPPA_PARCO@@", C.e(mappe["parco"]), "mappa parco")
    t = C.rep(t, "@@MAPPA_BARDOTTO@@", C.e(mappe["bardotto"]), "mappa Bardotto")
    codici = {}
    for chiave, dati in (("PARCO", mappe["parco"]), ("BARDOTTO", mappe["bardotto"]),
                         ("IVAN", wa(C.TEL_IVAN, "ivan")), ("JESSICA", wa(C.TEL_JESSICA, "jessica"))):
        svg, versione_qr = qr_svg(dati)
        codici[chiave] = (dati, versione_qr)
        t = C.rep(t, f"@@QR_{chiave}@@", svg, f"QR {chiave}")
    t = C.rep(t, "@@WA_IVAN@@", C.e(wa(C.TEL_IVAN, "ivan")), "WhatsApp Ivan")
    t = C.rep(t, "@@WA_JESSICA@@", C.e(wa(C.TEL_JESSICA, "jessica")), "WhatsApp Jessica")
    t = C.rep(t, "@@TEL_IVAN@@", C.TEL_IVAN, "telefono Ivan")
    t = C.rep(t, "@@TEL_JESSICA@@", C.TEL_JESSICA, "telefono Jessica")
    if "@@QR_SITO@@" in t:   # dal modello v3: QR e link all'invito online
        if not url:
            raise SystemExit("il modello v3 ha il QR del sito: serve --url")
        svg, versione_qr = qr_svg(url)
        codici["SITO"] = (url, versione_qr)
        t = C.rep(t, "@@QR_SITO@@", svg, "QR sito")
        t = C.rep_n(t, "@@URL_SITO@@", C.e(url), "link sito", 2)
        t = C.rep(t, "@@URL_SITO_TESTO@@", C.e(url.split("://", 1)[-1].rstrip("/")), "indirizzo leggibile")
    if "@@" in t:
        i = t.index("@@")
        raise SystemExit(f"segnaposto rimasto: {t[i - 30:i + 30]!r}")

    pagina = os.path.join(cartella, f"export_{versione}.html")
    C.scrivi(pagina, t)
    uri = pathlib.Path(pagina).as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(device_scale_factor=2, viewport={"width": 1300, "height": 1400})
        pg = ctx.new_page()
        esterni = []
        pg.on("request", lambda r: esterni.append(r.url) if not r.url.startswith(("file:", "data:")) else None)
        pg.goto(uri)
        pg.evaluate("document.fonts.ready.then(() => true)")
        pg.wait_for_timeout(300)
        for sel, nome, misura in (("#png", "invito-ivan-jessica.png", (1600, 2000)), ("#og", "anteprima-link.png", (1200, 630))):
            grezza = Image.open(io.BytesIO(pg.locator(sel).screenshot(animations="disabled")))
            finale = grezza.convert("RGB").resize(misura, Image.LANCZOS)
            buf = io.BytesIO()
            finale.save(buf, "PNG", optimize=True)
            C.scrivi(os.path.join(cartella, nome), buf.getvalue(), binario=True)
        pg.emulate_media(media="print")
        pdf = pg.pdf(prefer_css_page_size=True, print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                     tagged=True, outline=False)
        C.scrivi(os.path.join(cartella, "invito-ivan-jessica.pdf"), pdf, binario=True)
        browser.close()
    if esterni:
        raise SystemExit(f"richieste esterne durante l'export: {esterni[:3]}")
    C.scrivi(os.path.join(cartella, "messaggio-whatsapp.txt"), messaggio(url))
    for k, (dati, vq) in codici.items():
        print(f"QR {k}: {vq} -> {dati[:70]}")
    print(f"scritti in {cartella}: invito-ivan-jessica.png, anteprima-link.png, invito-ivan-jessica.pdf, messaggio-whatsapp.txt")
    return cartella


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("versione")
    ap.add_argument("--url", default="")
    ap.add_argument("--template", default=None)
    a = ap.parse_args()
    costruisci(a.versione, a.url, a.template)
