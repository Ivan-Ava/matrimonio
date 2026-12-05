"""Template v12 -> v13: la frase d'apertura come una quartina (quattro versi), senza parole sole a fine riga."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v12.html"))
t = rep(t,
        '<p class="verso entra rit2">I rami del salice, intrecciandosi, si fanno riparo:<br>così le nostre vite, unite, sono diventate casa.</p>',
        '<p class="verso entra rit2">I rami del salice, intrecciandosi,<br>si fanno riparo:<br>così le nostre vite, unite,<br>sono diventate casa.</p>',
        "quartina")
t = rep(t,
        "color:var(--inchiostro2);max-width:32ch;margin:0 auto 14px;text-wrap:balance}",
        "color:var(--inchiostro2);max-width:none;margin:0 auto 14px;text-wrap:balance}",
        "larghezza della quartina")
scrivi(os.path.join(RADICE, "src", "invito_template_v13.html"), t)
print("scritto src/invito_template_v13.html")
