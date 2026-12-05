"""Template v9 -> v10: link personali facili da trovare e da provare dal telefono.

- Pagina «Crea i link personali» apribile senza #crea (CONFIG.apriGeneratore = true in una build a parte).
- Spiegazione con esempio in cima al generatore.
- Tasto «Anteprima» per ogni invitato: busta e invito come li vedra' lui, anche senza indirizzo pubblico.
- Senza indirizzo pubblico la lista si crea lo stesso (solo anteprime) con un avviso; con l'indirizzo compaiono link e WhatsApp.
- La busta e' ricordata per ogni nome: ogni link personale la mostra la prima volta che lo si apre su quel telefono.
- Dopo un'anteprima la pagina si posiziona sull'invito.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v9.html"))

# 1. Configurazione: pagina del generatore come build separata
t = rep(t,
        "  urlInvito: '@@URL_INVITO@@',          // indirizzo pubblico dell'invito, usato dal generatore di link\n",
        "  urlInvito: '@@URL_INVITO@@',          // indirizzo pubblico dell'invito, usato dal generatore di link\n"
        "  apriGeneratore: @@APRI_GENERATORE@@,  // true solo nella pagina «Crea i link personali»\n",
        "opzione apriGeneratore")
t = rep(t,
        "const generatore = String(location.hash).toLowerCase() === '#crea';\n",
        "const generatore = CONFIG.apriGeneratore === true || String(location.hash).toLowerCase() === '#crea';\n",
        "generatore da configurazione")

# 2. Spiegazione in cima al generatore e aiuto sull'indirizzo
t = rep(t,
        '    <p class="intro">Questa parte la vedete solo voi due. Scrivete un invitato per riga, con il saluto davanti: '
        'per ognuno ottenete il link con il suo nome e il messaggio pronto per WhatsApp.</p>\n',
        '    <p class="intro">Questa parte la vedete solo voi due.</p>\n'
        '    <div class="spiega">\n'
        '      <p><strong>Come funziona.</strong> Ogni invitato riceve l’indirizzo dell’invito con il suo nome in fondo, dopo il simbolo #, '
        'per esempio <span class="esempio">…/#cari-mario-e-lucia</span>. Aprendolo trova «per Mario e Lucia» sotto la busta '
        'e «Cari Mario e Lucia,» in cima all’invito.</p>\n'
        '      <p>Scrivete i nomi e premete «Crea i link»: «Anteprima» vi mostra l’invito come lo vedrà ciascuno. '
        'Il link e il tasto per WhatsApp compaiono quando c’è l’indirizzo pubblico dell’invito.</p>\n'
        '    </div>\n',
        "spiegazione generatore")
t = rep(t,
        '      <input id="gUrl" type="url" inputmode="url" autocomplete="off" spellcheck="false" placeholder="https://...">\n'
        '    </div>\n',
        '      <input id="gUrl" type="url" inputmode="url" autocomplete="off" spellcheck="false" placeholder="https://..." aria-describedby="gUrlAiuto">\n'
        '      <p class="aiuto" id="gUrlAiuto">Quello di GitHub Pages, oppure quello che vi dà Claude quando condividete l’invito. '
        'Senza indirizzo potete comunque vedere le anteprime.</p>\n'
        '    </div>\n',
        "aiuto indirizzo")
t = rep(t,
        ".fuori-vista{position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;pointer-events:none}",
        ".fuori-vista{position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;pointer-events:none}\n"
        ".spiega{background:var(--rosa);border-radius:14px;padding:14px 16px;margin:0 0 20px;font-size:17.5px;line-height:1.5;color:var(--inchiostro2)}\n"
        ".spiega p+p{margin-top:8px}\n"
        ".spiega strong{color:var(--bordeaux);font-weight:600}\n"
        ".esempio{font-weight:600;color:var(--bordeaux);white-space:nowrap}\n"
        ".g-lista li.g-avviso{background:var(--rosa);border-color:transparent;font-size:16.5px;line-height:1.45;color:var(--inchiostro2)}",
        "stili spiegazione e avviso")

# 3. Invitato applicabile in qualsiasi momento (serve all'anteprima) e busta ricordata per ogni nome
t = rep(t,
        "const ospite = leggiOspite(location.hash);\n"
        "function applicaOspite() {\n"
        "  if (!ospite) return;\n"
        "  const s = $('#saluto');\n"
        "  s.textContent = ospite.completo + ',';\n"
        "  s.hidden = false;\n"
        "  const per = $('#bustaPer');\n"
        "  per.textContent = 'per ' + (ospite.famiglia ? 'la ' + ospite.nomi.charAt(0).toLowerCase() + ospite.nomi.slice(1) : ospite.nomi);\n"
        "  per.hidden = false;\n"
        "  if (ospite.singolare) $$('[data-num]').forEach(el => { el.hidden = el.dataset.num !== 's'; });\n"
        "  $('#fNome').value = ospite.nomi.charAt(0).toUpperCase() + ospite.nomi.slice(1);\n"
        "  $('#fAdulti').value = ospite.singolare ? 1 : 2;\n"
        "}\n",
        "const ospite = leggiOspite(location.hash);\n"
        "const chiaveBusta = 'ij-busta-aperta' + (ospite ? ':' + String(location.hash).slice(1).toLowerCase().slice(0, 200) : '');\n"
        "function impostaOspite(o) {\n"
        "  const s = $('#saluto');\n"
        "  const per = $('#bustaPer');\n"
        "  s.hidden = per.hidden = !o;\n"
        "  s.textContent = o ? o.completo + ',' : '';\n"
        "  per.textContent = o ? 'per ' + (o.famiglia ? 'la ' + o.nomi.charAt(0).toLowerCase() + o.nomi.slice(1) : o.nomi) : '';\n"
        "  const num = o && o.singolare ? 's' : 'p';\n"
        "  $$('[data-num]').forEach(el => { el.hidden = el.dataset.num !== num; });\n"
        "  $('#fNome').value = o ? o.nomi.charAt(0).toUpperCase() + o.nomi.slice(1) : '';\n"
        "  $('#fAdulti').value = o && !o.singolare ? 2 : 1;\n"
        "}\n"
        "function applicaOspite() {\n"
        "  if (ospite) impostaOspite(ospite);\n"
        "}\n",
        "invitato riapplicabile")
t = rep(t, "  memoria.scrivi('ij-busta-aperta', '1');\n", "  memoria.scrivi(chiaveBusta, '1');\n", "memoria busta per nome")
t = rep(t,
        "avvia(preparaBusta, !generatore && memoria.leggi('ij-busta-aperta') !== '1');\n",
        "avvia(preparaBusta, !generatore && memoria.leggi(chiaveBusta) !== '1');\n",
        "busta alla prima apertura di ogni nome")

# 4. Dopo un'anteprima dal generatore la pagina va sull'invito, non in cima
t = rep(t,
        "  apertura = false;\n  window.scrollTo(0, 0);\n",
        "  apertura = false;\n"
        "  if ($('#crea').hidden) window.scrollTo(0, 0);\n"
        "  else $('.invito').scrollIntoView({ block: 'start' });\n",
        "posizione dopo l'anteprima")

# 5. Lista del generatore: anteprima sempre, link e WhatsApp solo con l'indirizzo pubblico
t = rep(t,
        "function creaLink() {\n"
        "  const base = baseInvito();\n"
        "  const lista = $('#gLista');\n",
        "function creaLink() {\n"
        "  const base = baseInvito();\n"
        "  const conIndirizzo = /^https?:\\/\\/\\S+$/i.test(base);\n"
        "  const lista = $('#gLista');\n",
        "indirizzo facoltativo")
t = rep(t,
        "  if (!/^https?:\\/\\//i.test(base)) {\n"
        "    lista.append(creaElemento('li', 'errore', 'Scrivete prima l’indirizzo dell’invito, che inizia con https://'));\n"
        "    return;\n"
        "  }\n"
        "  const righe = $('#gNomi').value.split('\\n').map(riga).filter(Boolean);\n"
        "  if (!righe.length) {\n"
        "    lista.append(creaElemento('li', 'errore', 'Scrivete almeno un invitato.'));\n"
        "    return;\n"
        "  }\n"
        "  righe.forEach(r => {\n"
        "    const link = base + '#' + codiceOspite(r.completo);\n"
        "    const modello = r.singolare ? $('#gTestoS').value : $('#gTestoP').value;\n"
        "    const messaggio = modello.split('[SALUTO]').join(r.completo).split('[LINK]').join(link);\n"
        "    const li = creaElemento('li');\n"
        "    li.append(creaElemento('p', 'g-saluto', r.completo));\n"
        "    const pl = creaElemento('p', 'g-link');\n"
        "    const a = creaElemento('a', null, link);\n"
        "    a.href = link; a.target = '_blank'; a.rel = 'noopener';\n"
        "    pl.append(a);\n"
        "    li.append(pl);\n"
        "    const az = creaElemento('div', 'g-azioni');\n"
        "    const wa = creaElemento('a', 'btn primario', 'Invia su WhatsApp');\n"
        "    wa.href = 'https://wa.me/?text=' + encodeURIComponent(messaggio); wa.target = '_blank'; wa.rel = 'noopener';\n"
        "    const copia = creaElemento('button', 'btn', 'Copia il messaggio');\n"
        "    copia.type = 'button';\n"
        "    copia.addEventListener('click', () => {\n"
        "      const fatto = () => { copia.textContent = 'Copiato'; setTimeout(() => { copia.textContent = 'Copia il messaggio'; }, 1800); };\n"
        "      copiaTesto(messaggio).then(fatto, () => { copia.textContent = 'Copia non riuscita'; });\n"
        "    });\n"
        "    az.append(wa, copia);\n"
        "    li.append(az);\n"
        "    lista.append(li);\n"
        "  });\n"
        "}\n",
        "  const righe = $('#gNomi').value.split('\\n').map(riga).filter(Boolean);\n"
        "  if (!righe.length) {\n"
        "    lista.append(creaElemento('li', 'errore', 'Scrivete almeno un invitato.'));\n"
        "    return;\n"
        "  }\n"
        "  if (!conIndirizzo) {\n"
        "    lista.append(creaElemento('li', 'g-avviso', 'Manca l’indirizzo pubblico dell’invito: intanto potete vedere le anteprime. '\n"
        "      + 'Quando l’avete, scrivetelo sopra e premete di nuovo «Crea i link».'));\n"
        "  }\n"
        "  righe.forEach(r => {\n"
        "    const codice = codiceOspite(r.completo);\n"
        "    const li = creaElemento('li');\n"
        "    li.append(creaElemento('p', 'g-saluto', r.completo));\n"
        "    const az = creaElemento('div', 'g-azioni');\n"
        "    if (conIndirizzo) {\n"
        "      const link = base + '#' + codice;\n"
        "      const modello = r.singolare ? $('#gTestoS').value : $('#gTestoP').value;\n"
        "      const messaggio = modello.split('[SALUTO]').join(r.completo).split('[LINK]').join(link);\n"
        "      const pl = creaElemento('p', 'g-link');\n"
        "      const a = creaElemento('a', null, link);\n"
        "      a.href = link; a.target = '_blank'; a.rel = 'noopener';\n"
        "      pl.append(a);\n"
        "      li.append(pl);\n"
        "      const wa = creaElemento('a', 'btn primario', 'Invia su WhatsApp');\n"
        "      wa.href = 'https://wa.me/?text=' + encodeURIComponent(messaggio); wa.target = '_blank'; wa.rel = 'noopener';\n"
        "      const copia = creaElemento('button', 'btn', 'Copia il messaggio');\n"
        "      copia.type = 'button';\n"
        "      copia.addEventListener('click', () => {\n"
        "        const fatto = () => { copia.textContent = 'Copiato'; setTimeout(() => { copia.textContent = 'Copia il messaggio'; }, 1800); };\n"
        "        copiaTesto(messaggio).then(fatto, () => { copia.textContent = 'Copia non riuscita'; });\n"
        "      });\n"
        "      az.append(wa, copia);\n"
        "    }\n"
        "    const prova = creaElemento('button', 'btn g-prova', 'Anteprima');\n"
        "    prova.type = 'button';\n"
        "    prova.addEventListener('click', () => {\n"
        "      impostaOspite(leggiOspite('#' + codice));\n"
        "      aggiornaRisposta();\n"
        "      mostraBusta(true);\n"
        "    });\n"
        "    az.append(prova);\n"
        "    li.append(az);\n"
        "    lista.append(li);\n"
        "  });\n"
        "}\n",
        "lista con anteprima")

assert "@@APRI_GENERATORE@@" in t
scrivi(os.path.join(RADICE, "src", "invito_template_v10.html"), t)
print("scritto src/invito_template_v10.html")
