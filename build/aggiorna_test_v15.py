"""Aggiorna test_invito.py per la v15: indirizzo fisso nel generatore, tasto «Guarda l'invito», pagina di rimando."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import rep  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_invito.py")
t = open(P, encoding="utf-8").read()

inizio = t.index('def prova_generatore(browser, url, nome="generatore", con_hash=True, andata_ritorno=True):')
fine = t.index("def prova_busta_per_nome(browser, url):")
NUOVO_GENERATORE = r'''def prova_generatore(browser, url, nome="generatore", con_hash=True, andata_ritorno=True, ufficiale=""):
    s = Sessione(browser, viewport={"width": 390, "height": 844}, permissions=["clipboard-read", "clipboard-write"])
    pg = s.pagina(url + ("#crea" if con_hash else ""))
    prova(pg.is_visible("#crea") and pg.is_hidden("#busta"), f"{nome}: compare la sezione, senza busta")
    testo = pg.text_content("#crea")
    prova("Come funziona" in testo and "#cari-mario-e-lucia" in testo and "Guarda l’invito" in testo,
          f"{nome}: spiegazione con l'esempio del link e il tasto «Guarda l’invito»")
    fisso = pg.evaluate("document.getElementById('gUrl').readOnly")
    if ufficiale:
        prova(fisso and pg.input_value("#gUrl") == ufficiale and "GitHub" in pg.text_content("#gUrlAiuto"),
              f"{nome}: indirizzo fisso sul sito ufficiale", (fisso, pg.input_value("#gUrl")))
    pg.click("#gCrea")
    prova("almeno un invitato" in pg.text_content("#gLista"), f"{nome}: senza nomi chiede almeno un invitato")
    pg.fill("#gNomi", ELENCO)
    if not fisso:
        pg.fill("#gUrl", "")
        pg.click("#gCrea")
        st = pg.evaluate("""() => ({avviso: (document.querySelector('#gLista li.g-avviso') || {}).textContent || '',
            voci: document.querySelectorAll('#gLista li:not(.g-avviso)').length, link: document.querySelectorAll('#gLista .g-link').length,
            wa: document.querySelectorAll('#gLista a.btn').length, prove: document.querySelectorAll('#gLista .g-prova').length})""")
        prova("indirizzo" in st["avviso"] and st["voci"] == len(ATTESI) and st["link"] == 0 and st["wa"] == 0 and st["prove"] == len(ATTESI),
              f"{nome}: senza indirizzo crea la lista lo stesso, solo con «Guarda l’invito»", st)
        primo = 2
    else:
        pg.click("#gCrea")
        primo = 1
    prova(pg.text_content(f"#gLista li:nth-child({primo}) .g-prova") == "Guarda l’invito", f"{nome}: il tasto si chiama «Guarda l’invito»")
    pg.click(f"#gLista li:nth-child({primo + 1}) .g-prova")
    pg.wait_for_timeout(150)
    r = pg.evaluate("""() => ({busta: !document.getElementById('busta').hidden, per: document.getElementById('bustaPer').textContent,
        saluto: document.getElementById('saluto').textContent, nome: document.getElementById('fNome').value,
        num: Array.from(document.querySelectorAll('[data-num]')).filter(e => !e.hidden).map(e => e.dataset.num)[0]})""")
    prova(r == {"busta": True, "per": "per zia Anna", "saluto": "Cara zia Anna,", "nome": "Zia Anna", "num": "s"},
          f"{nome}: «Guarda l’invito» mostra busta e invito come li vedra' la zia Anna", r)
    pg.click("#sigillo")
    pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    pg.wait_for_timeout(400)
    pos = pg.evaluate("[Math.round(document.querySelector('.invito').getBoundingClientRect().top), document.activeElement.id]")
    prova(abs(pos[0]) <= 40 and pos[1] == "titoloInvito", f"{nome}: dopo «Guarda l’invito» la pagina e' sull'invito", pos)
    pg.click(f"#gLista li:nth-child({primo + 3}) .g-prova")
    pg.wait_for_timeout(150)
    r = pg.evaluate("[document.getElementById('bustaPer').textContent, Array.from(document.querySelectorAll('[data-num]')).filter(e => !e.hidden).map(e => e.dataset.num)[0], document.getElementById('fAdulti').value]")
    prova(r == ["per la famiglia Rossi", "p", "2"], f"{nome}: l'invito guardato dopo torna al plurale", r)
    pg.keyboard.press("Escape")
    pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    base = ufficiale or "https://esempio.github.io/matrimonio/"
    if not fisso:
        pg.fill("#gUrl", base + "#vecchio")
        pg.click("#gCrea")
    voci = pg.eval_on_selector_all("#gLista li", """els => els.map(li => ({saluto: li.querySelector('.g-saluto').textContent,
        link: li.querySelector('.g-link a').href, wa: li.querySelector('.g-azioni a').href, anteprima: !!li.querySelector('.g-prova'),
        avvisi: Array.from(li.querySelectorAll('.g-nota')).map(n => n.textContent)}))""")
    for v in voci:
        atteso = CON_AVVISO.get(v["saluto"])
        bene = (len(v["avvisi"]) == 1 and atteso in v["avvisi"][0]) if atteso else not v["avvisi"]
        prova(bene, f"{nome}: avvisi giusti per «{v['saluto']}»", v["avvisi"])
    prova(len(voci) == len(ATTESI), f"{nome}: con l'indirizzo una voce per ogni riga piena, senza avviso", len(voci))
    for v, (codice, saluto, sing) in zip(voci, ATTESI):
        _, msg = testo_wa(v["wa"])
        bene = (v["saluto"] == saluto and v["link"] == base + "#" + codice and msg.startswith(saluto + ",\n") and v["anteprima"]
                and (base + "#" + codice) in msg and (("ti invitiamo" in msg) if sing else ("vi invitiamo" in msg)))
        prova(bene, f"{nome}: «{saluto}» → #{codice[:22]} ({'singolare' if sing else 'plurale'})", (v, msg[:80]))
    pg.click("#gLista li:first-child .g-azioni button")
    pg.wait_for_timeout(300)
    copiato = pg.evaluate("navigator.clipboard.readText()")
    prova(pg.text_content("#gLista li:first-child .g-azioni button") == "Copiato" and copiato.startswith("Cari Mario e Lucia,\n"),
          f"{nome}: «Copia il messaggio» copia il testo giusto", copiato[:60])
    pg.reload()
    atteso_url = ufficiale if fisso else base + "#vecchio"
    prova(pg.input_value("#gNomi") == ELENCO and pg.input_value("#gUrl") == atteso_url,
          f"{nome}: ricorda l'elenco; indirizzo giusto dopo la riapertura", pg.input_value("#gUrl"))
    if fisso:
        pg.evaluate("localStorage.setItem('ij-gen-url', 'https://claude.ai/artifact/QwviYXKseP6yj8HsxkrZH9')")
        pg.reload()
        pg.click("#gCrea")
        link = pg.get_attribute("#gLista li:first-child .g-link a", "href")
        prova(pg.input_value("#gUrl") == ufficiale and link == ufficiale + "#cari-mario-e-lucia",
              f"{nome}: un vecchio indirizzo di Claude salvato nel telefono viene ignorato", (pg.input_value("#gUrl"), link))
    if andata_ritorno:
        for codice, saluto, sing in ATTESI:
            q = s.pagina(url + "#" + codice, attendi_font=False)
            r = q.evaluate("[document.getElementById('saluto').textContent, Array.from(document.querySelectorAll('[data-num]')).filter(e => !e.hidden).map(e => e.dataset.num)[0]]")
            prova(r == [saluto + ",", "s" if sing else "p"], f"{nome}: il link #{codice[:22]} riapre «{saluto},»", r)
            q.close()
    prova(not s.errori and not s.esterni, f"{nome}: console pulita e nessuna richiesta esterna", (s.errori[:2], s.esterni[:2]))
    s.chiudi()


'''
t = t[:inizio] + NUOVO_GENERATORE + t[fine:]

PROVA_RIMANDO = r'''

def prova_rimando(browser, percorso, ufficiale):
    url = pathlib.Path(percorso).as_uri()
    for w in (320, 390, 1366):
        mobile = w < 768
        s = Sessione(browser, viewport={"width": w, "height": 700 if mobile else 900}, is_mobile=mobile, has_touch=mobile)
        pg = s.pagina(url)
        st = pg.evaluate("""() => ({href: document.getElementById('apri').href, testo: document.body.innerText,
            trab: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            font: Array.from(document.fonts).filter(f => f.status === 'loaded').length})""")
        prova(st["href"] == ufficiale and st["trab"] <= 0 and st["font"] >= 2 and "Apri l’invito" in st["testo"],
              f"rimando a {w}px: tasto verso il sito ufficiale, niente scorrimento, caratteri caricati", st)
        prova(not s.errori and not s.esterni, f"rimando a {w}px: console pulita e nessuna richiesta esterna", (s.errori[:2], s.esterni[:2]))
        s.chiudi()
    s = Sessione(browser, viewport={"width": 390, "height": 700})
    for h, atteso in (("#cari-mario-e-lucia", ufficiale + "#cari-mario-e-lucia"),
                      ("#Care-Anna-e-Giulia-De-Santis", ufficiale + "#Care-Anna-e-Giulia-De-Santis"),
                      ("#x-4e69636f6cc3b2", ufficiale + "#x-4e69636f6cc3b2"), ("#%3Cscript%3E", ufficiale)):
        pg = s.pagina(url + h, attendi_font=False)
        prova(pg.get_attribute("#apri", "href") == atteso, f"rimando: {h[:24]} → {atteso[len(ufficiale):] or '(senza nome)'}")
        pg.close()
    s.chiudi()
'''
t = rep(t, "\n\n# ------------------------------------------------------------------ 10. dentro una cornice",
        PROVA_RIMANDO + "\n\n# ------------------------------------------------------------------ 10. dentro una cornice", "prova rimando")

t = rep(t, '    prova_generatore(browser, url, "pagina «Crea i link»", con_hash=False, andata_ritorno=False)\n',
        '    m = re.search(r"urlInvito: \'([^\']*)\'", open(percorso, encoding="utf-8").read())\n'
        '    prova_generatore(browser, url, "pagina «Crea i link»", con_hash=False, andata_ritorno=False, ufficiale=m.group(1) if m else "")\n',
        "generatore con indirizzo ufficiale")
t = rep(t, '        esegui("generatore", prova_generatore, browser, url)\n',
        '        ufficiale = (re.search(r"urlInvito: \'([^\']*)\'", open(percorso, encoding="utf-8").read()) or [None, ""])[1]\n'
        '        esegui("generatore", prova_generatore, browser, url, "generatore", True, True, ufficiale)\n'
        '        if a.rimando:\n'
        '            esegui("rimando", prova_rimando, browser, os.path.realpath(a.rimando), ufficiale)\n',
        "esegui generatore e rimando")
t = rep(t, '    ap.add_argument("--generatore", default=None, help="pagina «Crea i link personali» da provare")\n',
        '    ap.add_argument("--generatore", default=None, help="pagina «Crea i link personali» da provare")\n'
        '    ap.add_argument("--rimando", default=None, help="pagina di rimando all\'invito ufficiale")\n',
        "argomento rimando")
open(P, "w", encoding="utf-8").write(t)
print("test aggiornati per la v15")
