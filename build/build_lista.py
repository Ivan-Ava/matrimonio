"""Costruisce la pagina «Ivan & Jessica · Lista degli invitati» a partire dal suo modello.

Uso: python3 -I build_lista.py <versione> --template ../src/lista_template_v1.html [--invito ../src/invito_template_v15.html]
     [--generatore ../out/v15/generatore/crea_link_ivan_jessica_v15.html] [--url URL]
Scrive out/lista/<versione>/lista_invitati_<versione>.html. Niente viene sovrascritto.

Le funzioni che creano saluto, link personale e messaggio WhatsApp NON sono riscritte: vengono prese con grab()
dal modello dell'invito (le stesse della pagina «Crea i link personali»), così lista e invito non possono divergere.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune as C  # noqa: E402
import ornamenti as O  # noqa: E402

URL_UFFICIALE = "https://ivan-ava.github.io/matrimonio/"
FUNZIONI = [
    "function daEsadecimale(h)",
    "function scomponi(testo)",
    "function leggiOspite(hash)",
    "function inEsadecimale(s)",
    "function codiceOspite(testo)",
    "function riga(testo)",
]
# caratteri usati dalla lista: Pinyon Script per i nomi, Cormorant Garamond 500, 600 e corsivo 500
FONT_USATI = {("Pinyon Script", "normal", "400"), ("Cormorant Garamond", "normal", "500"),
              ("Cormorant Garamond", "normal", "600"), ("Cormorant Garamond", "italic", "500")}


def una_volta(testo, pezzo, etichetta):
    n = testo.count(pezzo)
    if n != 1:
        raise SystemExit(f"[{etichetta}] {n} occorrenze di {pezzo[:60]!r} (attesa 1)")


def funzioni_link(invito):
    """Costanti e funzioni del link personale, copiate parola per parola dal modello dell'invito."""
    inizio = "const SALUTI = ["
    ultima = "const TESTO_S = "
    una_volta(invito, inizio, "costanti")
    una_volta(invito, ultima, "testo singolare")
    i = invito.index(inizio)
    j = invito.index("\n", invito.index(ultima))
    pezzi = [invito[i:j]]
    m = "const maiuscola = w => "
    una_volta(invito, m, "maiuscola")
    k = invito.index(m)
    pezzi.append(invito[k:invito.index("\n", k)])
    for firma in FUNZIONI:
        una_volta(invito, firma, firma)
        pezzi.append(firma + " " + C.grab(invito, firma))
    return ("/* ---------- dall'invito (" + "stesse funzioni di «Crea i link personali») ---------- */\n"
            + "\n".join(pezzi) + "\n/* ---------- fine delle funzioni dell'invito ---------- */")


def font_lista():
    css = C.leggi(os.path.join(C.RADICE, "assets", "fonts.css"))
    blocchi = re.findall(r"@font-face\{[^}]*\}", css)
    scelti = []
    for b in blocchi:
        fam = re.search(r"font-family:'([^']+)'", b).group(1)
        stile = re.search(r"font-style:([a-z]+)", b).group(1)
        peso = re.search(r"font-weight:(\d+)", b).group(1)
        if (fam, stile, peso) in FONT_USATI:
            scelti.append(b)
    if len(scelti) != len(FONT_USATI):
        raise SystemExit(f"[font] trovati {len(scelti)} caratteri su {len(FONT_USATI)}")
    return "\n".join(scelti)


def costruisci(versione, template, invito, url, out=None, generatore=None):
    t = C.leggi(template)
    inv = C.leggi(invito)
    blocco = funzioni_link(inv)
    t = C.rep(t, "/*@@FONTS@@*/", font_lista(), "font incorporati")
    t = C.rep(t, "@@FAVICON@@", C.data_uri_svg(O.sigillo("fav")), "favicon")
    t = C.rep(t, "@@SIGILLO@@", O.sigillo("sl"), "sigillo in testa")
    t = C.rep(t, "@@RAMETTO@@", O.rametto("oroLista"), "rametto della lista vuota")
    t = C.rep_n(t, "@@FOGLIA@@", O.foglia_elenco(), "foglie dei passi", 3)
    t = C.rep(t, "/*@@FUNZIONI_LINK@@*/", blocco, "funzioni del link")
    t = C.rep(t, "@@URL_INVITO@@", url.replace("'", "%27"), "indirizzo del sito")
    if "@@" in t:
        i = t.index("@@")
        raise SystemExit(f"segnaposto non sostituito vicino a: {t[i - 40:i + 40]!r}")

    # controllo: ogni funzione presa dall'invito c'e' identica anche nella pagina «Crea i link personali»
    gen = generatore or os.path.join(C.RADICE, "out", "v15", "generatore", "crea_link_ivan_jessica_v15.html")
    nome_gen = os.path.basename(gen)
    if os.path.exists(gen):
        g = C.leggi(gen)
        for firma in FUNZIONI:
            corpo = firma + " " + C.grab(inv, firma)
            if corpo not in g:
                raise SystemExit(f"[controllo] {firma} diversa da quella di {nome_gen}")
        print(f"funzioni del link identiche a {nome_gen}")

    out = out or os.path.join(C.RADICE, "out", "lista")
    percorso = os.path.join(out, versione, f"lista_invitati_{versione}.html")
    C.scrivi(percorso, t)
    print(f"scritto {percorso} ({len(t.encode('utf-8')) / 1024:.0f} KB)")
    return percorso


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("versione")
    a.add_argument("--template", required=True)
    a.add_argument("--invito", default=os.path.join(C.RADICE, "src", "invito_template_v15.html"))
    a.add_argument("--url", default=URL_UFFICIALE)
    a.add_argument("--out")
    a.add_argument("--generatore", default=None, help="pagina «Crea i link personali» con cui confrontare le funzioni del link")
    x = a.parse_args()
    costruisci(x.versione, x.template, x.invito, x.url, x.out, x.generatore)
