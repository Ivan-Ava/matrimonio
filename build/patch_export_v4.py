"""Export v3 -> v4: frase d'apertura su due versi; pagina 3 del PDF («La giornata») con caratteri e codici QR piu' grandi."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "export_template_v3.html"))
t = rep(t,
        '<p class="verso">I rami del salice, intrecciandosi, si fanno riparo: così le nostre vite, unite, sono diventate casa.</p>',
        '<p class="verso">I rami del salice, intrecciandosi, si fanno riparo:<br>così le nostre vite, unite, sono diventate casa.</p>',
        "a capo nella frase")
t = rep(t, '<section class="pagina pg-dettagli">', '<section class="pagina pg-dettagli pg-giornata">', "classe pagina 3")
t = rep(t,
        ".pg-dettagli .tappa+.tappa{padding-top:14px}",
        ".pg-dettagli .tappa+.tappa{padding-top:14px}\n"
        ".pg-giornata h2{font-size:25px}\n"
        ".pg-giornata .rametto{width:40mm;margin:7px auto 18px}\n"
        ".pg-giornata .tappa{grid-template-columns:minmax(0,1fr) 27mm;gap:0 6mm;padding:0 0 20px}\n"
        ".pg-giornata .tappa+.tappa{padding-top:20px}\n"
        ".pg-giornata .tappa-ora{font-size:13px}\n"
        ".pg-giornata .tappa h3{font-size:20px;margin-top:5px}\n"
        ".pg-giornata .tappa p{font-size:14px;line-height:1.5}\n"
        ".pg-giornata .tappa .nota{font-size:13px;margin-top:7px}\n"
        ".pg-giornata .qr svg{width:27mm;height:27mm}\n"
        ".pg-giornata .qr span{font-size:10.5px;margin-top:4px}",
        "pagina 3 piu' leggibile")
scrivi(os.path.join(RADICE, "src", "export_template_v4.html"), t)
print("scritto src/export_template_v4.html")
