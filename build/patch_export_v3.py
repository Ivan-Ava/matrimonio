"""Export v2 -> v3.

- Nuova frase d'apertura (come la pagina v11).
- Immagine WhatsApp: «Conferma entro…» -> «Risposta entro…» (non si legge come un ordine).
- PDF su 4 pagine: la pagina 3 tiene solo il programma; la nuova pagina 4 ha «Ci sarete?», il QR e il link
  all'invito online, i consigli (cinque, come sulla pagina) e la firma.
- Frase del piano B nel PDF riscritta: «(vedi la mappa)» invece di «sempre alle 11: mappa».
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "export_template_v2.html"))

t = rep(t,
        '<p class="verso">Come i rami di salice che, intrecciandosi, si fanno più forti, le nostre vite hanno scelto un’unica strada.</p>',
        '<p class="verso">I rami del salice, intrecciandosi, si fanno riparo: così le nostre vite, unite, sono diventate casa.</p>',
        "frase d'apertura")
t = rep(t, '<p class="rsvp-t">Conferma entro lunedì 31 maggio</p>', '<p class="rsvp-t">Risposta entro lunedì 31 maggio</p>', "risposta entro")
t = rep(t,
        'sempre alle 11: <a href="@@MAPPA_COMUNE@@">mappa</a>. Ve lo diremo su WhatsApp entro giovedì 24 giugno.</p>',
        '(<a href="@@MAPPA_COMUNE@@">vedi la mappa</a>), sempre alle 11. Ve lo diremo su WhatsApp entro giovedì 24 giugno.</p>',
        "frase piano B")
t = rep(t,
        "\n    <div class=\"sezione\">\n      <h2>Ci sarete?</h2>\n      @@RAMETTO_D@@\n",
        "\n  </section>\n\n  <section class=\"pagina pg-dettagli pg-conferma\">\n    <h2>Ci sarete?</h2>\n    @@RAMETTO_D@@\n    <div>\n",
        "nuova pagina 4")
t = rep(t,
        "    <div class=\"sezione\">\n      <ul class=\"info\">\n"
        "        <li>@@FOGLIA@@<p><strong>Un tocco di bordeaux:</strong> è il colore del nostro giorno.</p></li>\n"
        "        <li>@@FOGLIA@@<p><strong>Sul prato:</strong> meglio scarpe comode o tacchi larghi.</p></li>\n"
        "        <li>@@FOGLIA@@<p><strong>I più piccoli</strong> sono i benvenuti: al Bardotto ci sono prati e animali.</p></li>\n"
        "        <li>@@FOGLIA@@<p><strong>Il regalo:</strong> il dono più bello sarà avervi con noi.</p></li>\n"
        "      </ul>\n    </div>\n",
        "    <div class=\"online\">\n"
        "      <a class=\"qr\" href=\"@@URL_SITO@@\">@@QR_SITO@@</a>\n"
        "      <div><b>L’invito completo, online</b><p>Mappe, calendario e conferma in un tocco: inquadra il codice "
        "o apri <a href=\"@@URL_SITO@@\">@@URL_SITO_TESTO@@</a></p></div>\n"
        "    </div>\n\n"
        "    <h2 class=\"h2-info\">Buono a sapersi</h2>\n"
        "    @@RAMETTO_E@@\n"
        "    <ul class=\"info\">\n"
        "      <li>@@FOGLIA@@<p><strong>Un tocco di bordeaux:</strong> è il colore del nostro giorno; se vi va, portatene un dettaglio.</p></li>\n"
        "      <li>@@FOGLIA@@<p><strong>Sul prato:</strong> il rito è all’aperto, meglio scarpe comode o tacchi larghi.</p></li>\n"
        "      <li>@@FOGLIA@@<p><strong>Il sole d’estate:</strong> a fine giugno fa caldo, un cappello e un po’ d’acqua non guastano.</p></li>\n"
        "      <li>@@FOGLIA@@<p><strong>I più piccoli</strong> sono i benvenuti: al Bardotto ci sono prati e gli animali della fattoria.</p></li>\n"
        "      <li>@@FOGLIA@@<p><strong>Il regalo:</strong> il dono più bello sarà avervi con noi.</p></li>\n"
        "    </ul>\n",
        "consigli e invito online")
t = rep(t,
        ".firma-pdf{text-align:center;margin-top:10px}",
        ".firma-pdf{text-align:center;margin-top:14px}\n"
        ".pg-conferma .entro{margin-top:2px}\n"
        ".online{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:5mm;align-items:center;border:1px solid #e6d8bf;border-radius:10px;padding:3.5mm;margin-top:6mm}\n"
        ".online .qr svg{width:24mm;height:24mm}\n"
        ".online b{display:block;font:600 15px/1.25 var(--serif);color:var(--inchiostro)}\n"
        ".online p{font-size:12px;line-height:1.45;color:var(--inchiostro2);margin-top:3px}\n"
        ".online a{color:var(--bordeaux);font-weight:600;text-decoration:none}\n"
        ".h2-info{margin-top:9mm}\n"
        ".pg-conferma .info{grid-template-columns:minmax(0,1fr);gap:7px;margin-top:4px}\n"
        ".pg-conferma .info li{font-size:12.5px}\n"
        ".pg-dettagli .tappa{padding-bottom:14px}\n"
        ".pg-dettagli .tappa+.tappa{padding-top:14px}",
        "stili pagina 4")

scrivi(os.path.join(RADICE, "src", "export_template_v3.html"), t)
print("scritto src/export_template_v3.html")
