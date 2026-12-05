"""Template v4 -> v5: piano B completo con una riga (anche calendario e tragitto), anteprima neutra, ritocchi a 320 px."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v4.html"))

# 1. Calendario: ogni tasto conosce anche la versione "Palazzo comunale"; lo script la usa se sedeRito = 'comune'
t = rep(t,
        '      <a class="btn" id="calApple" href="@@ICS_NOME@@" type="text/calendar">@@ICONA_CAL@@iPhone e Apple</a>\n'
        '      <a class="btn" href="@@GCAL@@" target="_blank" rel="noopener">@@ICONA_CAL@@Google Calendar</a>\n'
        '      <a class="btn" href="@@OUTLOOK@@" target="_blank" rel="noopener">@@ICONA_CAL@@Outlook</a>\n',
        '      <a class="btn" id="calApple" href="@@ICS_NOME@@" data-comune="@@ICS_NOME_COMUNE@@" type="text/calendar">@@ICONA_CAL@@iPhone e Apple</a>\n'
        '      <a class="btn" id="calGoogle" href="@@GCAL@@" data-comune="@@GCAL_COMUNE@@" target="_blank" rel="noopener">@@ICONA_CAL@@Google Calendar</a>\n'
        '      <a class="btn" id="calOutlook" href="@@OUTLOOK@@" data-comune="@@OUTLOOK_COMUNE@@" target="_blank" rel="noopener">@@ICONA_CAL@@Outlook</a>\n',
        "tasti calendario")
t = rep(t,
        "  $$('[data-sede]').forEach(el => { el.hidden = el.dataset.sede !== sede; });\n}",
        "  $$('[data-sede]').forEach(el => { el.hidden = el.dataset.sede !== sede; });\n"
        "  if (sede === 'comune') $$('a[data-comune]').forEach(a => { a.href = a.getAttribute('data-comune'); });\n}",
        "calendario piano B")

# 2. Tragitto: dal parco circa 20 km (40 minuti), dal Comune circa 18 km (poco piu' di mezz'ora)
t = rep(t,
        "<li class=\"tragitto\"><span></span><span>Circa 20 km, una quarantina di minuti in auto</span></li>",
        "<li class=\"tragitto\"><span></span><span data-sede=\"parco\">Circa 20 km, una quarantina di minuti in auto</span>"
        "<span data-sede=\"comune\" hidden>Circa 18 km, poco più di mezz’ora in auto</span></li>",
        "tragitto per sede")
t = rep(t, ".tragitto span:last-child{border-left:1px dashed var(--oro2);padding:14px 0 14px 18px}",
        ".tragitto span+span{border-left:1px dashed var(--oro2);padding:14px 0 14px 18px}", "stile tragitto")
t = rep(t, "  .tragitto span:last-child{border-left:0;", "  .tragitto span+span{border-left:0;", "stile tragitto telefono")

# 3. Anteprima del link valida sia per il parco sia per il Comune
t = rep(t,
        '<meta name="description" content="Ivan e Jessica si sposano sabato 26 giugno 2027 alle 11 al Parco Pandora di Segromigno in Monte. '
        'Programma, mappe, calendario e conferma.">',
        '<meta name="description" content="Ivan e Jessica si sposano sabato 26 giugno 2027 alle 11 a Capannori. '
        'Programma, mappe, calendario e conferma della presenza.">',
        "descrizione")
t = rep(t,
        '<meta property="og:description" content="Sabato 26 giugno 2027, ore 11 · Parco Pandora, Segromigno in Monte">',
        '<meta property="og:description" content="Sabato 26 giugno 2027, ore 11 · Capannori (Lucca)">',
        "descrizione anteprima")

# 4. Schermi strettissimi: i tre tasti dell'invito uno sotto l'altro; link delle mappe a capo bilanciato
t = rep(t, ".azioni .primario{grid-column:1/-1}",
        ".azioni .primario{grid-column:1/-1}\n@media (max-width:359px){.azioni{grid-template-columns:minmax(0,1fr)}}",
        "tasti a 320 px")
t = rep(t, ".altre-mappe{font-size:16px;color:var(--tenue);margin-top:10px}",
        ".altre-mappe{font-size:16px;color:var(--tenue);margin-top:10px;text-wrap:balance}", "mappe a capo")

scrivi(os.path.join(RADICE, "src", "invito_template_v5.html"), t)
print("scritto src/invito_template_v5.html")
