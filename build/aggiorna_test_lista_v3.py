"""Aggiorna test_lista.py e mock_claude_lista.js per la lista v3.

- Excel: la colonna «Mandato da» dopo «Data di invio» sposta di una le colonne seguenti, le formule e l'area di stampa.
- Invio dalla lista: si segna anche chi l'ha mandato (Ivan, proprietario).
- Prova nuova prova_elenco: l'elenco preparato dalla vera pagina «Crea i link» dell'invito v16 viene incollato nella lista;
  anteprima, registrazione, «Annulla», segni «da Jessica», filtro, riepilogo, scheda, Excel, lettura di elenchi strani.
- Il finto Claude può fingere che la lista la usi qualcuno che non è il proprietario (opzione nonProprietario).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import rep  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- finto Claude
M = os.path.join(QUI, "mock_claude_lista.js")
m = open(M, encoding="utf-8").read()
m = rep(m, "    isOwner: async () => true,\n", "    isOwner: async () => !opz.nonProprietario,\n", "proprietario o no")
m = rep(m, "email: null, isOwner: true, canEdit: !!opz.puoScrivere })", "email: null, isOwner: !opz.nonProprietario, canEdit: !!opz.puoScrivere })", "me()")
open(M, "w", encoding="utf-8").write(m)

# ---------------------------------------------------------------- prove
P = os.path.join(QUI, "test_lista.py")
t = open(P, encoding="utf-8").read()
t = rep(t, 'INTESTAZIONI = ["Saluto e nomi", "Data di invio", "Risposta",', 'INTESTAZIONI = ["Saluto e nomi", "Data di invio", "Mandato da", "Risposta",', "intestazioni")
t = rep(t, "    b.click()\n    attendi_db(pg, f\"d.d06.inviato === '{OGGI.isoformat()}'\")\n",
        "    b.click()\n    attendi_db(pg, f\"d.d06.inviato === '{OGGI.isoformat()}' && d.d06.mandatoDa === 'Ivan'\")\n", "invio: chi l'ha mandato")
t = rep(t, "    attendi_db(pg, \"d.d06.inviato === ''\")\n    prova(True, \"lista: «Annulla» toglie la data\")\n",
        "    attendi_db(pg, \"d.d06.inviato === '' && d.d06.mandatoDa === ''\")\n    prova(True, \"lista: «Annulla» toglie la data e chi l'ha mandato\")\n", "annulla l'invio")
t = rep(t, "form[5] == '=SUMIF(C7:C1000,\"Sì\",D7:D1000)'", "form[5] == '=SUMIF(D7:D1000,\"Sì\",E7:E1000)'", "formula degli adulti")
t = rep(t,
        "    prova(mario[2].value == \"Sì\" and mario[3].value == 2 and mario[4].value == 1 and mario[5].value == \"glutine\"\n"
        "          and mario[7].value == \"Mario Rossi e Lucia Bianchi\"",
        "    prova(mario[2].value is None and mario[3].value == \"Sì\" and mario[4].value == 2 and mario[5].value == 1 and mario[6].value == \"glutine\"\n"
        "          and mario[8].value == \"Mario Rossi e Lucia Bianchi\"", "riga completa")
t = rep(t, "    prova(mario[16].value == f'=HYPERLINK(", "    prova(mario[17].value == f'=HYPERLINK(", "link personale")
t = rep(t, "\"excel: link personale cliccabile\", mario[16].value)", "\"excel: link personale cliccabile\", mario[17].value)", "dettaglio del link")
t = rep(t, "    prova(rossi[2].value == \"In attesa\" and rossi[3].value is None and rossi[13].value == 2 and rossi[14].value == 2,",
        "    prova(rossi[3].value == \"In attesa\" and rossi[4].value is None and rossi[14].value == 2 and rossi[15].value == 2,", "in attesa")
t = rep(t, "    prova(righe[\"Gentili signori Bianchi\"][2].value == \"Da mandare\" and righe[\"Caro Marco\"][2].value == \"No\", \"excel: stati\")",
        "    prova(righe[\"Gentili signori Bianchi\"][3].value == \"Da mandare\" and righe[\"Caro Marco\"][3].value == \"No\", \"excel: stati\")", "stati")
t = rep(t, "    prova(righe[\"Ciao Giò\"][12].value == \"328 123 4567\" and righe[\"Ciao Giò\"][12].data_type == \"s\", \"excel: telefono come testo\")",
        "    prova(righe[\"Ciao Giò\"][13].value == \"328 123 4567\" and righe[\"Ciao Giò\"][13].data_type == \"s\", \"excel: telefono come testo\")", "telefono")
t = rep(t, "ws.auto_filter.ref == \"A6:Q18\"", "ws.auto_filter.ref == \"A6:R18\"", "filtri")
t = rep(t,
        "    prova(\"$A$1:$H$18\" in str(ws.print_area) and ws.page_setup.orientation == \"landscape\" and ws.page_setup.paperSize in (9, \"9\"),\n"
        "          \"excel: in stampa le prime 8 colonne su A4 orizzontale\"",
        "    prova(\"$A$1:$I$18\" in str(ws.print_area) and ws.page_setup.orientation == \"landscape\" and ws.page_setup.paperSize in (9, \"9\"),\n"
        "          \"excel: in stampa le prime 9 colonne su A4 orizzontale\"", "area di stampa")
t = rep(t, "    prova(any(t == \"list\" and f == '\"Sì,No,In attesa,Da mandare\"' for t, _, f in dv), \"excel: tendina sulla risposta\", dv)\n",
        "    prova(any(t == \"list\" and f == '\"Sì,No,In attesa,Da mandare\"' and s == \"D7:D1000\" for t, s, f in dv), \"excel: tendina sulla risposta\", dv)\n"
        "    prova(any(t == \"list\" and f == '\"Ivan,Jessica\"' and s == \"C7:C1000\" for t, s, f in dv), \"excel: tendina su «Mandato da»\", dv)\n"
        "    prova(any(t == \"whole\" and s == \"E7:F1000 O7:P1000\" for t, s, f in dv), \"excel: numeri da 0 a 20 su adulti, bambini e previsti\", dv)\n",
        "tendine")
t = rep(t, "f\"larghezze {w}px: «Incolla una risposta» sta nello schermo\"", "f\"larghezze {w}px: «Incolla un messaggio» sta nello schermo\"", "nome della prova")

NUOVA = r'''MESI_BREVI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


def con_data(prep, d):
    """Come conData della pagina: «il 6 dic», «l’8 dic», «il 1° dic»; l'anno solo se diverso da quello di oggi."""
    resto = MESI_BREVI[d.month - 1] + ("" if d.year == OGGI.year else f" {d.year}")
    if d.day == 1:
        return f"{prep} 1° {resto}"
    if d.day in (8, 11):
        return {"il": "l’", "del": "dell’", "al": "all’"}[prep] + f"{d.day} {resto}"
    return f"{prep} {d.day} {resto}"


