"""Export v1 -> v2.

- Nel PDF le scritte dorate diventano testo SVG con sfumatura: il ritaglio CSS del testo lasciava sottili righe nei lettori PDF.
- Numeri allineati ovunque (la scorciatoia CSS "font:" azzerava l'impostazione).
- Collegamento «mappa» nel PDF in bordeaux.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

CHIARO = ('<stop offset="0" stop-color="#7d5b22"/><stop offset=".22" stop-color="#b08a43"/><stop offset=".44" stop-color="#e7d29a"/>'
          '<stop offset=".6" stop-color="#c9a457"/><stop offset=".8" stop-color="#9c7531"/><stop offset="1" stop-color="#d9bd78"/>')
SCURO = ('<stop offset="0" stop-color="#6f4f1c"/><stop offset=".22" stop-color="#a07a35"/><stop offset=".44" stop-color="#d6bb76"/>'
         '<stop offset=".6" stop-color="#b18c45"/><stop offset=".8" stop-color="#8a6629"/><stop offset="1" stop-color="#c2a05c"/>')


def svg_oro(id_, stops, larg, alt, base, corpo, testo, etichetta):
    return (f'<svg class="svg-oro" width="{larg}" height="{alt}" viewBox="0 0 {larg} {alt}" role="img" aria-label="{etichetta}">'
            f'<defs><linearGradient id="{id_}" x1="0" y1="0" x2="1" y2="0">{stops}</linearGradient></defs>'
            f'<text x="{larg / 2:g}" y="{base}" text-anchor="middle" fill="url(#{id_})" font-family="Pinyon Script" font-size="{corpo}">{testo}</text></svg>')


def coppia(corpo_amp):
    return f'Ivan <tspan font-family="Cormorant Garamond" font-style="italic" font-size="{corpo_amp}">&amp;</tspan> Jessica'


t = leggi(os.path.join(RADICE, "src", "export_template_v1.html"))

t = rep(t, "*{box-sizing:border-box;margin:0;padding:0;font-variant-numeric:lining-nums}",
        "*{box-sizing:border-box;margin:0;padding:0}\n*,*::before,*::after{font-variant-numeric:lining-nums!important}", "numeri allineati")
t = rep(t, ".sigillo-svg{display:block;width:100%;height:100%}",
        ".sigillo-svg{display:block;width:100%;height:100%}\n.svg-oro{display:block;margin:0 auto;overflow:visible}", "stile svg oro")
t = rep(t, ".tappa .nota b{color:var(--bordeaux);font-weight:600}",
        ".tappa .nota b{color:var(--bordeaux);font-weight:600}\n.tappa .nota a{color:var(--bordeaux)}", "colore link mappa")

# copertina
t = rep(t,
        '<section class="pagina copertina">\n    <p class="nomi oro">Ivan <span class="amp">&amp;</span> Jessica</p>',
        '<section class="pagina copertina">\n    ' + svg_oro("gCop", CHIARO, 470, 92, 62, 58, coppia(46), "Ivan e Jessica"),
        "nomi copertina")
# pagina dell'invito: nomi uno sopra l'altro
t = rep(t,
        '<p class="nomi"><span class="nome oro-scuro">Ivan</span><span class="e">&amp;</span><span class="nome oro-scuro">Jessica</span></p>',
        '<div class="nomi">' + svg_oro("gN1", SCURO, 300, 62, 46, 54, "Ivan", "Ivan")
        + '<span class="e">&amp;</span>' + svg_oro("gN2", SCURO, 300, 62, 46, 54, "Jessica", "Jessica") + "</div>",
        "nomi pagina invito")
# firma dei dettagli
t = rep(t,
        '<div class="firma-pdf"><p class="f oro-scuro">Ivan <span class="amp">&amp;</span> Jessica</p>',
        '<div class="firma-pdf">' + svg_oro("gFi", SCURO, 260, 44, 31, 30, coppia(24), "Ivan e Jessica"),
        "firma")

scrivi(os.path.join(RADICE, "src", "export_template_v2.html"), t)
print("scritto src/export_template_v2.html")
