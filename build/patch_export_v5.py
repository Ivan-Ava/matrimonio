"""Export v4 -> v5: quartina nel PDF; «Buono a sapersi» passa in pagina 3 accanto al programma;
la pagina 4 («Ci sarete?», invito online, firma) e' centrata in verticale."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "export_template_v4.html"))
t = rep(t,
        '<p class="verso">I rami del salice, intrecciandosi, si fanno riparo:<br>così le nostre vite, unite, sono diventate casa.</p>',
        '<p class="verso">I rami del salice, intrecciandosi,<br>si fanno riparo:<br>così le nostre vite, unite,<br>sono diventate casa.</p>',
        "quartina")
t = rep(t, ".pg-invito .verso{font:italic 500 14px/1.45 var(--serif);color:var(--inchiostro2);max-width:76mm;margin-bottom:6px}",
        ".pg-invito .verso{font:italic 500 14px/1.45 var(--serif);color:var(--inchiostro2);max-width:none;margin-bottom:6px}",
        "larghezza quartina")

inizio = t.index('    <h2 class="h2-info">Buono a sapersi</h2>\n')
fine = t.index('    </ul>\n', inizio) + len('    </ul>\n')
consigli = t[inizio:fine]
t = t[:inizio] + t[fine:]
t = rep(t,
        "\n  </section>\n\n  <section class=\"pagina pg-dettagli pg-conferma\">\n",
        "\n" + consigli + "  </section>\n\n  <section class=\"pagina pg-dettagli pg-conferma\">\n",
        "consigli in pagina 3")
t = rep(t,
        ".pg-conferma .info{grid-template-columns:minmax(0,1fr);gap:7px;margin-top:4px}\n"
        ".pg-conferma .info li{font-size:12.5px}\n",
        ".pg-giornata .info{grid-template-columns:minmax(0,1fr);gap:7px;margin-top:4px}\n"
        ".pg-giornata .info li{font-size:13px}\n"
        ".pg-giornata .h2-info{margin-top:6mm}\n"
        ".pg-conferma{display:flex;flex-direction:column;justify-content:center}\n",
        "stili consigli e pagina 4")
scrivi(os.path.join(RADICE, "src", "export_template_v5.html"), t)
print("scritto src/export_template_v5.html")