def data_breve(d):
    """Come dataBreve della pagina: «6 dic», con l'anno solo se diverso da quello di oggi."""
    return f"{d.day} {MESI_BREVI[d.month - 1]}" + ("" if d.year == OGGI.year else f" {d.year}")


def elenco_dal_sito(s, invito_url, nomi):
    """L'elenco come lo prepara Jessica: vera pagina «Crea i link» dell'invito (#crea), «Invia su WhatsApp» per ognuno."""
    g = s.ctx.new_page()
    g.goto(invito_url + "#crea")
    g.fill("#gNomi", "\n".join(nomi))
    g.click("#gCrea")
    for i in range(1, len(nomi) + 1):
        g.click(f"#gLista li:nth-child({i}) .g-azioni a")
    g.wait_for_timeout(150)
    dest, testo = testo_wa(g.get_attribute("#gManda", "href"))
    g.close()
    return dest, testo


def prova_elenco(browser, url, invito_url):
    oggi = OGGI.isoformat()
    s = Sessione(browser, mock={"iniziali": dati_esempio()})
    nomi = ["Cari Mario e Lucia", "Gentili signori Bianchi", "Cari famiglia Rossi", "Caro Giulio Neri"]
    dest, testo = elenco_dal_sito(s, invito_url, nomi)
    data = f"{OGGI.day}/{OGGI.month}/{OGGI.year}"
    atteso = ("Inviti mandati da Jessica (4)\n• Cari Mario e Lucia · " + data + "\n• Gentili signori Bianchi · " + data
              + "\n• Cara famiglia Rossi · " + data + "\n• Caro Giulio Neri · " + data + "\nDa incollare nella Lista degli invitati")
    prova(dest == "wa.me/393289667303" and testo == atteso, "elenco: dal sito parte verso Ivan, nel formato atteso", (dest, testo))
    pg = s.pagina(url)
    prova(pg.inner_text("#bIncolla") == "Incolla un messaggio", "elenco: il tasto si chiama «Incolla un messaggio»")
    pg.click("#bIncolla")
    pg.wait_for_selector("#dIncolla[open]")
    prova(pg.inner_text("#rTitolo") == "Incolla un messaggio" and pg.is_hidden("#rElenco"), "elenco: finestra «Incolla un messaggio»")
    pg.fill("#rTesto", "[06/12/26, 21:40:12] Jessica: " + testo)
    pg.wait_for_timeout(150)
    es = pg.inner_text("#rEsito")
    d00 = dt.date.fromisoformat(giorno(20))
    d03 = dt.date.fromisoformat(giorno(16))
    righe_attese = [
        "Elenco di Jessica: 4 inviti mandati",
        "Cari Mario e Lucia · " + data_breve(OGGI), "Già segnato come mandato " + con_data("il", d00) + ": lo lascio così.",
        "Gentili signori Bianchi · " + data_breve(OGGI), "Lo segno come mandato " + con_data("il", OGGI) + ".",
        "Cara famiglia Rossi · " + data_breve(OGGI), "Già segnato come mandato " + con_data("il", d03) + ": lo lascio così.",
        "Caro Giulio Neri · " + data_breve(OGGI), "Non è nella lista: lo aggiungo, mandato " + con_data("il", OGGI) + "."]
    letto = [r for r in es.split("\n") if r.strip()]
    prova(letto == righe_attese, "elenco: anteprima invito per invito (già segnati, da segnare, nuovi)", letto)
    chi = pg.eval_on_selector_all("input[name=rChi]", "els => els.filter(e => e.checked).map(e => e.value)")
    prova(pg.is_visible("#rElenco") and chi == ["Jessica"] and pg.is_hidden("#rScelta"), "elenco: «Mandati da» già su Jessica", chi)
    prova(pg.inner_text("#rRegistra") == "Registra 2 inviti" and pg.is_enabled("#rRegistra"), "elenco: il tasto dice quanti ne registra", pg.inner_text("#rRegistra"))
    pg.screenshot(path=os.path.join(SCHERMATE_ELENCO, "incolla_elenco_390.png"))
    pg.click("#rRegistra")
    attendi_db(pg, f"d.d06.inviato === '{oggi}' && d.d06.mandatoDa === 'Jessica' && Object.values(d).some(v => v.testo === 'Caro Giulio Neri' && v.inviato === '{oggi}' && v.mandatoDa === 'Jessica')")
    d = db(pg)
    prova(d["d00"]["inviato"] == giorno(20) and not d["d00"].get("mandatoDa") and d["d03"]["inviato"] == giorno(16) and len(d) == 13,
          "elenco: chi era già segnato resta com'è, l'invito nuovo è aggiunto", (d["d00"], d["d03"], len(d)))
    pg.wait_for_timeout(200)
    prova(pg.inner_text("#toastTesto") == "Elenco di Jessica registrato: 1 invito segnato come mandato e 1 invito aggiunto.",
          "elenco: avviso dopo la registrazione", pg.inner_text("#toastTesto"))
    pg.click("#toastAzione")
    attendi_db(pg, "d.d06.inviato === '' && d.d06.mandatoDa === '' && !Object.values(d).some(v => v.testo === 'Caro Giulio Neri')")
    pg.wait_for_timeout(200)
    prova(pg.is_hidden('[data-filtro="jessica"]'), "elenco: «Annulla» rimette tutto com'era, anche l'invito aggiunto")
    pg.click("#bIncolla")
    pg.fill("#rTesto", testo)
    pg.wait_for_timeout(150)
    pg.click("#rRegistra")
    attendi_db(pg, f"d.d06.mandatoDa === 'Jessica' && Object.values(d).some(v => v.testo === 'Caro Giulio Neri')")
    pg.wait_for_timeout(250)
    nuovo = [k for k, v in db(pg).items() if v["testo"] == "Caro Giulio Neri"][0]
    meta = pg.inner_text('.riga[data-id="d06"] .meta')
    prova(meta == "Vicini · inviato " + con_data("il", OGGI) + " da Jessica", "elenco: nella riga «inviato … da Jessica»", meta)
    prova(pg.is_visible('[data-filtro="jessica"]'), "elenco: compare il filtro «Da Jessica»")
    pg.click('[data-filtro="jessica"]')
    vis = pg.eval_on_selector_all("#righe .riga", "els => els.map(e => e.dataset.id)")
    prova(sorted(vis) == sorted(["d06", nuovo]) and pg.inner_text("#conteggio") == "Ne mostro 2 su 13 inviti", "elenco: il filtro mostra gli inviti di Jessica", vis)
    pg.click('[data-filtro="tutti"]')
    pg.click("#bRiepilogo")
    pg.wait_for_selector("#dRiepilogo[open]")
    prova("\nInviti mandati: 10 (2 da Jessica)\n" in pg.inner_text("#qTesto"), "elenco: il riepilogo dice quanti ne ha mandati Jessica", pg.inner_text("#qTesto")[:200])
    chiudi_finestra(pg)
    pg.click("#bIncolla")
    pg.fill("#rTesto", testo)
    pg.wait_for_timeout(150)
    es = pg.inner_text("#rEsito")
    prova(es.count("Già segnato così: non cambio niente.") == 2 and "Niente da registrare" in es and pg.is_disabled("#rRegistra")
          and pg.inner_text("#rRegistra") == "Registra l’elenco", "elenco: incollato due volte non cambia niente", es)
    pg.click(".pillola:has(input[name=rChi][value=Ivan])")
    pg.wait_for_timeout(100)
    es = pg.inner_text("#rEsito")
    prova("Già segnato come mandato " + con_data("il", OGGI) + " da Jessica: lo lascio così." in es and pg.is_disabled("#rRegistra"),
          "elenco: scegliendo Ivan non sovrascrive gli inviti di Jessica", es)
    chiudi_finestra(pg)
    pg.locator('.riga[data-id="d06"] .apri').click()
    pg.wait_for_selector("#dScheda[open]")
    chi = pg.eval_on_selector_all("input[name=sChi]", "els => els.filter(e => e.checked).map(e => e.value)")
    prova(pg.is_visible("#sChiBox") and chi == ["Jessica"], "scheda: «Mandato da» con Jessica scelta", chi)
    pg.click(".pillola:has(input[name=sChi][value=Ivan])")
    attendi_db(pg, "d.d06.mandatoDa === 'Ivan'")
    prova(True, "scheda: «Mandato da» si può cambiare")
    pg.click("#sTogli")
    attendi_db(pg, "d.d06.inviato === '' && d.d06.mandatoDa === ''")
    pg.wait_for_timeout(150)
    prova(pg.is_hidden("#sChiBox"), "scheda: «Togli» toglie anche chi l'ha mandato")
    pg.click("#sOggi")
    attendi_db(pg, f"d.d06.inviato === '{oggi}' && d.d06.mandatoDa === 'Ivan'")
    prova(True, "scheda: «Oggi» segna Ivan, che usa la lista")
    chiudi_finestra(pg)
    pg.set_viewport_size({"width": 1366, "height": 900})
    pg.wait_for_timeout(200)
    invio = pg.inner_text(f'.riga[data-id="{nuovo}"] .t-invio')
    prova(invio.replace("\n", " ") == data_breve(OGGI) + " da Jessica", "elenco: sul computer «da Jessica» sotto la data", invio)
    pg.click("#bExcel")
    pg.wait_for_function("window.__MOCK.salvati.length === 1", timeout=5000)
    dati = base64.b64decode(pg.evaluate("window.__MOCK.salvati[0].base64"))
    percorso = os.path.join(LAVORO_ELENCO, "prova_elenco.xlsx")
    open(percorso, "wb").write(dati)
    ws = openpyxl.load_workbook(percorso)["Invitati"]
    righe = {r[0].value: r for r in ws.iter_rows(min_row=7)}
    prova(righe["Caro Giulio Neri"][2].value == "Jessica" and righe["Gentili signori Bianchi"][2].value == "Ivan" and righe["Caro Marco"][2].value is None,
          "excel: colonna «Mandato da»", [righe[k][2].value for k in ("Caro Giulio Neri", "Gentili signori Bianchi", "Caro Marco")])
    prova(not s.errori and not s.esterni, "elenco: nessun errore e nessuna richiesta esterna", (s.errori, s.esterni))
    s.chiudi()
    s = Sessione(browser, mock={"iniziali": dati_esempio(), "nonProprietario": True})
    pg = s.pagina(url)
    pg.click('.riga[data-id="d06"] [data-invia]')
    attendi_db(pg, f"d.d06.inviato === '{oggi}' && d.d06.mandatoDa === 'Jessica'")
    prova(True, "invio: se la lista la usa Jessica (da Editor), l'invio risulta suo")
    s.chiudi()
    s = Sessione(browser, mock={"iniziali": {}})
    pg = s.pagina(url)
    casi = [
        ("*Inviti mandati da Jessica (2)*\n• Cari Anna - Maria · 6/12/26\n• Caro Marco · 31/02/2026\nCara zia Anna · 7/12/2026\nDa incollare nella Lista degli invitati",
         {"chi": "Jessica", "voci": [{"testo": "Cari Anna - Maria", "data": "2026-12-06"}, {"testo": "Cara zia Anna", "data": "2026-12-07"}]}),
        ("[21:40, 6/12/2026] Jessica: Inviti mandati da Ivan (1)\n• Caro Marco · 6/12/2026", {"chi": "Ivan", "voci": [{"testo": "Caro Marco", "data": "2026-12-06"}]}),
        ("Inviti mandati da Jessica (1)\nDa incollare nella Lista degli invitati", None),
        ("• Caro Marco · 6/12/2026", None),
        ("Ciao Ivan e Jessica!\nRispondo al vostro invito…\n\nNome: Marco\nPresenza: sì, con gioia\nAdulti: 1\nBambini: 0", None),
    ]
    for i, (testo_caso, atteso_caso) in enumerate(casi):
        r = pg.evaluate("t => window.__lista.leggiElenco(t)", testo_caso)
        prova(r == atteso_caso, f"elenco: lettura, caso {i + 1}", r)
    pg.click("#bIncolla")
    pg.fill("#rTesto", "Inviti mandati da Jessica (1)\nDa incollare nella Lista degli invitati")
    pg.wait_for_timeout(150)
    prova("Non riconosco una risposta dell’invito né un elenco" in pg.inner_text("#rEsito") and pg.is_disabled("#rRegistra"),
          "elenco: un elenco vuoto non si registra e lo dice", pg.inner_text("#rEsito"))
    prova(not s.errori, "elenco: lettura senza errori", s.errori)
    s.chiudi()


