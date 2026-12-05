"""Template v3 -> v4: saluti piu' intelligenti (famiglie, singolare senza saluto), copia con ripiego, niente attributi style."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v3.html"))

# 1. Singolare/plurale: "famiglia" e piu' nomi sono sempre plurale; un nome da solo senza saluto e' singolare
t = rep(t,
        "  return { saluto, nomi, singolare: /^car[oa]$/i.test(saluto), completo: (saluto ? saluto + ' ' : '') + nomi };\n",
        "  const famiglia = /^famiglia(\\s|$)/i.test(nomi);\n"
        "  const piuPersone = famiglia || /\\s(e|ed)\\s|,|&/.test(' ' + nomi + ' ');\n"
        "  const singolare = !piuPersone && (!saluto || /^car[oa]$/i.test(saluto));\n"
        "  return { saluto, nomi, famiglia, singolare, completo: (saluto ? saluto + ' ' : '') + nomi };\n",
        "regola singolare/plurale")
t = rep(t, "  per.textContent = 'per ' + ospite.nomi;\n",
        "  per.textContent = 'per ' + (ospite.famiglia ? 'la ' : '') + ospite.nomi;\n", "per la famiglia")
t = rep(t, "  $('#fNome').value = ospite.nomi;\n",
        "  $('#fNome').value = ospite.nomi.charAt(0).toUpperCase() + ospite.nomi.slice(1);\n", "nome nel modulo")

# 2. Generatore: saluto mancante -> "Cara" per una famiglia, "Cari" per piu' persone, solo il nome per una persona
t = rep(t,
        "  const completo = s.saluto ? s.completo : 'Cari ' + s.nomi;\n  return { completo, singolare: s.singolare };\n",
        "  if (s.saluto) return { completo: s.completo, singolare: s.singolare };\n"
        "  if (s.famiglia) return { completo: 'Cara ' + s.nomi.charAt(0).toLowerCase() + s.nomi.slice(1), singolare: false };\n"
        "  return { completo: s.singolare ? s.nomi : 'Cari ' + s.nomi, singolare: s.singolare };\n",
        "saluto predefinito del generatore")
t = rep(t,
        '<p class="aiuto">Iniziate con Caro, Cara, Cari o Care. Se manca, metto «Cari».</p>',
        '<p class="aiuto">Mettete il saluto davanti: Caro, Cara, Cari o Care. Se manca, uso «Cari» per più persone, '
        '«Cara famiglia» per una famiglia e solo il nome per una persona.</p>',
        "aiuto generatore")

# 3. Copia del messaggio: se gli appunti non sono permessi (es. dentro una cornice) uso il metodo classico
t = rep(t,
        "      try {\n"
        "        navigator.clipboard.writeText(messaggio).then(fatto, () => { copia.textContent = 'Copia non riuscita'; });\n"
        "      } catch (e) { copia.textContent = 'Copia non riuscita'; }\n",
        "      copiaTesto(messaggio).then(fatto, () => { copia.textContent = 'Copia non riuscita'; });\n",
        "copia con ripiego")
t = rep(t,
        "function creaElemento(tag, classe, testo) {\n",
        "function copiaVecchioStile(testo) {\n"
        "  const area = document.createElement('textarea');\n"
        "  area.value = testo;\n"
        "  area.setAttribute('readonly', '');\n"
        "  area.className = 'fuori-vista';\n"
        "  document.body.append(area);\n"
        "  area.select();\n"
        "  let riuscita = false;\n"
        "  try { riuscita = document.execCommand('copy'); } catch (e) { riuscita = false; }\n"
        "  area.remove();\n"
        "  return riuscita;\n"
        "}\n"
        "function copiaTesto(testo) {\n"
        "  return new Promise((risolvi, rifiuta) => {\n"
        "    const ripiego = () => (copiaVecchioStile(testo) ? risolvi() : rifiuta());\n"
        "    try {\n"
        "      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(testo).then(risolvi, ripiego);\n"
        "      else ripiego();\n"
        "    } catch (e) { ripiego(); }\n"
        "  });\n"
        "}\n"
        "function creaElemento(tag, classe, testo) {\n",
        "funzioni di copia")
t = rep(t, ".aiuto{font-size:15.5px;color:var(--tenue);margin-top:6px}",
        ".aiuto{font-size:15.5px;color:var(--tenue);margin-top:6px}\n"
        ".fuori-vista{position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;pointer-events:none}",
        "classe fuori vista")

# 4. Ritardi dell'apparizione con classi invece di attributi style
t = rep(t, ".amp{font-family:var(--serif);font-style:italic;font-weight:400;font-size:.8em;padding:0 .04em}",
        ".amp{font-family:var(--serif);font-style:italic;font-weight:400;font-size:.8em;padding:0 .04em}\n"
        ".rit1{--rit:.35s}.rit2{--rit:.6s}.rit3{--rit:.9s}.rit4{--rit:1.2s}.rit5{--rit:1.3s}.rit6{--rit:1.5s}",
        "classi ritardo")
t = rep(t, '<p class="saluto entra" id="saluto" style="--rit:.35s" hidden></p>', '<p class="saluto entra rit1" id="saluto" hidden></p>', "rit saluto")
t = rep(t, '<p class="verso entra" style="--rit:.6s">', '<p class="verso entra rit2">', "rit verso")
t = rep(t, '<h1 class="nomi entra" id="titoloInvito" tabindex="-1" style="--rit:.9s">', '<h1 class="nomi entra rit3" id="titoloInvito" tabindex="-1">', "rit nomi")
t = rep(t, '<p class="annuncio entra" style="--rit:1.2s">', '<p class="annuncio entra rit4">', "rit annuncio")
t = rep(t, '<p class="felici entra" style="--rit:1.3s">', '<p class="felici entra rit5">', "rit felici")
t = rep(t, '<div class="entra" style="--rit:1.5s">', '<div class="entra rit6">', "rit gruppo")

assert ' style="' not in t, "attributi style rimasti"
scrivi(os.path.join(RADICE, "src", "invito_template_v4.html"), t)
print("scritto src/invito_template_v4.html")
