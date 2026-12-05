"""Template v13 -> v14: link personali leggibili anche con maiuscole particolari.

- Codice tutto minuscolo quando basta (#cari-mario-e-lucia, come prima).
- Altrimenti codice con le maiuscole come scritte (#Care-Anna-e-Giulia-De-Santis): chi lo apre vede il saluto identico.
- Esadecimale (#x-...) solo per lettere accentate o simboli, che i link brevi non possono contenere.
- Avviso nel generatore se il saluto supera 90 caratteri (verrebbe accorciato).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v13.html"))

t = rep(t,
        "  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/i.test(grezzo) || grezzo.length > 90) return null;\n",
        "  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/i.test(grezzo) || grezzo.length > 90) return null;\n"
        "  if (/[A-Z]/.test(grezzo)) return scomponi(grezzo.split('-').join(' '));   // con maiuscole: saluto gia' esatto\n",
        "lettura del codice con maiuscole")
t = rep(t,
        "    const ritorno = leggiOspite('#' + breve);\n"
        "    if (ritorno && ritorno.completo === t) return breve;   // il link corto ridà esattamente lo stesso saluto\n"
        "  }\n",
        "    const ritorno = leggiOspite('#' + breve);\n"
        "    if (ritorno && ritorno.completo === t) return breve;   // il link corto ridà esattamente lo stesso saluto\n"
        "    const esatto = t.replace(/ /g, '-');\n"
        "    const ritornoEsatto = leggiOspite('#' + esatto);\n"
        "    if (/[A-Z]/.test(esatto) && ritornoEsatto && ritornoEsatto.completo === t) return esatto;   // maiuscole come scritte\n"
        "  }\n",
        "codice con maiuscole")
t = rep(t,
        "  if (minuscole.length) avvisi.push('Controllate le maiuscole: «' + minuscole.join(' ') + '».');\n",
        "  if (minuscole.length) avvisi.push('Controllate le maiuscole: «' + minuscole.join(' ') + '».');\n"
        "  if (completo.length > 90) avvisi.push('Saluto troppo lungo: l’invitato lo vedrebbe accorciato. Scrivetelo più breve.');\n",
        "avviso saluto lungo")

scrivi(os.path.join(RADICE, "src", "invito_template_v14.html"), t)
print("scritto src/invito_template_v14.html")