# ------------------------------------------------------------------ 10. Excel
'''
t = rep(t, "# ------------------------------------------------------------------ 10. Excel\n", NUOVA, "prova dell'elenco")
t = rep(t, "        esegui(\"incolla\", prova_incolla, browser, url, invito_url)\n",
        "        esegui(\"incolla\", prova_incolla, browser, url, invito_url)\n"
        "        if \"leggiElenco\" in open(percorso, encoding=\"utf-8\").read():   # dalla v3\n"
        "            esegui(\"elenco di Jessica\", prova_elenco, browser, url, invito_url)\n", "registrazione della prova")
t = rep(t, "    os.makedirs(a.lavoro, exist_ok=True)\n",
        "    os.makedirs(a.lavoro, exist_ok=True)\n"
        "    global SCHERMATE_ELENCO, LAVORO_ELENCO\n"
        "    SCHERMATE_ELENCO, LAVORO_ELENCO = schermate, a.lavoro\n", "cartelle per la prova dell'elenco")
t = rep(t, "ESITI = []\n", "ESITI = []\nSCHERMATE_ELENCO = LAVORO_ELENCO = \"/tmp\"\n", "cartelle predefinite")
open(P, "w", encoding="utf-8").write(t)
print("aggiornati test_lista.py e mock_claude_lista.js")
