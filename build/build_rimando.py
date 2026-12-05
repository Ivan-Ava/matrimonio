"""Costruisce la pagina di rimando che sostituisce l'invito su Claude: porta all'invito ufficiale su GitHub.

Uso: python3 -I build_rimando.py <versione> --url URL_UFFICIALE [--template ../src/rimando_v1.html]
Scrive out/<versione>/rimando/index.html (cartella nuova: niente viene sovrascritto).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune as C  # noqa: E402
import ornamenti as O  # noqa: E402


def costruisci(versione, url, template=None):
    if not url.startswith("https://"):
        raise SystemExit("serve l'indirizzo ufficiale https://")
    template = template or os.path.join(C.RADICE, "src", "rimando_v1.html")
    t = C.leggi(template)
    t = C.rep(t, "/*@@FONTS@@*/", C.leggi(os.path.join(C.RADICE, "assets", "fonts.css")), "font")
    t = C.rep(t, "@@FAVICON@@", C.data_uri_svg(O.sigillo("fav")), "favicon")
    t = C.rep(t, "@@SIGILLO@@", O.sigillo("sr"), "sigillo")
    t = C.rep(t, "@@URL@@", C.e(url), "indirizzo")
    t = C.rep(t, "@@URL_TESTO@@", C.e(url.split("://", 1)[1].rstrip("/")), "indirizzo leggibile")
    if "@@" in t:
        raise SystemExit("segnaposto rimasto")
    uscita = os.path.join(C.RADICE, "out", versione, "rimando", "index.html")
    C.scrivi(uscita, t)
    print("scritto", uscita)
    return uscita


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("versione")
    ap.add_argument("--url", required=True)
    ap.add_argument("--template", default=None)
    a = ap.parse_args()
    costruisci(a.versione, a.url, a.template)
