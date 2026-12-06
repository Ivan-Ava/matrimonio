"""Aggiorna test_invito.py per la v16: prove dei segni «Mandato» e dell'elenco per Ivan in «Crea i link».

Aggiunge la prova prova_mandati (sul sito con #crea e sulla pagina «Crea i link personali») e la registra in main().
Le prove esistenti non cambiano.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import rep  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_invito.py")
t = open(P, encoding="utf-8").read()

NUOVA = r'''MESI_IT = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
CATTURA_LINK = ("window.__aperti = []; document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[target=_blank]');"
                " if (a) { window.__aperti.push(a.href); e.preventDefault(); } }, true);")


def con_il(d, oggi):
    resto = MESI_IT[d.month - 1] + ("" if d.year == oggi.year else f" {d.year}")
    if d.day == 1:
        return "il 1° " + resto
    if d.day in (8, 11):
        return f"l’{d.day} " + resto
    return f"il {d.day} " + resto


def elenco_atteso(chi, voci):
    return (f"Inviti mandati da {chi} ({len(voci)})\n" + "\n".join(f"• {s} · {d.day}/{d.month}/{d.year}" for s, d in voci)
            + "\nDa incollare nella Lista degli invitati")


def prova_mandati(browser, url, nome, ufficiale, pagina):
    """Segni «Mandato» sotto gli invitati e riquadro «Inviti mandati» (dalla v16)."""
    oggi = dt.datetime.now(ZoneInfo("Europe/Rome")).date()
    chi = "Ivan" if pagina else "Jessica"
    s = Sessione(browser, viewport={"width": 390, "height": 844}, permissions=["clipboard-read", "clipboard-write"])
    s.ctx.add_init_script(script=CATTURA_LINK)
    pg = s.pagina(url)
    prova(pg.is_hidden("#gRiferisci"), f"{nome}: senza inviti mandati il riquadro non c'è")
    pg.fill("#gNomi", "Cari Mario e Lucia\nCara zia Anna\nCari famiglia Rossi")
    pg.click("#gCrea")
    vuoti = pg.eval_on_selector_all("#gLista .g-stato", "els => els.map(e => e.textContent)")
    prova(vuoti == ["", "", ""] and pg.is_hidden("#gRiferisci"), f"{nome}: appena creati i link, nessun segno", vuoti)
    pg.click("#gLista li:nth-child(1) .g-azioni a")
    pg.wait_for_timeout(100)
    segno = pg.inner_text("#gLista li:nth-child(1) .g-stato")
    prova(segno.replace("\n", " ") == "Mandato " + con_il(oggi, oggi) + " Annulla", f"{nome}: «Invia su WhatsApp» lascia il segno «Mandato …» con «Annulla»", segno)
    aperti = pg.evaluate("window.__aperti")
    prova(len(aperti) == 1 and aperti[0].startswith("https://wa.me/?text="), f"{nome}: il tasto apre comunque WhatsApp con il messaggio", aperti)
    dove = "riferire a Ivan" if not pagina else "copiare nella lista"
    prova(pg.is_visible("#gRiferisci") and pg.inner_text("#gConto") == f"1 invito mandato da qui, ancora da {dove}.",
          f"{nome}: compare il riquadro con il conto", pg.inner_text("#gConto"))
    pg.click("#gLista li:nth-child(1) .g-stato button")
    pg.wait_for_timeout(100)
    memoria = pg.evaluate("localStorage.getItem('ij-gen-mandati')")
    prova(pg.inner_text("#gLista li:nth-child(1) .g-stato") == "" and pg.is_hidden("#gRiferisci") and memoria == "{}",
          f"{nome}: «Annulla» toglie il segno", memoria)
    pg.click("#gLista li:nth-child(1) .g-azioni a")
    pg.click("#gLista li:nth-child(2) .g-azioni a")
    pg.click("#gLista li:nth-child(3) .g-azioni button")
    pg.wait_for_timeout(200)
    prova(pg.inner_text("#gLista li:nth-child(3) .g-stato") == "Segna come mandato", f"{nome}: dopo «Copia il messaggio» si può segnare a mano",
          pg.inner_text("#gLista li:nth-child(3) .g-stato"))
    pg.click("#gLista li:nth-child(3) .g-stato button")
    pg.wait_for_timeout(100)
    tre = [("Cari Mario e Lucia", oggi), ("Cara zia Anna", oggi), ("Cara famiglia Rossi", oggi)]
    prova(pg.inner_text("#gConto") == f"3 inviti mandati da qui, tutti ancora da {dove}.", f"{nome}: conto con tre inviti", pg.inner_text("#gConto"))
    radio = pg.eval_on_selector_all("input[name=gChi]", "els => els.filter(e => e.checked).map(e => e.value)")
    prova(radio == [chi], f"{nome}: chi manda, all'inizio: {chi}", radio)
    if not pagina:
        href = pg.get_attribute("#gManda", "href")
        dest, testo = href.split("?text=")[0], urllib.parse.unquote(href.split("?text=")[1])
        prova(pg.is_visible("#gManda") and dest == "https://wa.me/" + C.TEL_IVAN and testo == elenco_atteso("Jessica", tre),
              f"{nome}: «Manda l’elenco a Ivan» apre la chat con Ivan con l'elenco esatto", (dest, testo))
        prova(pg.inner_text("#gCopiaElenco") == "Copia l’elenco", f"{nome}: c'è anche «Copia l’elenco»")
        pg.click("#gManda")
        pg.wait_for_timeout(150)
        prova(pg.inner_text("#gConto") == "3 inviti mandati da qui, tutti già riferiti a Ivan." and pg.is_hidden("#gManda") and pg.is_hidden("#gCopiaElenco"),
              f"{nome}: dopo l'invio il conto lo dice e i tasti spariscono", pg.inner_text("#gConto"))
        prova(pg.inner_text("#gEsito").replace("\n", " ") == "Ho aperto WhatsApp con l’elenco di 3 inviti per Ivan. Se non l’hai mandato: Annulla",
              f"{nome}: messaggio dopo l'invio, con «Annulla»", pg.inner_text("#gEsito"))
        prova(pg.inner_text("#gLista li:nth-child(1) .g-stato") == "Mandato " + con_il(oggi, oggi) + ", già riferito a Ivan",
              f"{nome}: il segno dice che è già riferito", pg.inner_text("#gLista li:nth-child(1) .g-stato"))
        tutto = urllib.parse.unquote(pg.get_attribute("#gTutto", "href").split("?text=")[1])
        prova(pg.is_visible("#gTutto") and tutto == elenco_atteso("Jessica", tre), f"{nome}: «Rimanda a Ivan l’elenco completo»", tutto)
        pg.click("#gEsito button")
        pg.wait_for_timeout(100)
        prova(pg.inner_text("#gConto") == "3 inviti mandati da qui, tutti ancora da riferire a Ivan." and pg.is_visible("#gManda"),
              f"{nome}: «Annulla» rimette l'elenco da riferire", pg.inner_text("#gConto"))
        pg.click("#gCopiaElenco")
        pg.wait_for_timeout(200)
        prova(pg.evaluate("navigator.clipboard.readText()") == elenco_atteso("Jessica", tre)
              and pg.inner_text("#gEsito").startswith("Elenco di 3 inviti copiato: incollalo nella chat con Ivan."),
              f"{nome}: «Copia l’elenco» copia lo stesso testo e lo dice", pg.inner_text("#gEsito"))
        pg.fill("#gNomi", "Cari Mario e Lucia\nCara zia Anna\nCari famiglia Rossi\nCaro Marco")
        pg.click("#gCrea")
        pg.click("#gLista li:nth-child(4) .g-azioni a")
        pg.wait_for_timeout(100)
        testo = urllib.parse.unquote(pg.get_attribute("#gManda", "href").split("?text=")[1])
        prova(pg.inner_text("#gConto") == "4 inviti mandati da qui, 1 ancora da riferire a Ivan." and testo == elenco_atteso("Jessica", [("Caro Marco", oggi)]),
              f"{nome}: la volta dopo nell'elenco c'è solo l'invito nuovo", (pg.inner_text("#gConto"), testo))
        pg.check("input[name=gChi][value=Ivan]", force=True)
        pg.wait_for_timeout(100)
        prova(pg.inner_text("#gConto") == "4 inviti mandati da qui, 1 ancora da copiare nella lista." and pg.is_hidden("#gManda")
              and pg.inner_text("#gCopiaElenco") == "Copia l’elenco per la lista" and pg.is_visible("#gTuttoCopia") and pg.is_hidden("#gTutto"),
              f"{nome}: scegliendo Ivan si copia l'elenco per la lista", pg.inner_text("#gConto"))
        pg.reload()
        pg.wait_for_timeout(300)
        prova(pg.locator("#gLista li").count() == 4 and pg.inner_text("#gConto") == "4 inviti mandati da qui, 1 ancora da copiare nella lista."
              and pg.eval_on_selector_all("input[name=gChi]", "els => els.filter(e => e.checked).map(e => e.value)") == ["Ivan"],
              f"{nome}: riaprendo, link, segni e scelta ci sono ancora", pg.inner_text("#gConto"))
        pg.check("input[name=gChi][value=Jessica]", force=True)
        pg.wait_for_timeout(100)
        prova(pg.is_visible("#gManda") and pg.inner_text("#gConto").endswith("1 ancora da riferire a Ivan."), f"{nome}: si torna a Jessica")
    else:
        prova(pg.is_hidden("#gManda") and pg.inner_text("#gCopiaElenco") == "Copia l’elenco per la lista"
              and "primario" in pg.get_attribute("#gCopiaElenco", "class") and pg.is_visible("#gTuttoCopia") and pg.is_hidden("#gTutto"),
              f"{nome}: per Ivan l'elenco si copia per la lista", pg.inner_text("#gCopiaElenco"))
        pg.click("#gCopiaElenco")
        pg.wait_for_timeout(200)
        prova(pg.evaluate("navigator.clipboard.readText()") == elenco_atteso("Ivan", tre)
              and pg.inner_text("#gEsito").startswith("Elenco di 3 inviti copiato: incollalo nella Lista degli invitati, con «Incolla un messaggio»."),
              f"{nome}: «Copia l’elenco per la lista» copia l'elenco di Ivan", pg.inner_text("#gEsito"))
        prova(pg.inner_text("#gConto") == "3 inviti mandati da qui, tutti già copiati nella lista." and pg.is_hidden("#gCopiaElenco"),
              f"{nome}: dopo la copia il conto lo dice", pg.inner_text("#gConto"))
        pg.click("#gTuttoCopia")
        pg.wait_for_timeout(200)
        prova(pg.evaluate("navigator.clipboard.readText()") == elenco_atteso("Ivan", tre) and pg.inner_text("#gEsito") == "Elenco completo copiato: 3 inviti.",
              f"{nome}: «Copia l’elenco completo»", pg.inner_text("#gEsito"))
    testi = pg.evaluate("document.getElementById('crea').innerText")
    prova("'" not in testi, f"{nome}: nel riquadro e nei segni solo apostrofi tipografici", [r for r in testi.split("\n") if "'" in r][:3])
    for w in (320, 1366):
        pg.set_viewport_size({"width": w, "height": 844})
        pg.wait_for_timeout(100)
        trab = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        prova(trab <= 0, f"{nome}: con il riquadro a {w}px niente scorrimento orizzontale", trab)
    pg.close()
    if not pagina:
        for h in ("", "#cari-mario-e-lucia"):   # gli invitati non vedono niente di tutto questo
            q = s.pagina(url.split("#")[0] + h, attendi_font=False)
            q.wait_for_timeout(150)
            prova(q.is_hidden("#crea") and q.is_hidden("#gRiferisci") and q.is_visible("#busta"),
                  f"{nome}: l'invito {h or '(senza nome)'} non mostra segni né riquadro, anche sullo stesso telefono")
            q.close()
    prova(not s.errori and not s.esterni, f"{nome}: console pulita e nessuna richiesta esterna", (s.errori[:3], s.esterni[:3]))
    s.chiudi()
    # date in italiano e memoria rovinata
    casi = [(dt.datetime(2026, 12, 8, 10, 0), {}, "Mandato l’8 dicembre"),
            (dt.datetime(2027, 1, 1, 10, 0), {}, "Mandato il 1° gennaio"),
            (dt.datetime(2027, 1, 5, 10, 0), {"cari-mario-e-lucia": {"t": "Cari Mario e Lucia", "d": "2026-12-11", "r": "", "n": 1}}, "Mandato l’11 dicembre 2026")]
    for ora, memoria, atteso in casi:
        s = Sessione(browser, viewport={"width": 390, "height": 844})
        s.ctx.add_init_script(script=CATTURA_LINK + ("localStorage.setItem('ij-gen-mandati', " + repr(__import__("json").dumps(memoria)) + ");" if memoria else ""))
        pg = s.ctx.new_page()
        pg.clock.set_fixed_time(ora.replace(tzinfo=ZoneInfo("Europe/Rome")))
        pg.goto(url)
        pg.fill("#gNomi", "Cari Mario e Lucia")
        pg.click("#gCrea")
        if not memoria:
            pg.click("#gLista li:nth-child(1) .g-azioni a")
            pg.wait_for_timeout(100)
        st = pg.inner_text("#gLista li:nth-child(1) .g-stato").split("\n")[0]
        prova(st == atteso, f"{nome}: data in italiano «{atteso}»", st)
        if not memoria and not pagina:
            d = ora.date()
            testo = urllib.parse.unquote(pg.get_attribute("#gManda", "href").split("?text=")[1])
            prova(f"• Cari Mario e Lucia · {d.day}/{d.month}/{d.year}" in testo, f"{nome}: nell'elenco la data {d.day}/{d.month}/{d.year}", testo)
        s.chiudi()
    for guasto in ("non è JSON", "[1,2,3]", '{"x": 5, "cari-mario-e-lucia": {"t": "Cari Mario e Lucia", "d": "2026-02-31"}, "a b": {"t": "X", "d": "2026-12-01"}}'):
        s = Sessione(browser, viewport={"width": 390, "height": 844})
        s.ctx.add_init_script(script="localStorage.setItem('ij-gen-mandati', " + repr(guasto) + ");")
        pg = s.pagina(url)
        pg.fill("#gNomi", "Cari Mario e Lucia")
        pg.click("#gCrea")
        prova(pg.is_hidden("#gRiferisci") and pg.inner_text("#gLista .g-stato") == "" and not s.errori,
              f"{nome}: memoria rovinata ({guasto[:12]}…) ignorata senza errori", s.errori[:2])
        s.chiudi()


def prova_busta_per_nome(browser, url):'''

t = rep(t, "def prova_busta_per_nome(browser, url):", NUOVA, "prova degli inviti mandati")
t = rep(t,
        '        esegui("generatore", prova_generatore, browser, url, "generatore", True, True, ufficiale)\n',
        '        esegui("generatore", prova_generatore, browser, url, "generatore", True, True, ufficiale)\n'
        '        if "gRiferisci" in open(percorso, encoding="utf-8").read():   # dalla v16\n'
        '            esegui("inviti mandati", prova_mandati, browser, url + "#crea", "inviti mandati (sito)", ufficiale, False)\n',
        "registrazione sul sito")
t = rep(t,
        '            esegui("pagina del generatore", prova_pagina_generatore, browser, os.path.realpath(a.generatore))\n',
        '            esegui("pagina del generatore", prova_pagina_generatore, browser, os.path.realpath(a.generatore))\n'
        '            if "gRiferisci" in open(a.generatore, encoding="utf-8").read():\n'
        '                esegui("inviti mandati (pagina)", prova_mandati, browser, pathlib.Path(os.path.realpath(a.generatore)).as_uri(),\n'
        '                       "inviti mandati (pagina «Crea i link»)", ufficiale, True)\n',
        "registrazione sulla pagina «Crea i link»")
open(P, "w", encoding="utf-8").write(t)
print("aggiornato test_invito.py")
