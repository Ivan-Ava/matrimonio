"""Costruisce una versione dell'invito web a partire dal template.

Uso: python3 -I build_invito.py <versione> [--url URL_PUBBLICO] [--sede parco|comune] [--og URL_IMMAGINE] [--out CARTELLA]
Scrive <cartella>/<versione>/invito_ivan_jessica_<versione>.html e il file .ics accanto.
Ogni versione va in una cartella nuova: niente viene sovrascritto.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune as C  # noqa: E402
import ornamenti as O  # noqa: E402


def costruisci(versione, url="", sede="parco", og="", out=None, template=None, generatore=False):
    template = template or os.path.join(C.RADICE, "src", "invito_template_v1.html")
    out = out or os.path.join(C.RADICE, "out")
    t = C.leggi(template)
    assets = os.path.join(C.RADICE, "assets")

    t = C.rep(t, "/*@@FONTS@@*/", C.leggi(os.path.join(assets, "fonts.css")), "font incorporati")
    t = C.rep(t, "@@FAVICON@@", C.data_uri_svg(O.sigillo("fav")), "favicon")
    t = C.rep(t, "@@OG_IMAGE@@", C.e(og or "anteprima-link.png"), "immagine anteprima")
    if "@@OG_URL@@" in t:   # dal template v11
        if url:
            t = C.rep(t, "@@OG_URL@@", C.e(url), "indirizzo per l'anteprima")
        else:
            t = C.rep(t, '<meta property="og:url" content="@@OG_URL@@">\n', "", "senza indirizzo, niente og:url")
    t = C.rep(t, "@@ARCO@@", O.arco_salici(), "arco di salici")
    t = C.rep(t, "@@SIGILLO_BUSTA@@", O.sigillo("sb"), "sigillo della busta")
    t = C.rep(t, "@@SIGILLO_CHIUSURA@@", O.sigillo("sc"), "sigillo di chiusura")
    for n in ("G", "1", "2", "3", "4", "5"):
        t = C.rep(t, f"@@RAMETTO_{n}@@", O.rametto(f"oroR{n}"), f"rametto {n}")
    t = C.rep_n(t, "@@FOGLIA@@", O.foglia_elenco(), "foglie dell'elenco", 5)
    t = C.rep(t, "@@MAPPE_PARCO@@", C.blocco_mappe("parco", "parco"), "mappe parco")
    t = C.rep(t, "@@MAPPE_COMUNE@@", C.blocco_mappe("comune", "comune"), "mappe comune")
    t = C.rep(t, "@@MAPPE_BARDOTTO@@", C.blocco_mappe("bardotto"), "mappe Bardotto")
    t = C.rep(t, "@@MAPPA_COMUNE_GOOGLE@@", C.e(C.url_google_luogo(C.LUOGHI["comune"])), "mappa comune (piano B)")
    t = C.rep(t, "@@ICS_NOME@@", C.NOME_ICS, "file calendario")
    t = C.rep(t, "@@GCAL@@", C.e(C.url_google_calendar(url)), "Google Calendar")
    t = C.rep(t, "@@OUTLOOK@@", C.e(C.url_outlook(url)), "Outlook")
    doppio_calendario = "@@ICS_NOME_COMUNE@@" in t   # dal template v5: calendario anche per il piano B
    if doppio_calendario:
        t = C.rep(t, "@@ICS_NOME_COMUNE@@", C.NOME_ICS_COMUNE, "file calendario piano B")
        t = C.rep(t, "@@GCAL_COMUNE@@", C.e(C.url_google_calendar(url, "comune")), "Google Calendar piano B")
        t = C.rep(t, "@@OUTLOOK_COMUNE@@", C.e(C.url_outlook(url, "comune")), "Outlook piano B")
    t = C.rep_n(t, "@@ICONA_CAL@@", C.ICONA_CAL, "icone calendario", 3)
    t = C.rep_n(t, "@@ICONA_MSG@@", C.ICONA_MSG, "icone WhatsApp", 2)
    t = C.rep_n(t, "@@TEL_IVAN@@", C.TEL_IVAN, "numero di Ivan", 3)
    t = C.rep_n(t, "@@TEL_JESSICA@@", C.TEL_JESSICA, "numero di Jessica", 3)
    t = C.rep(t, "@@SEDE_RITO@@", sede, "sede del rito")
    t = C.rep(t, "@@URL_INVITO@@", url.replace("'", "%27"), "indirizzo pubblico")
    if "@@APRI_GENERATORE@@" in t:   # dal template v10: pagina «Crea i link personali» come build a parte
        t = C.rep(t, "@@APRI_GENERATORE@@", "true" if generatore else "false", "pagina del generatore")
    elif generatore:
        raise SystemExit("questo template non ha la pagina del generatore (serve il v10 o successivo)")

    resto = [s for s in ("@@",) if s in t]
    if resto:
        i = t.index("@@")
        raise SystemExit(f"segnaposto non sostituito vicino a: {t[i - 40:i + 40]!r}")

    config = C.grab(t, "const CONFIG =")
    assert f"sedeRito: '{sede}'" in config, "CONFIG.sedeRito non coerente"
    assert C.TEL_IVAN in config and C.TEL_JESSICA in config, "numeri non presenti in CONFIG"

    if generatore:
        cartella = os.path.join(out, versione, "generatore")
        nome = f"crea_link_ivan_jessica_{versione}.html"
        C.scrivi(os.path.join(cartella, nome), t)
        print(f"scritto {os.path.join(cartella, nome)} ({len(t.encode('utf-8')) / 1024:.0f} KB)")
        return os.path.join(cartella, nome)
    cartella = os.path.join(out, versione)
    nome = f"invito_ivan_jessica_{versione}.html"
    C.scrivi(os.path.join(cartella, nome), t)
    C.scrivi(os.path.join(cartella, C.NOME_ICS), C.crea_ics(url), binario=True)
    if doppio_calendario:
        C.scrivi(os.path.join(cartella, C.NOME_ICS_COMUNE), C.crea_ics(url, sede="comune"), binario=True)
    print(f"scritto {os.path.join(cartella, nome)} ({len(t.encode('utf-8')) / 1024:.0f} KB) e i file .ics")
    return os.path.join(cartella, nome)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("versione")
    ap.add_argument("--url", default="")
    ap.add_argument("--sede", default="parco", choices=("parco", "comune"))
    ap.add_argument("--og", default="")
    ap.add_argument("--out", default=None)
    ap.add_argument("--template", default=None)
    ap.add_argument("--generatore", action="store_true", help="costruisce la pagina «Crea i link personali»")
    a = ap.parse_args()
    costruisci(a.versione, a.url, a.sede, a.og, a.out, a.template, a.generatore)
