"""Template v10 -> v11: revisione completa di testi e logica dopo il controllo approfondito.

Testi
- Nuova frase d'apertura: il salice che, intrecciandosi, fa riparo, come le vostre vite diventate casa.
- «basta premere invia» -> «basta inviarla»; «Il sole di giugno» -> «Il sole d'estate» (niente «giugno» ripetuto).
- Apostrofi tipografici anche in etichette e descrizioni per i lettori di schermo.
- Messaggi WhatsApp: «l'invito completo, con le mappe, il calendario e la conferma della presenza», «entro lunedì 31 maggio».
  Se nel telefono e' rimasto salvato il testo vecchio non modificato, viene sostituito da quello nuovo.
Piano B
- «Sul prato. Il rito è all'aperto» e il consiglio sul sole si vedono solo con il rito al parco; al Comune c'e' la variante sui prati del Bardotto.
Conferma
- «Adulti in tutto» (chiaro che si conta anche chi risponde, senza problemi di maschile/femminile).
- Se gli adulti superano quelli nominati nell'invito compare «Nomi degli altri adulti» (facoltativo) e i nomi finiscono nel messaggio.
Generatore
- Il saluto arriva all'invitato esattamente come lo scrivete (maiuscole comprese, es. «De Santis»).
- Riconosce anche Carissimo/a/i/e, Gentile/i e Ciao; con «famiglia» il saluto diventa al femminile singolare (Cara, Carissima, Gentile).
- Avvisi: saluto al singolare con piu' nomi; nomi scritti con la minuscola.
Anteprima del link
- og:url con l'indirizzo del sito (riempito dalla build con --url).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v10.html"))

VECCHIO_P = ("const TESTO_P = '[SALUTO],\\ncon tanta gioia vi invitiamo al nostro matrimonio: sabato 26 giugno 2027 alle 11 al Parco Pandora "
             "di Segromigno in Monte, e a seguire pranzo e festa al Bardotto.\\n\\nQui trovate l’invito, con mappe, calendario e conferma:\\n[LINK]"
             "\\n\\nVi chiediamo una risposta entro il 31 maggio.\\nUn abbraccio,\\nIvan e Jessica';\n")
VECCHIO_S = ("const TESTO_S = '[SALUTO],\\ncon tanta gioia ti invitiamo al nostro matrimonio: sabato 26 giugno 2027 alle 11 al Parco Pandora "
             "di Segromigno in Monte, e a seguire pranzo e festa al Bardotto.\\n\\nQui trovi l’invito, con mappe, calendario e conferma:\\n[LINK]"
             "\\n\\nTi chiediamo una risposta entro il 31 maggio.\\nUn abbraccio,\\nIvan e Jessica';\n")
NUOVO_P = ("const TESTO_P = '[SALUTO],\\ncon tanta gioia vi invitiamo al nostro matrimonio: sabato 26 giugno 2027 alle 11 al Parco Pandora "
           "di Segromigno in Monte, e a seguire pranzo e festa al Bardotto.\\n\\nQui trovate l’invito completo, con le mappe, il calendario "
           "e la conferma della presenza:\\n[LINK]\\n\\nVi chiediamo una risposta entro lunedì 31 maggio.\\nUn abbraccio,\\nIvan e Jessica';\n")
NUOVO_S = ("const TESTO_S = '[SALUTO],\\ncon tanta gioia ti invitiamo al nostro matrimonio: sabato 26 giugno 2027 alle 11 al Parco Pandora "
           "di Segromigno in Monte, e a seguire pranzo e festa al Bardotto.\\n\\nQui trovi l’invito completo, con le mappe, il calendario "
           "e la conferma della presenza:\\n[LINK]\\n\\nTi chiediamo una risposta entro lunedì 31 maggio.\\nUn abbraccio,\\nIvan e Jessica';\n")

# ---------------------------------------------------------------- testa e accessibilita'
t = rep(t, '<meta property="og:image" content="@@OG_IMAGE@@">\n',
        '<meta property="og:image" content="@@OG_IMAGE@@">\n<meta property="og:url" content="@@OG_URL@@">\n', "og:url")
t = rep(t, 'aria-label="La busta dell\'invito di Ivan e Jessica"', 'aria-label="La busta dell’invito di Ivan e Jessica"', "apostrofo busta")
t = rep(t, 'aria-label="Apri l\'invito"', 'aria-label="Apri l’invito"', "apostrofo sigillo")

# ---------------------------------------------------------------- frase d'apertura
t = rep(t,
        '<p class="verso entra rit2">Come i rami di salice che, intrecciandosi, si fanno più forti, le nostre vite hanno scelto un’unica strada.</p>',
        '<p class="verso entra rit2">I rami del salice, intrecciandosi, si fanno riparo: così le nostre vite, unite, sono diventate casa.</p>',
        "frase d'apertura")

# ---------------------------------------------------------------- generatore: testi
t = rep(t, '<label for="gUrl">Indirizzo dell\'invito</label>', '<label for="gUrl">Indirizzo dell’invito</label>', "etichetta indirizzo")
t = rep(t,
        '<p class="aiuto" id="gUrlAiuto">Quello di GitHub Pages, oppure quello che vi dà Claude quando condividete l’invito. '
        'Senza indirizzo potete comunque vedere le anteprime.</p>',
        '<p class="aiuto" id="gUrlAiuto">L’indirizzo pubblico del vostro invito, quello di GitHub Pages. '
        'Senza indirizzo potete comunque vedere le anteprime.</p>',
        "aiuto indirizzo")
t = rep(t,
        '<p class="aiuto">Mettete il saluto davanti: Caro, Cara, Cari o Care. Se manca, uso «Cari» per più persone, '
        '«Cara famiglia» per una famiglia e solo il nome per una persona.</p>',
        '<p class="aiuto">Mettete il saluto davanti (Caro, Cara, Cari, Care, Carissimi, Gentile…): l’invitato lo vedrà esattamente '
        'come lo scrivete, maiuscole comprese. Se manca, uso «Cari» per più persone, «Cara famiglia» per una famiglia '
        'e solo il nome per una persona.</p>',
        "aiuto saluti")

# ---------------------------------------------------------------- conferma
t = rep(t,
        '<label class="etichetta" for="fAdulti">Adulti</label>',
        '<label class="etichetta" for="fAdulti">Adulti <span class="sotto">in tutto</span></label>',
        "adulti in tutto")
t = rep(t,
        '        </div>\n        <div class="campo">\n          <label for="fAllergie">Allergie o intolleranze</label>',
        '        </div>\n'
        '        <div class="campo" id="campoAltri" hidden>\n'
        '          <label for="fAltri">Nomi degli altri adulti <span class="facolt">(facoltativo)</span></label>\n'
        '          <input id="fAltri" type="text" autocomplete="off" autocapitalize="words" placeholder="Nome e cognome">\n'
        '        </div>\n'
        '        <div class="campo">\n          <label for="fAllergie">Allergie o intolleranze</label>',
        "campo altri adulti")
t = rep(t, '<p class="nota">Si apre WhatsApp con la risposta già scritta: basta premere invia.</p>',
        '<p class="nota">Si apre WhatsApp con la risposta già scritta: basta inviarla.</p>', "nota WhatsApp")
t = rep(t, ".contatore .etichetta{margin:0}",
        ".contatore .etichetta{margin:0}\n.etichetta .sotto{display:block;font:500 15px/1.2 var(--serif);color:var(--tenue);margin-top:2px}",
        "stile in tutto")

# ---------------------------------------------------------------- buono a sapersi, coerente con il piano B
t = rep(t,
        '      <li>@@FOGLIA@@<p><strong>Sul prato.</strong> Il rito è all’aperto: meglio scarpe comode o tacchi larghi.</p></li>\n'
        '      <li>@@FOGLIA@@<p><strong>Il sole di giugno.</strong> A fine giugno fa caldo: un cappello e un po’ d’acqua non guastano.</p></li>\n',
        '      <li>@@FOGLIA@@<p data-sede="parco"><strong>Sul prato.</strong> Il rito è all’aperto: meglio scarpe comode o tacchi larghi.</p>'
        '<p data-sede="comune" hidden><strong>Sui prati.</strong> Al Bardotto ci sono prati e animali: meglio scarpe comode o tacchi larghi.</p></li>\n'
        '      <li data-sede="parco">@@FOGLIA@@<p><strong>Il sole d’estate.</strong> A fine giugno fa caldo: un cappello e un po’ d’acqua non guastano.</p></li>\n',
        "consigli secondo la sede")

# ---------------------------------------------------------------- messaggi WhatsApp (+ sostituzione del testo vecchio salvato)
t = rep(t, VECCHIO_P, VECCHIO_P.replace("const TESTO_P", "const VECCHIO_P") + NUOVO_P, "messaggio plurale")
t = rep(t, VECCHIO_S, VECCHIO_S.replace("const TESTO_S", "const VECCHIO_S") + NUOVO_S, "messaggio singolare")
t = rep(t,
        "  $('#gTestoP').value = memoria.leggi('ij-gen-p') || TESTO_P;\n"
        "  $('#gTestoS').value = memoria.leggi('ij-gen-s') || TESTO_S;\n",
        "  const salvatoP = memoria.leggi('ij-gen-p');\n"
        "  const salvatoS = memoria.leggi('ij-gen-s');\n"
        "  $('#gTestoP').value = salvatoP && salvatoP !== VECCHIO_P ? salvatoP : TESTO_P;\n"
        "  $('#gTestoS').value = salvatoS && salvatoS !== VECCHIO_S ? salvatoS : TESTO_S;\n",
        "testi salvati")

# ---------------------------------------------------------------- saluti riconosciuti e numero
t = rep(t,
        "const SALUTI = ['caro', 'cara', 'cari', 'care'];\n",
        "const SALUTI = ['caro', 'cara', 'cari', 'care', 'carissimo', 'carissima', 'carissimi', 'carissime', 'gentile', 'gentili', 'ciao'];\n"
        "const SALUTI_SINGOLARI = ['caro', 'cara', 'carissimo', 'carissima', 'gentile'];\n"
        "const SALUTO_FAMIGLIA = { caro: 'Cara', cara: 'Cara', cari: 'Cara', care: 'Cara', carissimo: 'Carissima', carissima: 'Carissima',\n"
        "  carissimi: 'Carissima', carissime: 'Carissima', gentile: 'Gentile', gentili: 'Gentile', ciao: 'Ciao' };\n"
        "const PAROLE_MINUSCOLE = ['signor', 'signora', 'signore', 'signori', 'signorina', 'dottor', 'dottore', 'dottoressa', 'amico', 'amica',\n"
        "  'amici', 'amiche', 'ragazzi', 'ragazze', 'tutti', 'tutte', 'bambini', 'figli', 'cugine', 'sorella', 'fratello', 'cognato', 'cognata',\n"
        "  'suocero', 'suocera', 'compagno', 'compagna', 'marito', 'moglie', 'mamma', 'papà', 'nonne', 'i', 'gli', 'le', 'la', 'il'];\n",
        "elenco saluti")
t = rep(t,
        "  const singolare = !piuPersone && (!saluto || /^car[oa]$/i.test(saluto));\n",
        "  const singolare = !piuPersone && (!saluto || saluto.toLowerCase() === 'ciao' || SALUTI_SINGOLARI.includes(saluto.toLowerCase()));\n",
        "singolare con i nuovi saluti")

# ---------------------------------------------------------------- invitato: adulti di base per il campo «altri adulti»
t = rep(t,
        "function impostaOspite(o) {\n",
        "let baseAdulti = 1;\n"
        "function impostaOspite(o) {\n",
        "variabile adulti di base")
t = rep(t,
        "  $('#fAdulti').value = o && !o.singolare ? 2 : 1;\n}\n",
        "  baseAdulti = o && !o.singolare ? 2 : 1;\n"
        "  $('#fAdulti').value = baseAdulti;\n}\n",
        "adulti di base")
t = rep(t,
        "const campo = { nome: $('#fNome'), adulti: $('#fAdulti'), bambini: $('#fBambini'), allergie: $('#fAllergie'), msg: $('#fMsg') };\n",
        "const campo = { nome: $('#fNome'), adulti: $('#fAdulti'), bambini: $('#fBambini'), altri: $('#fAltri'), allergie: $('#fAllergie'), msg: $('#fMsg') };\n"
        "function altriAdulti() { return presenza() === 'si' && numero(campo.adulti) > baseAdulti; }\n",
        "campo altri nel modulo")
t = rep(t,
        "    righe.push('Bambini: ' + numero(campo.bambini));\n",
        "    if (altriAdulti() && campo.altri.value.trim()) righe.push('Altri adulti: ' + campo.altri.value.trim());\n"
        "    righe.push('Bambini: ' + numero(campo.bambini));\n",
        "altri adulti nel messaggio")
t = rep(t,
        "  $('#sePresente').hidden = presenza() !== 'si';\n}\n",
        "  $('#sePresente').hidden = presenza() !== 'si';\n"
        "  $('#campoAltri').hidden = !altriAdulti();\n}\n",
        "mostra il campo altri adulti")

# ---------------------------------------------------------------- generatore: saluto esatto, famiglia, avvisi
t = rep(t,
        "function codiceOspite(testo) {\n"
        "  const t = String(testo).replace(/\\s+/g, ' ').trim();\n"
        "  return /^[A-Za-z ]+$/.test(t) ? t.toLowerCase().replace(/ /g, '-') : 'x-' + inEsadecimale(t);\n"
        "}\n",
        "function codiceOspite(testo) {\n"
        "  const t = String(testo).replace(/\\s+/g, ' ').trim();\n"
        "  if (/^[A-Za-z ]+$/.test(t)) {\n"
        "    const breve = t.toLowerCase().replace(/ /g, '-');\n"
        "    const ritorno = leggiOspite('#' + breve);\n"
        "    if (ritorno && ritorno.completo === t) return breve;   // il link corto ridà esattamente lo stesso saluto\n"
        "  }\n"
        "  return 'x-' + inEsadecimale(t);                         // altrimenti si conserva tutto, lettera per lettera\n"
        "}\n",
        "codice esatto")
t = rep(t,
        "function riga(testo) {\n"
        "  const s = scomponi(testo);\n"
        "  if (!s) return null;\n"
        "  if (s.saluto) return { completo: s.completo, singolare: s.singolare };\n"
        "  if (s.famiglia) return { completo: 'Cara ' + s.nomi.charAt(0).toLowerCase() + s.nomi.slice(1), singolare: false };\n"
        "  return { completo: s.singolare ? s.nomi : 'Cari ' + s.nomi, singolare: s.singolare };\n"
        "}\n",
        "function riga(testo) {\n"
        "  const s = scomponi(testo);\n"
        "  if (!s) return null;\n"
        "  const avvisi = [];\n"
        "  let completo;\n"
        "  if (s.famiglia) {\n"
        "    const saluto = s.saluto ? SALUTO_FAMIGLIA[s.saluto.toLowerCase()] : 'Cara';\n"
        "    completo = saluto + ' ' + s.nomi.charAt(0).toLowerCase() + s.nomi.slice(1);\n"
        "  } else if (s.saluto) {\n"
        "    completo = s.completo;\n"
        "    if (!s.singolare && SALUTI_SINGOLARI.includes(s.saluto.toLowerCase())) {\n"
        "      avvisi.push('Il saluto «' + s.saluto + '» è al singolare, ma i nomi sono più di uno: forse «Cari» o «Care»?');\n"
        "    }\n"
        "  } else {\n"
        "    completo = s.singolare ? s.nomi : 'Cari ' + s.nomi;\n"
        "  }\n"
        "  const minuscole = s.nomi.split(' ').filter(w => /^[a-zà-öø-ÿ]/.test(w)\n"
        "    && !MINUSCOLE.includes(w.toLowerCase()) && !PAROLE_MINUSCOLE.includes(w.toLowerCase()));\n"
        "  if (minuscole.length) avvisi.push('Controllate le maiuscole: «' + minuscole.join(' ') + '».');\n"
        "  return { completo, singolare: s.singolare, avvisi };\n"
        "}\n",
        "riga con famiglia e avvisi")
t = rep(t,
        "    li.append(creaElemento('p', 'g-saluto', r.completo));\n",
        "    li.append(creaElemento('p', 'g-saluto', r.completo));\n"
        "    r.avvisi.forEach(a => li.append(creaElemento('p', 'g-nota', a)));\n",
        "avvisi nella lista")
t = rep(t, ".g-saluto{font-weight:600;color:var(--bordeaux);font-size:19px}",
        ".g-saluto{font-weight:600;color:var(--bordeaux);font-size:19px}\n"
        ".g-nota{font-size:15.5px;line-height:1.4;color:var(--bordeaux2);background:var(--rosa);border-radius:10px;padding:8px 10px;margin:6px 0 8px}",
        "stile avvisi")

assert "basta premere invia" not in t and "Il sole di giugno" not in t
scrivi(os.path.join(RADICE, "src", "invito_template_v11.html"), t)
print("scritto src/invito_template_v11.html")
