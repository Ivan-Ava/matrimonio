"""Template v8 -> v9: pagina pubblicata come artifact di Claude.

L'anteprima di Claude non puo' servire file .ics e, dentro la sua cornice, i download sono bloccati:
li' il tasto «iPhone e Apple» viene nascosto e la nota indica «Google Calendar».
Sul sito definitivo (GitHub Pages) il tasto resta e apre il calendario dell'iPhone.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v8.html"))

t = rep(t,
        "avvia(() => { if (inCornice) $('#notaCal').hidden = false; });\n",
        "avvia(() => { if (inCornice) { $('#notaCal').hidden = false; $('#calApple').hidden = true; } });\n",
        "tasto iPhone nascosto in cornice")
t = rep(t,
        '<p class="nota" id="notaCal" hidden>Se su iPhone il primo tasto non apre nulla, usa «Google Calendar».</p>',
        '<p class="nota" id="notaCal" hidden>Da questa pagina, anche su iPhone, la data si salva con «Google Calendar».</p>',
        "nota calendario")

scrivi(os.path.join(RADICE, "src", "invito_template_v9.html"), t)
print("scritto src/invito_template_v9.html")
