"""Template v14 -> v15: un solo indirizzo ufficiale (GitHub) e parole senza doppi sensi.

- Generatore: se la build ha l'indirizzo del sito (CONFIG.urlInvito), il campo e' fisso su quello e un indirizzo
  salvato prima nel telefono (per esempio un link di Claude) viene ignorato: tutti i link portano a GitHub.
- Il tasto «Anteprima» diventa «Guarda l'invito»; testi del generatore riscritti di conseguenza.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v14.html"))

t = rep(t,
        "      <p>Scrivete i nomi e premete «Crea i link»: «Anteprima» vi mostra l’invito come lo vedrà ciascuno. "
        "Il link e il tasto per WhatsApp compaiono quando c’è l’indirizzo pubblico dell’invito.</p>",
        "      <p>Scrivete i nomi e premete «Crea i link»: per ognuno avete il link, il tasto per mandarlo su WhatsApp "
        "e «Guarda l’invito», che vi mostra busta e invito come li vedrà quella persona.</p>",
        "spiegazione generatore")
t = rep(t, '<label for="gUrl">Indirizzo dell’invito</label>', '<label for="gUrl">Indirizzo del sito con l’invito</label>', "etichetta indirizzo")
t = rep(t,
        '<p class="aiuto" id="gUrlAiuto">L’indirizzo pubblico del vostro invito, quello di GitHub Pages. '
        'Senza indirizzo potete comunque vedere le anteprime.</p>',
        '<p class="aiuto" id="gUrlAiuto">L’indirizzo pubblico del sito con l’invito. Senza indirizzo potete comunque guardare gli inviti.</p>',
        "aiuto indirizzo")
t = rep(t,
        "    lista.append(creaElemento('li', 'g-avviso', 'Manca l’indirizzo pubblico dell’invito: intanto potete vedere le anteprime. '\n"
        "      + 'Quando l’avete, scrivetelo sopra e premete di nuovo «Crea i link».'));\n",
        "    lista.append(creaElemento('li', 'g-avviso', 'Manca l’indirizzo del sito: intanto potete guardare gli inviti. '\n"
        "      + 'Quando l’avete, scrivetelo sopra e premete di nuovo «Crea i link».'));\n",
        "avviso senza indirizzo")
t = rep(t, "    const prova = creaElemento('button', 'btn g-prova', 'Anteprima');\n",
        "    const prova = creaElemento('button', 'btn g-prova', 'Guarda l’invito');\n", "nome del tasto")
t = rep(t,
        "  const predefinito = inCornice ? CONFIG.urlInvito : (/^https?:/.test(location.protocol) ? location.origin + location.pathname : CONFIG.urlInvito);\n"
        "  $('#gUrl').value = memoria.leggi('ij-gen-url') || predefinito || '';\n",
        "  const ufficiale = CONFIG.urlInvito;   // indirizzo del sito scritto nella build: se c'e', i link portano sempre li'\n"
        "  const campoUrl = $('#gUrl');\n"
        "  if (ufficiale) {\n"
        "    campoUrl.value = ufficiale;\n"
        "    campoUrl.readOnly = true;\n"
        "    $('#gUrlAiuto').textContent = 'È il sito su GitHub, l’unico da mandare agli invitati: tutti i link portano lì.';\n"
        "  } else {\n"
        "    const predefinito = /^https?:/.test(location.protocol) && !inCornice ? location.origin + location.pathname : '';\n"
        "    campoUrl.value = memoria.leggi('ij-gen-url') || predefinito;\n"
        "  }\n",
        "indirizzo fisso")
t = rep(t, "input[aria-invalid=true]{border-color:var(--bordeaux);background:var(--rosa)}",
        "input[aria-invalid=true]{border-color:var(--bordeaux);background:var(--rosa)}\n"
        "input[readonly]{background:#f7f2ea;color:var(--inchiostro2);border-color:#e6d8bf}",
        "stile campo fisso")

assert "'Anteprima'" not in t
scrivi(os.path.join(RADICE, "src", "invito_template_v15.html"), t)
print("scritto src/invito_template_v15.html")
