"""Template v11 -> v12: la frase d'apertura va a capo dopo i due punti (due versi), su telefono e computer."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v11.html"))
t = rep(t,
        '<p class="verso entra rit2">I rami del salice, intrecciandosi, si fanno riparo: così le nostre vite, unite, sono diventate casa.</p>',
        '<p class="verso entra rit2">I rami del salice, intrecciandosi, si fanno riparo:<br>così le nostre vite, unite, sono diventate casa.</p>',
        "a capo nella frase")
scrivi(os.path.join(RADICE, "src", "invito_template_v12.html"), t)
print("scritto src/invito_template_v12.html")
