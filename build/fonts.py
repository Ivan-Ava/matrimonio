"""Crea fonts.css con i caratteri incorporati (data URI base64, licenza SIL OFL).

Pinyon Script 400 per i nomi, Cormorant Garamond 400/500/600/700 e corsivo 400/500.
Uso: python3 -I fonts.py <cartella_node_modules_fontsource> <file_css_uscita>
"""
import base64
import os
import sys

# sottoinsieme "latin" di Fontsource: copre italiano, accenti e simboli comuni
UNICODE_LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, "
                 "U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, "
                 "U+2212, U+2215, U+FEFF, U+FFFD")

FONT = [
    ("Pinyon Script", "pinyon-script/files/pinyon-script-latin-400-normal.woff2", 400, "normal"),
    ("Cormorant Garamond", "cormorant-garamond/files/cormorant-garamond-latin-400-normal.woff2", 400, "normal"),
    ("Cormorant Garamond", "cormorant-garamond/files/cormorant-garamond-latin-500-normal.woff2", 500, "normal"),
    ("Cormorant Garamond", "cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2", 600, "normal"),
    ("Cormorant Garamond", "cormorant-garamond/files/cormorant-garamond-latin-700-normal.woff2", 700, "normal"),
    ("Cormorant Garamond", "cormorant-garamond/files/cormorant-garamond-latin-400-italic.woff2", 400, "italic"),
    ("Cormorant Garamond", "cormorant-garamond/files/cormorant-garamond-latin-500-italic.woff2", 500, "italic"),
]


def main(base, uscita):
    blocchi = []
    totale = 0
    for famiglia, rel, peso, stile in FONT:
        percorso = os.path.join(base, rel)
        with open(percorso, "rb") as fh:
            dati = fh.read()
        totale += len(dati)
        b64 = base64.b64encode(dati).decode("ascii")
        blocchi.append(
            "@font-face{"
            f"font-family:'{famiglia}';font-style:{stile};font-weight:{peso};font-display:block;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');"
            f"unicode-range:{UNICODE_LATIN};"
            "}"
        )
    css = "\n".join(blocchi)
    with open(uscita, "w", encoding="ascii") as fh:
        fh.write(css)
    print(f"{len(FONT)} font, {totale / 1024:.0f} KB originali, CSS {len(css) / 1024:.0f} KB -> {uscita}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
