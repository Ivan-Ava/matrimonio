"""Prove automatiche della lista degli invitati: logica, archivio, finestre, Excel, telefono e computer.

Uso: python3 -I test_lista.py <lista.html> --invito <invito.html> --generatore <crea_link.html>
     [--report file.txt] [--schermate cartella] [--lavoro cartella]
La pagina gira con un finto window.claude (mock_claude_lista.js): stesso comportamento dell'archivio vero
(istantanee, scritture in sospeso, errori), dati in memoria. Esce con codice 1 se una prova non passa.
"""
import argparse
import base64
import csv
import datetime as dt
import io
import json
import os
import pathlib
import subprocess
import sys
import urllib.parse
import zipfile
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")

import openpyxl  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(QUI, "mock_claude_lista.js")
URL_SITO = "https://ivan-ava.github.io/matrimonio/"
ROMA = ZoneInfo("Europe/Rome")
ESITI = []
SCHERMATE_ELENCO = LAVORO_ELENCO = "/tmp"
LARGHEZZE = [320, 360, 375, 390, 414, 600, 700, 768, 1024, 1040, 1280, 1366, 1440]
OGGI = dt.date.today()
INTESTAZIONI = ["Saluto e nomi", "Data di invio", "Mandato da", "Risposta", "Adulti", "Bambini", "Allergie o intolleranze", "Note",
                "Nome e cognome", "Nomi degli altri adulti", "Un pensiero", "Data della risposta", "Gruppo", "Telefono",
                "Adulti previsti", "Bambini previsti", "Promemoria", "Link personale"]
NOMI_PROVA = [
    "Cari Mario e Lucia", "Cara zia Anna", "Caro Marco", "Famiglia Rossi", "Cara famiglia Rossi",
    "Care Anna e Giulia De Santis", "Carissimi nonni Pietro e Rosa", "Gentili signori Bianchi", "Gentile Dottoressa Neri",
    "Ciao Giò", "Mario e Lucia", "Marco", "Caro Mario e Lucia", "cari mario e lucia", "Cari Luca, Sara e i bambini",
    "Cara Nicolò D'Amico", "Cari Zoë & Hélène", "Carissima Francesca", "Cari tutti gli amici del calcetto", "Caro Jean-Luc",
    "Carissimi " + "Bartolomeo e Massimiliano e Gianfrancesco e Pierluigi e Mariangela e Giovannantonio",
]


def prova(cond, nome, dettaglio=""):
    ESITI.append((bool(cond), nome, "" if cond else str(dettaglio)[:500]))
    return bool(cond)


def giorno(n):
    return (OGGI - dt.timedelta(days=n)).isoformat()


def invito(testo, i, **campi):
    base = {"testo": testo, "gruppo": "", "telefono": "", "prevAdulti": None, "prevBambini": 0, "inviato": "", "risposta": "",
            "rispostaIl": "", "nome": "", "adulti": 0, "bambini": 0, "altri": "", "allergie": "", "pensiero": "", "note": "",
            "promemoria": "", "creato": 1000 + i, "modificato": 1000 + i}
    base.update(campi)
    return base


def dati_esempio():
    righe = [
        ("Cari Mario e Lucia", dict(gruppo="Famiglia di Ivan", inviato=giorno(20), risposta="si", rispostaIl=giorno(12),
                                    nome="Mario Rossi e Lucia Bianchi", adulti=2, bambini=1, allergie="glutine",
                                    pensiero="Che bello! Non vediamo l’ora di festeggiare con voi.")),
        ("Cara zia Anna", dict(gruppo="Famiglia di Jessica", inviato=giorno(20), risposta="si", rispostaIl=giorno(15), nome="Anna Verdi", adulti=1)),
        ("Caro Marco", dict(gruppo="Amici", inviato=giorno(18), risposta="no", rispostaIl=giorno(10), nome="Marco Neri",
                            pensiero="Purtroppo sarò all’estero, vi abbraccio forte.")),
        ("Cara famiglia Rossi", dict(gruppo="Famiglia di Ivan", inviato=giorno(16), prevAdulti=2, prevBambini=2)),
        ("Care Anna e Giulia De Santis", dict(gruppo="Amiche", inviato=giorno(3))),
        ("Carissimi nonni Pietro e Rosa", dict(gruppo="Famiglia di Jessica", inviato=giorno(25), risposta="si", rispostaIl=giorno(22),
                                               nome="Pietro e Rosa", adulti=2, allergie="lattosio, frutta a guscio",
                                               note="Un tavolo vicino all’ingresso, per la nonna")),
        ("Gentili signori Bianchi", dict(gruppo="Vicini")),
        ("Ciao Giò", dict(gruppo="Colleghi", telefono="328 123 4567")),
        ("Cari Luca, Sara e i bambini", dict(gruppo="Amici", prevAdulti=2, prevBambini=3, note="Chiedere quanti anni hanno i bimbi")),
        ("Caro Federico", dict(gruppo="Colleghi", inviato=giorno(9), promemoria=giorno(1))),
        ("Cari Paolo e Chiara", dict(gruppo="Amici", inviato=giorno(14), risposta="si", rispostaIl=giorno(4), nome="Paolo Gialli e Chiara Blu",
                                     adulti=3, altri="Elena Gialli", bambini=2)),
        ("Cara Francesca", dict(gruppo="Amiche")),
    ]
    return {f"d{i:02d}": invito(t, i, **c) for i, (t, c) in enumerate(righe)}


class Sessione:
    """Contesto del browser con il finto Claude; blocca e registra ogni richiesta verso internet."""

    def __init__(self, browser, mock=None, ora=None, **opzioni):
        opzioni.setdefault("locale", "it-IT")
        opzioni.setdefault("timezone_id", "Europe/Rome")
        opzioni.setdefault("viewport", {"width": 390, "height": 844})
        self.ctx = browser.new_context(**opzioni)
        try:
            self.ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        except Exception:
            pass
        self.esterni, self.errori = [], []
        self.ora = ora

        def instrada(route):
            u = route.request.url
            if u.startswith(("file:", "data:", "blob:", "about:")):
                route.continue_()
            else:
                self.esterni.append(u)
                route.abort()

        self.ctx.route("**/*", instrada)
        opz = {"latenza": 15, "ritardoPrimo": 40}
        opz.update(mock or {})
        self.ctx.add_init_script(script="window.__PROVE__ = true; window.__MOCK_OPZIONI = " + json.dumps(opz) + ";"
                                 "window.__aperti = [];"
                                 "document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[target=_blank]');"
                                 " if (a) { window.__aperti.push(a.href); e.preventDefault(); } }, true);")
        self.ctx.add_init_script(path=MOCK)

    def pagina(self, url, pronta=True):
        pg = self.ctx.new_page()
        pg.on("console", lambda m: self.errori.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: self.errori.append(f"pageerror: {e}"))
        pg.on("dialog", lambda d: (self.errori.append(f"dialogo inatteso: {d.message}"), d.dismiss()))
        if self.ora:
            pg.clock.set_fixed_time(self.ora)
        pg.goto(url)
        pg.evaluate("document.fonts.ready.then(() => true)")
        if pronta:
            pg.wait_for_function("window.__lista && window.__lista.S.caricato", timeout=8000)
            pg.wait_for_timeout(120)
        return pg

    def chiudi(self):
        self.ctx.close()


def db(pg):
    return pg.evaluate("window.__MOCK.tutti()")


def aperti(pg):
    return pg.evaluate("window.__aperti.slice()")


def testo_wa(href):
    u = urllib.parse.urlparse(href)
    return u.netloc + u.path, urllib.parse.parse_qs(u.query).get("text", [""])[0]


def attendi_db(pg, condizione_js, timeout=4000):
    pg.wait_for_function("(() => { const d = window.__MOCK.tutti(); return " + condizione_js + "; })()", timeout=timeout)


def chiudi_finestra(pg):
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(150)


# ------------------------------------------------------------------ 1. file

def prova_statica(percorso):
    t = open(percorso, encoding="utf-8").read()
    kb = len(t.encode("utf-8")) / 1024
    prova(kb < 600, "file: dimensione ragionevole", f"{kb:.0f} KB")
    prova("<title>Ivan &amp; Jessica · Lista degli invitati</title>" in t, "file: titolo della pagina")
    prova('name="viewport" content="width=device-width' in t, "file: viewport per il telefono")
    prova("@@" not in t, "file: nessun segnaposto rimasto")
    prova(URL_SITO in t and "const URL_INVITO = '" + URL_SITO + "'" in t, "file: i link portano al sito ufficiale")
    for vietato in ("IBAN", "IT72", "fonts.googleapis", "<script src", "<link rel=\"stylesheet\""):
        prova(vietato not in t, f"file: niente «{vietato}»")
    prova("function codiceOspite(testo)" in t and "function scomponi(testo)" in t, "file: funzioni del link prese dall'invito")
    prova("dall'invito (stesse funzioni di «Crea i link personali»)" in t, "file: blocco dell'invito riconoscibile")
    prova(t.count("@font-face") == 4, "file: quattro caratteri incorporati", t.count("@font-face"))
    prova("autofocus" not in t, "file: niente autofocus (nella cornice di Claude il browser lo blocca e scrive errori)")


# ------------------------------------------------------------------ 2. stesso saluto, link e messaggio di «Crea i link personali»

def prova_equivalenza(browser, url, generatore):
    s = Sessione(browser)
    g = s.ctx.new_page()
    g.goto(pathlib.Path(generatore).as_uri())
    g.fill("#gNomi", "\n".join(NOMI_PROVA))
    g.click("#gCrea")
    voci = g.evaluate("""() => Array.from(document.querySelectorAll('#gLista li')).filter(li => li.querySelector('.g-saluto')).map(li => ({
        saluto: li.querySelector('.g-saluto').textContent,
        link: (li.querySelector('.g-link a') || {}).href || '',
        wa: (li.querySelector('a.btn.primario') || {}).href || '',
        note: Array.from(li.querySelectorAll('.g-nota')).map(n => n.textContent)}))""")
    pg = s.pagina(url)
    # gli indirizzi si confrontano come li legge il browser (che scrive l'apostrofo come %27)
    nostri = pg.evaluate("nomi => nomi.map(n => { const x = window.__lista.calcolaInvito(n); return x && ({saluto: x.completo, link: new URL(x.link).href,"
                         " wa: new URL('https://wa.me/?text=' + encodeURIComponent(x.messaggio)).href, note: x.avvisi}); })", NOMI_PROVA)
    prova(len(voci) == len(NOMI_PROVA) == len(nostri), "link: stesso numero di inviti del generatore", (len(voci), len(nostri)))
    diversi = []
    for nome, a, b in zip(NOMI_PROVA, voci, nostri):
        if not b or a["saluto"] != b["saluto"] or a["link"] != b["link"] or a["wa"] != b["wa"] or a["note"] != b["note"]:
            diversi.append((nome, a, b))
    prova(not diversi, f"link: saluto, link, messaggio WhatsApp e avvisi identici a «Crea i link personali» ({len(NOMI_PROVA)} nomi)", diversi[:2])
    x = pg.evaluate("window.__lista.calcolaInvito('Famiglia Rossi')")
    prova(x["completo"] == "Cara famiglia Rossi" and x["per"] == "per la famiglia Rossi" and x["baseAdulti"] == 2,
          "link: famiglia senza saluto diventa «Cara famiglia Rossi»", x)
    x = pg.evaluate("window.__lista.calcolaInvito('Ciao Giò')")
    prova(x["codice"].startswith("x-") and x["singolare"] and x["baseAdulti"] == 1, "link: lettere accentate con codice x-", x["codice"])
    prova(pg.evaluate("window.__lista.calcolaInvito('   ')") is None, "link: riga vuota non è un invito")
    s.chiudi()


# ------------------------------------------------------------------ 3. risposte vere, generate dall'invito

def risposta_dall_invito(s, invito_url, codice, passi):
    pg = s.ctx.new_page()
    chiave = "ij-busta-aperta:" + codice.lower()
    pg.add_init_script(script=f"try {{ localStorage.setItem({json.dumps(chiave)}, '1'); }} catch (e) {{}}")
    pg.goto(invito_url + "#" + codice)
    pg.wait_for_selector("#modulo")
    for azione, sel, val in passi:
        if azione == "fill":
            pg.fill(sel, val)
        elif azione == "click":
            pg.click(sel)
    _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
    pg.close()
    return testo


def casi_risposta():
    return [
        ("cari-mario-e-lucia", [("click", '[data-campo="fBambini"][data-passo="1"]', None), ("fill", "#fAllergie", "glutine"),
                                ("fill", "#fMsg", "Che bello!\nCi saremo di sicuro & con gioia 🎉")],
         dict(nome="Mario e Lucia", presenza="si", adulti=2, bambini=1, altri="", allergie="glutine", pensiero="Che bello!\nCi saremo di sicuro & con gioia 🎉")),
        ("caro-marco", [("click", ".pillola:has(input[value=no])", None), ("fill", "#fMsg", "Sarò all’estero, un abbraccio")],
         dict(nome="Marco", presenza="no", adulti=0, bambini=0, altri="", allergie="", pensiero="Sarò all’estero, un abbraccio")),
        ("cari-paolo-e-chiara", [("click", '[data-campo="fAdulti"][data-passo="1"]', None), ("fill", "#fAltri", "Elena Gialli"),
                                 ("click", '[data-campo="fBambini"][data-passo="1"]', None), ("click", '[data-campo="fBambini"][data-passo="1"]', None)],
         dict(nome="Paolo e Chiara", presenza="si", adulti=3, bambini=2, altri="Elena Gialli", allergie="", pensiero="")),
        ("cara-zia-anna", [("fill", "#fNome", "Anna Verdi"), ("fill", "#fAllergie", "nessuna")],
         dict(nome="Anna Verdi", presenza="si", adulti=1, bambini=0, altri="", allergie="", pensiero="")),
    ]


def prova_lettura_risposte(browser, url, invito_url):
    s = Sessione(browser)
    pg = s.pagina(url)
    for codice, passi, atteso in casi_risposta():
        testo = risposta_dall_invito(s, invito_url, codice, passi)
        r = pg.evaluate("t => window.__lista.leggiRisposta(t)", testo)
        ok = r and all(r[k] == v for k, v in atteso.items())
        prova(ok, f"risposta: letta la conferma vera di «{codice}»", (testo, r))
        if r:
            prova(r["data"] == "", f"risposta: «{codice}» senza data di WhatsApp", r["data"])
    codice = pg.evaluate("window.__lista.calcolaInvito('Ciao Giò').codice")
    testo = risposta_dall_invito(s, invito_url, codice, [("fill", "#fAllergie", "frutta a guscio")])
    r = pg.evaluate("t => window.__lista.leggiRisposta(t)", testo)
    prova(r and r["nome"] == "Giò" and r["presenza"] == "si" and r["adulti"] == 1 and r["allergie"] == "frutta a guscio",
          "risposta: invito con lettere accentate (codice x-)", r)
    base = risposta_dall_invito(s, invito_url, "cari-mario-e-lucia", [("fill", "#fAllergie", "lattosio")])
    righe = base.split("\n")
    varianti = {
        "iPhone, più messaggi": ("[05/12/26, 21:59:13] Mario Rossi: " + righe[0] + "\n" + "\n".join(righe[1:]), "2026-12-05"),
        "Android, più messaggi": ("[21:59, 3/1/2027] Mario Rossi: " + righe[0] + "\n" + "\n".join(righe[1:]), "2027-01-03"),
        "chat esportata": ("05/02/27, 09:15 - Mario Rossi: " + righe[0] + "\n" + "\n".join(righe[1:]), "2027-02-05"),
        "a capo di Windows e spazi strani": (base.replace("\n", "\r\n").replace("Adulti:", "‎Adulti:").replace("Nome:", " Nome:"), ""),
        "grassetti di WhatsApp": (base.replace("Presenza:", "*Presenza:").replace("sì, con gioia", "sì, con gioia*"), ""),
    }
    for nome, (t, data) in varianti.items():
        r = pg.evaluate("t => window.__lista.leggiRisposta(t)", t)
        prova(r and r["nome"] == "Mario e Lucia" and r["presenza"] == "si" and r["adulti"] == 2 and r["allergie"] == "lattosio" and r["data"] == data,
              f"risposta: {nome}", r)
    due = pg.evaluate("t => window.__lista.leggiRisposta(t)", base + "\n\n" + base.replace("Presenza: sì, con gioia\nAdulti: 2\nBambini: 0\nAllergie o intolleranze: lattosio", "Presenza: purtroppo no"))
    prova(due and due["presenza"] == "no", "risposta: con due messaggi incollati vale l'ultimo", due)
    for t in ("", "Ciao! Ci saremo in tre", "Nome: \nPresenza: forse", "Grazie mille per l'invito"):
        prova(pg.evaluate("t => window.__lista.leggiRisposta(t)", t) is None, f"risposta: testo non valido rifiutato ({t[:20]!r})")
    anno = dt.date.today().year
    date = {("il", f"{anno}-12-15"): "il 15 dic", ("il", f"{anno}-12-08"): "l’8 dic", ("il", f"{anno}-12-01"): "il 1° dic",
            ("del", f"{anno}-11-11"): "dell’11 nov", ("del", f"{anno}-03-08"): "dell’8 mar", ("del", f"{anno}-06-26"): "del 26 giu",
            ("il", f"{anno + 1}-01-08"): f"l’8 gen {anno + 1}"}
    for (prep, giorno_), atteso in date.items():
        got = pg.evaluate("([p, g]) => window.__lista.conData(p, g)", [prep, giorno_])
        prova(got == atteso, f"date: «{atteso}» con l'articolo giusto", got)
    for (prep, giorno_), atteso in {("al", "2026-12-01"): "al 1° dicembre 2026", ("al", "2027-01-08"): "all’8 gennaio 2027",
                                    ("al", "2027-05-11"): "all’11 maggio 2027", ("il", "2027-05-31"): "il 31 maggio 2027"}.items():
        got = pg.evaluate("([p, g]) => window.__lista.conData(p, g, true)", [prep, giorno_])
        prova(got == atteso, f"date: «{atteso}»", got)
    numeri = {"328 123 4567": "393281234567", "+39 328 1234567": "393281234567", "0039 3281234567": "393281234567",
              "393281234567": "393281234567", "0583 123456": "390583123456", "+44 20 7946 0958": "442079460958", "123": "", "": ""}
    for v, atteso in numeri.items():
        got = pg.evaluate("v => window.__lista.numeroWa(v)", v)
        prova(got == atteso, f"telefono: «{v}» diventa «{atteso or 'nessun numero'}»", got)
    s.chiudi()


# ------------------------------------------------------------------ 4. scadenza e promemoria nelle date giuste

def prova_date(browser, url):
    casi = [
        (dt.datetime(2026, 12, 5, 21, 0, tzinfo=ROMA), "Risposte entro lunedì 31 maggio 2027: mancano 177 giorni."),
        (dt.datetime(2027, 5, 30, 9, 0, tzinfo=ROMA), "Risposte entro lunedì 31 maggio 2027: manca un giorno."),
        (dt.datetime(2027, 5, 31, 23, 30, tzinfo=ROMA), "Oggi, lunedì 31 maggio 2027, è l’ultimo giorno per le risposte."),
        (dt.datetime(2027, 6, 1, 0, 30, tzinfo=ROMA), "Il termine per le risposte, lunedì 31 maggio 2027, è passato: mancano 25 giorni al matrimonio."),
        (dt.datetime(2027, 6, 25, 8, 0, tzinfo=ROMA), "Il termine per le risposte, lunedì 31 maggio 2027, è passato: manca un giorno al matrimonio."),
        (dt.datetime(2027, 6, 26, 8, 0, tzinfo=ROMA), "Il termine per le risposte, lunedì 31 maggio 2027, è passato: oggi è il giorno del matrimonio."),
        (dt.datetime(2027, 7, 2, 8, 0, tzinfo=ROMA), "Il termine per le risposte, lunedì 31 maggio 2027, è passato."),
    ]
    for ora, atteso in casi:
        s = Sessione(browser, ora=ora)
        pg = s.pagina(url)
        got = pg.inner_text("#scadenza")
        prova(got == atteso, f"date: scadenza il {ora:%d/%m/%Y}", got)
        if ora.month == 12:
            p = pg.evaluate("[window.__lista.testoPromemoria(window.__lista.calcolaInvito('Cari Mario e Lucia')),"
                            " window.__lista.testoPromemoria(window.__lista.calcolaInvito('Cara zia Anna'))]")
            prova(p[0] == "Cari Mario e Lucia,\nun piccolo promemoria per il nostro matrimonio di sabato 26 giugno 2027: ci farebbe piacere sapere se ci sarete.\n\n"
                  "Potete rispondere dall’invito, qui:\n" + URL_SITO + "#cari-mario-e-lucia\n\nVi chiediamo una risposta entro lunedì 31 maggio.\nUn abbraccio,\nIvan e Jessica",
                  "promemoria: testo per più persone", p[0])
            prova(p[1].startswith("Cara zia Anna,\nun piccolo promemoria") and "se ci sarai." in p[1] and "Puoi rispondere dall’invito, qui:\n" in p[1]
                  and "Ti chiediamo una risposta entro lunedì 31 maggio." in p[1], "promemoria: testo per una persona", p[1])
        if ora.month == 6 and ora.day == 1:
            p = pg.evaluate("window.__lista.testoPromemoria(window.__lista.calcolaInvito('Cari Mario e Lucia'))")
            prova("Ci servirebbe una risposta appena potete." in p and "entro lunedì 31 maggio" not in p,
                  "promemoria: dopo il 31 maggio non cita più la scadenza", p)
        s.chiudi()


# ------------------------------------------------------------------ 5. lista vuota, aggiungere inviti

def prova_aggiungi(browser, url):
    s = Sessione(browser)
    pg = s.pagina(url)
    prova(pg.is_visible("#vuoto") and pg.is_hidden("#strumenti") and pg.is_hidden("#caricamento"), "vuota: si vede l'invito a cominciare")
    prova(pg.inner_text("#tMandati") == "0" and pg.inner_text("#tAdulti") == "0" and pg.inner_text("#tMandatiDi") == "", "vuota: totali a zero")
    prova(pg.inner_text("#syncTesto") == "Tutto salvato", "vuota: stato «Tutto salvato»", pg.inner_text("#syncTesto"))
    pg.click("#bPrimi")
    pg.wait_for_selector("#dAggiungi[open]")
    prova(pg.evaluate("document.activeElement && document.activeElement.classList.contains('chiudi')"),
          "aggiungi: all'apertura non parte la tastiera (fuoco sulla X)")
    pg.fill("#aNomi", "Cari Mario e Lucia\n\nCara zia Anna\nFamiglia Rossi\ncari mario e lucia\nCaro Mario e Lucia\n  Ciao Giò  \n   \nCari marco e luisa")
    pg.wait_for_timeout(250)
    voci = pg.eval_on_selector_all("#aAnteprima li", "els => els.map(e => ({t: e.innerText, doppio: e.classList.contains('doppio')}))")
    prova(len(voci) == 7, "aggiungi: anteprima di ogni riga piena (righe vuote saltate)", voci)
    prova(voci[0]["t"].startswith("Cari Mario e Lucia,") and "per Mario e Lucia" in voci[0]["t"] and "2 adulti previsti" in voci[0]["t"],
          "aggiungi: saluto, busta e posti previsti", voci[0])
    prova(voci[2]["t"].startswith("Cara famiglia Rossi,") and "per la famiglia Rossi" in voci[2]["t"], "aggiungi: famiglia", voci[2])
    prova(voci[3]["doppio"] and "È già scritto sopra" in voci[3]["t"], "aggiungi: lo stesso nome scritto due volte (anche minuscolo) entra una volta", voci[3])
    prova("Controllate le maiuscole: «marco luisa»." in voci[6]["t"], "aggiungi: avviso sulle maiuscole (come il generatore)", voci[6])
    prova("al singolare" in voci[4]["t"], "aggiungi: avviso sul saluto al singolare", voci[4])
    prova(voci[5]["t"].startswith("Ciao Giò,") and "1 adulto previsto" in voci[5]["t"], "aggiungi: spazi tolti, singolare", voci[5])
    prova(pg.inner_text("#aAggiungi") == "Aggiungi 6 inviti" and pg.is_enabled("#aAggiungi"), "aggiungi: tasto con il numero", pg.inner_text("#aAggiungi"))
    pg.fill("#aNomi", "Cari Mario e Lucia\nCara zia Anna\nCaro Marco\nCari Paolo e Chiara")
    pg.fill("#aGruppo", "Amici")
    pg.wait_for_timeout(250)
    pg.click("#aAggiungi")
    pg.wait_for_selector("#dAggiungi", state="hidden")
    attendi_db(pg, "Object.keys(d).length === 4")
    d = sorted(db(pg).values(), key=lambda v: v["creato"])
    prova([v["testo"] for v in d] == ["Cari Mario e Lucia", "Cara zia Anna", "Caro Marco", "Cari Paolo e Chiara"] and all(v["gruppo"] == "Amici" for v in d),
          "aggiungi: quattro documenti, nell'ordine, con il gruppo", d)
    prova(all(v["inviato"] == "" and v["risposta"] == "" and v["prevAdulti"] is None for v in d), "aggiungi: campi iniziali vuoti", d[0])
    pg.wait_for_timeout(200)
    prova(pg.locator("#righe .riga").count() == 4 and pg.is_hidden("#vuoto") and pg.is_visible("#strumenti"), "aggiungi: righe in lista")
    prova(pg.inner_text("#toastTesto") == "Ho aggiunto 4 inviti.", "aggiungi: avviso in basso", pg.inner_text("#toastTesto"))
    prova(pg.inner_text("#lMandare") == "4 da mandare" and pg.inner_text("#tMandatiDi") == "di 4", "aggiungi: totali aggiornati")
    pg.click("#bAggiungi")
    pg.fill("#aNomi", "Cari Mario e Lucia\ncara zia anna")
    pg.wait_for_timeout(250)
    voci = pg.eval_on_selector_all("#aAnteprima li", "els => els.map(e => e.innerText)")
    prova(pg.is_disabled("#aAggiungi") and "È già nella lista" in voci[0], "aggiungi: un nome già in lista non si aggiunge", voci)
    chiudi_finestra(pg)
    prova(pg.is_hidden("#dAggiungi") and pg.evaluate("!document.documentElement.classList.contains('modale')"), "aggiungi: Esc chiude e sblocca la pagina")
    prova(not s.errori and not s.esterni, "aggiungi: nessun errore e nessuna richiesta esterna", (s.errori, s.esterni))
    s.chiudi()


# ------------------------------------------------------------------ 6. scheda: invio, campi, risposta a mano, eliminazione

def prova_scheda(browser, url):
    s = Sessione(browser, mock={"iniziali": dati_esempio()})
    pg = s.pagina(url)
    riga = pg.locator('.riga[data-id="d07"] .apri')
    riga.click()
    pg.wait_for_selector("#dScheda[open]")
    prova(pg.inner_text("#sTitolo") == "Ciao Giò" and pg.inner_text("#sChip") == "Da mandare", "scheda: titolo e stato")
    prova(pg.inner_text("#sComeSaluto") == "Ciao Giò," and "Sotto la busta: «per Giò»" in pg.inner_text("#sComePer"), "scheda: come lo vedrà l'invitato")
    prova(pg.evaluate("document.activeElement.classList.contains('chiudi')"), "scheda: il fuoco va sulla X, niente tastiera")
    dest, testo = testo_wa(pg.get_attribute("#sWa", "href"))
    attesa_link = pg.evaluate("window.__lista.calcolaInvito('Ciao Giò').link")
    prova(dest == "wa.me/393281234567" and testo.startswith("Ciao Giò,\ncon tanta gioia ti invitiamo") and attesa_link in testo,
          "scheda: WhatsApp alla chat giusta con il messaggio singolare", (dest, testo[:80]))
    prova(pg.inner_text("#sTelAiuto") == "WhatsApp aprirà la chat con +39 328 123 4567.", "scheda: numero riconosciuto e scritto in chiaro", pg.inner_text("#sTelAiuto"))
    prova(pg.get_attribute("#sGuarda", "href") == attesa_link and pg.inner_text("#sLink") == attesa_link, "scheda: «Guarda l'invito» e link")
    pg.click("#sWa")
    attendi_db(pg, f"d.d07.inviato === '{OGGI.isoformat()}'")
    prova(pg.input_value("#sInviato") == OGGI.isoformat() and pg.inner_text("#sChip") == "In attesa", "scheda: «Invia su WhatsApp» segna la data di oggi")
    prova(aperti(pg)[-1].startswith("https://wa.me/393281234567?text="), "scheda: WhatsApp si apre fuori dalla pagina", aperti(pg)[-1:])
    prova(pg.is_visible("#sNotaInvio") and "Segnato come inviato oggi." in pg.inner_text("#sNotaInvio"), "scheda: nota con «Annulla»")
    pg.click("#sNotaInvioAzione")
    attendi_db(pg, "d.d07.inviato === ''")
    prova(pg.input_value("#sInviato") == "" and pg.inner_text("#sChip") == "Da mandare", "scheda: «Annulla» toglie la data")
    pg.click("#sCopiaMsg")
    pg.wait_for_timeout(150)
    appunti = pg.evaluate("navigator.clipboard.readText()")
    prova(appunti.startswith("Ciao Giò,\ncon tanta gioia") and pg.inner_text("#sCopiaMsg") == "Copiato", "scheda: «Copia il messaggio»", appunti[:40])
    prova("segna come inviato oggi" in pg.inner_text("#sNotaInvio"), "scheda: dopo la copia propone di segnare l'invio")
    pg.click("#sNotaInvioAzione")
    attendi_db(pg, f"d.d07.inviato === '{OGGI.isoformat()}'")
    prova(True, "scheda: segnato dopo la copia")
    pg.fill("#sGruppo", "Colleghi di Jessica")
    pg.fill("#sNote", "Porta la chitarra")
    pg.click('[data-campo="prevAdulti"][data-passo="1"]')
    pg.click('[data-campo="prevBambini"][data-passo="1"]')
    pg.click("#sTitolo")
    attendi_db(pg, "d.d07.gruppo === 'Colleghi di Jessica' && d.d07.note === 'Porta la chitarra' && d.d07.prevAdulti === 2 && d.d07.prevBambini === 1")
    prova(True, "scheda: gruppo, note e posti previsti salvati")
    pg.wait_for_timeout(400)
    prova(pg.inner_text("#sSalvato") == "Salvato", "scheda: «Salvato» in alto", pg.inner_text("#sSalvato"))
    pg.click(".pillola:has(input[name=sRisposta][value=si])")
    attendi_db(pg, f"d.d07.risposta === 'si' && d.d07.rispostaIl === '{OGGI.isoformat()}' && d.d07.adulti === 2 && d.d07.bambini === 1 && d.d07.nome === 'Giò'")
    prova(pg.is_visible("#sSeSi") and pg.input_value("#sAdulti") == "2" and pg.input_value("#sNome") == "Giò",
          "scheda: «Sì» a mano riprende i posti previsti, il nome e la data")
    pg.click('[data-campo="adulti"][data-passo="-1"]')
    pg.fill("#sAllergie", "crostacei")
    pg.fill("#sPensiero", "Ci sarò!")
    pg.click("#sTitolo")
    attendi_db(pg, "d.d07.adulti === 1 && d.d07.allergie === 'crostacei' && d.d07.pensiero === 'Ci sarò!'")
    prova(True, "scheda: adulti, allergie e pensiero salvati")
    pg.fill("#sTesto", "")
    pg.wait_for_timeout(900)
    prova(db(pg)["d07"]["testo"] == "Ciao Giò" and "Scrivi il saluto" in pg.inner_text("#sAvvisi"), "scheda: un saluto vuoto non si salva")
    pg.click("#sNote")
    pg.wait_for_timeout(100)
    prova(pg.input_value("#sTesto") == "Ciao Giò", "scheda: lasciando il campo vuoto torna il saluto di prima", pg.input_value("#sTesto"))
    pg.fill("#sTesto", "Ciao Giò e Marta")
    pg.wait_for_timeout(100)
    prova(pg.inner_text("#sComeSaluto") == "Ciao Giò e Marta," and "più persone" in pg.inner_text("#sComePer")
          and pg.is_visible("#sNotaInviato"), "scheda: cambiando i nomi l'anteprima segue e avvisa che il link cambia")
    pg.click("#sTitolo")
    attendi_db(pg, "d.d07.testo === 'Ciao Giò e Marta'")
    pg.wait_for_timeout(60)
    prova(pg.inner_text("#sTitolo") == "Ciao Giò e Marta" and pg.locator('.riga[data-id="d07"] .vc .saluto').inner_text() == "Ciao Giò e Marta",
          "scheda: nuovo saluto salvato, anche nella lista")
    pg.fill("#sNote", "Porta la chitarra e il cajón")
    pg.evaluate("window.__MOCK.scriviRemoto('d07', {gruppo: 'Cambiato da Jessica'})")
    pg.wait_for_timeout(300)
    prova(pg.input_value("#sGruppo") == "Cambiato da Jessica" and pg.input_value("#sNote") == "Porta la chitarra e il cajón",
          "scheda: una modifica fatta altrove arriva, senza toccare il campo che stai scrivendo")
    chiudi_finestra(pg)
    attendi_db(pg, "d.d07.note === 'Porta la chitarra e il cajón'")
    prova(pg.is_hidden("#dScheda"), "scheda: chiudendo si salva quello che stavi scrivendo")
    pg.locator('.riga[data-id="d11"] .apri').click()
    pg.wait_for_selector("#dScheda[open]")
    pg.click("#sElimina")
    prova(pg.is_visible("#sConferma") and pg.is_hidden("#sElimina"), "elimina: chiede conferma")
    pg.click("#sEliminaNo")
    prova(pg.is_visible("#sElimina") and "d11" in db(pg), "elimina: «No» non elimina")
    pg.click("#sElimina")
    pg.click("#sEliminaSi")
    attendi_db(pg, "!d.d11")
    pg.wait_for_timeout(150)
    prova(pg.is_hidden("#dScheda") and pg.locator('.riga[data-id="d11"]').count() == 0 and "Ho eliminato «Cara Francesca»." in pg.inner_text("#toastTesto"),
          "elimina: eliminato, con avviso")
    copia_prima = dati_esempio()["d11"]
    pg.click("#toastAzione")
    attendi_db(pg, "!!d.d11")
    ripreso = db(pg)["d11"]
    prova(all(ripreso[k] == copia_prima[k] for k in ("testo", "gruppo", "creato")), "elimina: «Annulla» lo rimette com'era, stesso posto", ripreso)
    pg.locator('.riga[data-id="d03"] .apri').click()
    pg.wait_for_selector("#dScheda[open]")
    pg.evaluate("window.__MOCK.eliminaRemoto('d03')")
    pg.wait_for_selector("#dScheda", state="hidden")
    prova("è stato eliminato" in pg.inner_text("#toastTesto"), "scheda: se l'invito viene eliminato altrove, la scheda si chiude e lo dice")
    prova(not s.errori and not s.esterni, "scheda: nessun errore e nessuna richiesta esterna", (s.errori, s.esterni))
    s.chiudi()


# ------------------------------------------------------------------ 7. invio dalla lista e promemoria

def prova_invio_lista(browser, url):
    s = Sessione(browser, mock={"iniziali": dati_esempio()})
    pg = s.pagina(url)
    b = pg.locator('.riga[data-id="d06"] [data-invia]')
    prova(b.is_visible() and b.inner_text() == "Invia su WhatsApp", "lista: «Invia su WhatsApp» sulle righe da mandare")
    dest, testo = testo_wa(b.get_attribute("href"))
    prova(dest == "wa.me/" and testo.startswith("Gentili signori Bianchi,\ncon tanta gioia vi invitiamo"), "lista: messaggio plurale, contatto da scegliere", (dest, testo[:60]))
    b.click()
    attendi_db(pg, f"d.d06.inviato === '{OGGI.isoformat()}' && d.d06.mandatoDa === 'Ivan'")
    pg.wait_for_timeout(150)
    prova("segnato come inviato oggi" in pg.inner_text("#toastTesto") and pg.is_visible("#toastAzione"), "lista: avviso con «Annulla»")
    prova(pg.locator('.riga[data-id="d06"] .chip').first.inner_text() == "In attesa", "lista: la riga passa a «In attesa»")
    pg.click("#toastAzione")
    attendi_db(pg, "d.d06.inviato === '' && d.d06.mandatoDa === ''")
    prova(True, "lista: «Annulla» toglie la data e chi l'ha mandato")
    prova(pg.locator('.riga[data-id="d03"] [data-promemoria]').count() == 1, "lista: «Promemoria» per chi aspetta da più di 7 giorni")
    prova(pg.locator('.riga[data-id="d04"] [data-promemoria]').count() == 0, "lista: niente promemoria dopo soli 3 giorni")
    prova(pg.locator('.riga[data-id="d09"] [data-promemoria]').count() == 0, "lista: niente promemoria se ne è appena partito uno")
    _, testo = testo_wa(pg.get_attribute('.riga[data-id="d03"] [data-promemoria]', "href"))
    prova(testo.startswith("Cara famiglia Rossi,\nun piccolo promemoria") and "#cara-famiglia-rossi" in testo, "lista: testo del promemoria", testo[:80])
    pg.click('.riga[data-id="d03"] [data-promemoria]')
    attendi_db(pg, f"d.d03.promemoria === '{OGGI.isoformat()}'")
    pg.wait_for_timeout(150)
    prova(pg.locator('.riga[data-id="d03"] [data-promemoria]').count() == 0, "lista: dopo il promemoria il tasto sparisce per una settimana")
    s.chiudi()


# ------------------------------------------------------------------ 8. incollare le risposte

def prova_incolla(browser, url, invito_url):
    s = Sessione(browser, mock={"iniziali": dati_esempio()})
    pg = s.pagina(url)
    testo_fr = risposta_dall_invito(s, invito_url, "cara-famiglia-rossi",
                                    [("fill", "#fNome", "Famiglia Rossi"), ("click", '[data-campo="fBambini"][data-passo="1"]', None),
                                     ("click", '[data-campo="fBambini"][data-passo="1"]', None), ("fill", "#fAllergie", "uova"),
                                     ("fill", "#fMsg", "Grazie! Arriviamo in quattro.")])
    pg.click("#bIncolla")
    pg.wait_for_selector("#dIncolla[open]")
    prova(pg.is_disabled("#rRegistra") and pg.is_hidden("#rScelta"), "incolla: tasto spento finché non c'è un messaggio")
    pg.fill("#rTesto", "[12/01/27, 18:02:11] Gianni Rossi: " + testo_fr)
    pg.wait_for_timeout(150)
    letto = pg.inner_text("#rEsito")
    prova("Famiglia Rossi" in letto and "Sì, con gioia" in letto and "uova" in letto and "Arriviamo in quattro" in letto, "incolla: mostra cosa ha letto", letto)
    prova(pg.input_value("#rInvito") == "d03", "incolla: trova da sola l'invito giusto (famiglia Rossi)", pg.input_value("#rInvito"))
    prova(pg.input_value("#rData") == "2027-01-12", "incolla: data presa dal messaggio di WhatsApp", pg.input_value("#rData"))
    pg.click("#rRegistra")
    attendi_db(pg, "d.d03.risposta === 'si' && d.d03.adulti === 2 && d.d03.bambini === 2 && d.d03.allergie === 'uova' && d.d03.rispostaIl === '2027-01-12'"
               " && d.d03.nome === 'Famiglia Rossi' && d.d03.pensiero === 'Grazie! Arriviamo in quattro.'")
    pg.wait_for_timeout(200)
    prova(pg.is_hidden("#dIncolla") and "Risposta registrata: Cara famiglia Rossi." in pg.inner_text("#toastTesto"), "incolla: registrata, con avviso")
    prova(pg.inner_text("#tAdulti") == "10" and pg.inner_text("#tBambini") == "5" and pg.inner_text("#tRisposte") == "6",
          "incolla: totali aggiornati subito", (pg.inner_text("#tAdulti"), pg.inner_text("#tBambini"), pg.inner_text("#tRisposte")))
    pg.click("#toastAzione")
    attendi_db(pg, "d.d03.risposta === '' && d.d03.adulti === 0 && d.d03.allergie === ''")
    prova(True, "incolla: «Annulla» rimette com'era")
    testo_no = risposta_dall_invito(s, invito_url, "care-anna-e-giulia-de-santis",
                                    [("fill", "#fNome", "Anna De Santis"), ("click", ".pillola:has(input[value=no])", None)])
    pg.click("#bIncolla")
    pg.fill("#rTesto", testo_no)
    pg.wait_for_timeout(150)
    prova(pg.input_value("#rInvito") == "d04", "incolla: «Anna De Santis» porta a «Care Anna e Giulia De Santis»", pg.input_value("#rInvito"))
    prova(pg.input_value("#rData") == OGGI.isoformat(), "incolla: senza data di WhatsApp vale oggi")
    pg.click("#rRegistra")
    attendi_db(pg, "d.d04.risposta === 'no' && d.d04.adulti === 0")
    prova(True, "incolla: «Purtroppo no» registrato")
    testo_gia = risposta_dall_invito(s, invito_url, "cara-zia-anna", [("fill", "#fNome", "Anna Verdi"), ("click", ".pillola:has(input[value=no])", None)])
    pg.click("#bIncolla")
    pg.fill("#rTesto", testo_gia)
    pg.wait_for_timeout(150)
    prova(pg.input_value("#rInvito") == "d01" and pg.is_visible("#rAvviso") and "già una risposta" in pg.inner_text("#rAvviso"),
          "incolla: avvisa se sostituisce una risposta già arrivata", pg.inner_text("#rAvviso"))
    chiudi_finestra(pg)
    pg.click("#bIncolla")
    prova(pg.input_value("#rTesto") == "", "incolla: si riapre vuota")
    estraneo = "Ciao Ivan e Jessica!\nRispondo al vostro invito per il matrimonio di sabato 26 giugno 2027.\n\nNome: Ugo Fantozzi\nPresenza: sì, con gioia\nAdulti: 1\nBambini: 0\nAllergie o intolleranze: nessuna"
    pg.fill("#rTesto", estraneo)
    pg.wait_for_timeout(150)
    prova(pg.input_value("#rInvito") == "" and pg.is_disabled("#rRegistra"), "incolla: se il nome non c'è, chiede di scegliere")
    pg.select_option("#rInvito", "nuovo")
    prova(pg.is_enabled("#rRegistra"), "incolla: si può creare un invito nuovo")
    pg.click("#rRegistra")
    attendi_db(pg, "Object.values(d).some(v => v.testo === 'Ugo Fantozzi' && v.risposta === 'si' && v.adulti === 1)")
    prova(True, "incolla: invito nuovo creato con la risposta")
    pg.wait_for_timeout(200)
    pg.click("#toastAzione")
    pg.wait_for_selector("#dScheda[open]")
    prova(pg.inner_text("#sTitolo") == "Ugo Fantozzi", "incolla: «Apri» porta alla scheda del nuovo invito")
    chiudi_finestra(pg)
    pg.click("#bIncolla")
    pg.fill("#rTesto", "Ci saremo! A presto")
    pg.wait_for_timeout(150)
    prova("Non riconosco una risposta" in pg.inner_text("#rEsito") and pg.is_disabled("#rRegistra"), "incolla: un messaggio scritto a mano non si registra da solo")
    chiudi_finestra(pg)
    pg.locator('.riga[data-id="d09"] .apri').click()
    pg.wait_for_selector("#dScheda[open]")
    pg.click("#sIncollaBox summary")
    testo_fed = risposta_dall_invito(s, invito_url, "caro-federico", [("fill", "#fAllergie", "noci")])
    pg.fill("#sIncolla", testo_fed)
    attendi_db(pg, f"d.d09.risposta === 'si' && d.d09.allergie === 'noci' && d.d09.rispostaIl === '{OGGI.isoformat()}'")
    pg.wait_for_timeout(150)
    prova(pg.input_value("#sAllergie") == "noci" and pg.inner_text("#sIncollaOk") == "Fatto: Federico, sì con 1 adulto e 0 bambini. Controlla qui sotto."
          and not pg.evaluate("document.getElementById('sIncollaBox').open"), "incolla nella scheda: compila i campi, richiude il riquadro e lo dice", pg.inner_text("#sIncollaOk"))
    prova(not s.errori and not s.esterni, "incolla: nessun errore e nessuna richiesta esterna", (s.errori, s.esterni))
    s.chiudi()


# ------------------------------------------------------------------ 9. totali, filtri, ricerca, ordine, riepilogo

def prova_totali(browser, url):
    s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": 1366, "height": 900})
    pg = s.pagina(url)
    t = {k: pg.inner_text("#" + k) for k in ("tMandati", "tMandatiDi", "tRisposte", "tRisposteDi", "tAdulti", "tBambini", "lSi", "lNo", "lAttesa", "lMandare", "lAllergie")}
    atteso = {"tMandati": "8", "tMandatiDi": "di 12", "tRisposte": "5", "tRisposteDi": "di 8", "tAdulti": "8", "tBambini": "3",
              "lSi": "4 sì", "lNo": "1 no", "lAttesa": "3 in attesa", "lMandare": "4 da mandare", "lAllergie": "2 con allergie"}
    prova(t == atteso, "totali: inviti mandati, risposte, adulti e bambini confermati", t)
    prova(pg.inner_text("#tMandatiL") == "inviti mandati" and pg.inner_text("#tAdultiL") == "adulti confermati", "totali: etichette")
    prova(pg.inner_text("#stima") == "Contando anche chi deve ancora rispondere: circa 19 adulti e 8 bambini.", "totali: stima con i posti previsti", pg.inner_text("#stima"))
    larg = pg.evaluate("['bSi','bNo','bAttesa'].map(i => Math.round(parseFloat(document.getElementById(i).style.width) * 1000) / 1000)")
    prova(larg == [33.333, 8.333, 25.0], "totali: barra proporzionata", larg)
    prova(pg.get_attribute("#barra", "aria-label") == "Risposte: 4 sì, 1 no, 3 in attesa, 4 da mandare", "totali: barra leggibile anche a voce")
    prova(pg.inner_text("#conteggio") == "12 inviti", "lista: conteggio", pg.inner_text("#conteggio"))

    def visibili():
        return pg.eval_on_selector_all("#righe .riga", "els => els.map(e => e.dataset.id)")
    pg.click('[data-filtro="si"]')
    prova(visibili() == ["d00", "d01", "d05", "d10"] and pg.inner_text("#conteggio") == "Ne mostro 4 su 12 inviti", "filtri: «Sì»", visibili())
    pg.click('[data-filtro="attesa"]')
    prova(visibili() == ["d03", "d04", "d09"], "filtri: «In attesa» mostra i mandati senza risposta", visibili())
    pg.click('[data-filtro="mandare"]')
    prova(visibili() == ["d06", "d07", "d08", "d11"], "filtri: «Da mandare»", visibili())
    pg.click('[data-filtro="no"]')
    prova(visibili() == ["d02"], "filtri: «No»", visibili())
    pg.click("#lAllergie")
    prova(visibili() == ["d00", "d05"] and pg.get_attribute('[data-filtro="allergie"]', "aria-pressed") == "true", "filtri: «2 con allergie» dai totali", visibili())
    pg.click('[data-filtro="tutti"]')
    pg.fill("#cerca", "rossi")
    pg.wait_for_timeout(250)
    prova(visibili() == ["d00", "d03"], "ricerca: «rossi» trova saluto e nome della risposta", visibili())
    pg.fill("#cerca", "nicolò")
    pg.wait_for_timeout(250)
    prova(pg.is_visible("#nessuno") and not visibili(), "ricerca: nessun risultato, con «Mostra tutti»")
    pg.click("#bAzzera")
    prova(len(visibili()) == 12 and pg.input_value("#cerca") == "", "ricerca: «Mostra tutti» azzera")
    pg.fill("#cerca", "giò")
    pg.wait_for_timeout(250)
    prova(visibili() == ["d07"], "ricerca: accenti indifferenti", visibili())
    pg.fill("#cerca", "")
    pg.wait_for_timeout(250)
    pg.select_option("#ordine", "nome")
    ordine = pg.eval_on_selector_all("#righe .riga", "els => els.map(e => e.dataset.id)")
    prova(ordine == ["d01", "d04", "d06", "d09", "d11", "d07", "d08", "d02", "d00", "d10", "d05", "d03"],
          "ordine: per nome, senza saluto e senza «zia», «nonni», «famiglia», «signori»", ordine)
    pg.select_option("#ordine", "stato")
    stati = pg.eval_on_selector_all("#righe .riga .vt .chip", "els => els.map(e => e.textContent)")
    prova(stati == ["Da mandare"] * 4 + ["In attesa"] * 3 + ["Sì"] * 4 + ["No"], "ordine: per risposta", stati)
    pg.select_option("#ordine", "invio")
    date = pg.eval_on_selector_all("#righe .riga", "els => els.map(e => e.dataset.id)")
    prova(date == ["d04", "d09", "d10", "d03", "d02", "d00", "d01", "d05", "d06", "d07", "d08", "d11"],
          "ordine: per data di invio, i più recenti in cima e quelli da mandare in fondo", date)
    prova(pg.is_visible("#gruppo"), "gruppi: compare il filtro per gruppo")
    pg.select_option("#gruppo", "Colleghi")
    prova(sorted(visibili()) == ["d07", "d09"], "gruppi: «Colleghi»", visibili())
    pg.reload()
    pg.wait_for_function("window.__lista && window.__lista.S.caricato")
    pg.wait_for_timeout(150)
    prova(pg.input_value("#gruppo") == "Colleghi" and pg.input_value("#ordine") == "invio", "preferenze: filtro e ordine ricordati su questo telefono")
    pg.select_option("#gruppo", "")
    pg.click("#bRiepilogo")
    pg.wait_for_selector("#dRiepilogo[open]")
    r = pg.inner_text("#qTesto")
    articolo = "al 1° " if OGGI.day == 1 else f"all’{OGGI.day} " if OGGI.day in (8, 11) else f"al {OGGI.day} "
    atteso = ("Lista degli invitati di Ivan e Jessica\nSituazione " + articolo + ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
              "settembre", "ottobre", "novembre", "dicembre"][OGGI.month - 1] + f" {OGGI.year}\n\nInviti in lista: 12\nInviti mandati: 8\nRisposte arrivate: 5 (4 sì, 1 no)\n"
              "In attesa di risposta: 3\nDa mandare: 4\n\nAdulti confermati: 8\nBambini confermati: 3\nPersone confermate: 11\n"
              "Stima con chi deve ancora rispondere: 19 adulti e 8 bambini\n\nAllergie e intolleranze:\n- Mario Rossi e Lucia Bianchi: glutine\n"
              "- Pietro e Rosa: lattosio, frutta a guscio")
    prova(r == atteso, "riepilogo: situazione completa", r)
    pg.click(".pillola:has(input[name=qTipo][value=ristorante])")
    r = pg.inner_text("#qTesto")
    prova(r == "Matrimonio di Ivan e Jessica, sabato 26 giugno 2027\n\nAdulti: 8\nBambini: 3\nTotale: 11 persone\n\nAllergie e intolleranze:\n"
          "- Mario Rossi e Lucia Bianchi: glutine\n- Pietro e Rosa: lattosio, frutta a guscio\n\nMancano ancora 7 risposte: i numeri possono cambiare.",
          "riepilogo: per il ristorante", r)
    _, wa = testo_wa(pg.get_attribute("#qWa", "href"))
    prova(wa == r, "riepilogo: lo stesso testo su WhatsApp")
    pg.click("#qCopia")
    pg.wait_for_timeout(150)
    prova(pg.evaluate("navigator.clipboard.readText()") == r and pg.inner_text("#qCopia") == "Copiato", "riepilogo: «Copia»")
    chiudi_finestra(pg)
    pg.evaluate("window.__MOCK.scriviRemoto('nuovo1', {testo: 'Cari Tom e Jerry', creato: 99999, risposta: 'si', adulti: 2, bambini: 0, inviato: '2027-01-01'})")
    pg.wait_for_timeout(300)
    prova(pg.inner_text("#tAdulti") == "10" and pg.locator('.riga[data-id="nuovo1"]').count() == 1, "tempo reale: un invito aggiunto da Jessica compare subito")
    pg.evaluate("window.__MOCK.scriviRemoto('nuovo2', {testo: 123, risposta: 'forse', adulti: 'tanti', bambini: -4, inviato: '2027-02-31', creato: 'ieri', note: '<img src=x onerror=alert(1)>'})")
    pg.wait_for_timeout(300)
    riga = pg.locator('.riga[data-id="nuovo2"]')
    prova(riga.count() == 1 and pg.inner_text("#tAdulti") == "10" and "<img" in riga.inner_text() and pg.evaluate("!document.querySelector('#righe img')"),
          "dati strani: puliti e mostrati come testo, senza rompere niente", riga.inner_text() if riga.count() else "")
    prova(not s.errori and not s.esterni, "totali: nessun errore e nessuna richiesta esterna", (s.errori, s.esterni))
    s.chiudi()


MESI_BREVI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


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

def prova_excel(browser, url, lavoro):
    s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": 1366, "height": 900})
    pg = s.pagina(url)
    pg.click("#bExcel")
    pg.wait_for_function("window.__MOCK.salvati.length === 1", timeout=5000)
    sal = pg.evaluate("window.__MOCK.salvati[0]")
    prova(sal["filename"] == f"Lista invitati Ivan e Jessica {OGGI.isoformat()}.xlsx", "excel: nome del file", sal["filename"])
    pg.wait_for_timeout(150)
    prova(pg.inner_text("#toastTesto").startswith("Excel pronto"), "excel: avviso")
    dati = base64.b64decode(sal["base64"])
    percorso = os.path.join(lavoro, "prova_lista.xlsx")
    with open(percorso, "wb") as fh:
        fh.write(dati)
    z = zipfile.ZipFile(io.BytesIO(dati))
    prova(z.testzip() is None and "xl/worksheets/sheet1.xml" in z.namelist(), "excel: archivio integro", z.namelist())
    wb = openpyxl.load_workbook(percorso)
    ws = wb["Invitati"]
    prova(ws["A1"].value == "Lista degli invitati · Ivan & Jessica" and ws["A2"].value.startswith("Matrimonio di sabato 26 giugno 2027 · aggiornata "),
          "excel: titolo e sottotitolo", ws["A2"].value)
    prova([c.value for c in ws[6]] == INTESTAZIONI, "excel: colonne nell'ordine giusto", [c.value for c in ws[6]])
    prova(ws.max_row == 6 + 12, "excel: una riga per invito", ws.max_row)
    form = [ws.cell(4, i).value for i in range(1, 9)]
    prova(form[0] == "=COUNTA(A7:A1000)" and form[5] == '=SUMIF(D7:D1000,"Sì",E7:E1000)' and form[7] == "=F4+G4", "excel: totali con formule vere", form)
    wbv = openpyxl.load_workbook(percorso, data_only=True)
    valori = [wbv["Invitati"].cell(4, i).value for i in range(1, 9)]
    prova(valori == [12, 8, 5, 4, 1, 8, 3, 11], "excel: valori dei totali già calcolati", valori)
    righe = {r[0].value: r for r in ws.iter_rows(min_row=7)}
    mario = righe["Cari Mario e Lucia"]
    prova(mario[2].value is None and mario[3].value == "Sì" and mario[4].value == 2 and mario[5].value == 1 and mario[6].value == "glutine"
          and mario[8].value == "Mario Rossi e Lucia Bianchi" and isinstance(mario[1].value, dt.datetime)
          and mario[1].value.date() == OGGI - dt.timedelta(days=20) and mario[1].number_format == "dd/mm/yyyy",
          "excel: riga completa, con date vere", [c.value for c in mario])
    prova(mario[17].value == f'=HYPERLINK("{URL_SITO}#cari-mario-e-lucia","{URL_SITO}#cari-mario-e-lucia")', "excel: link personale cliccabile", mario[17].value)
    rossi = righe["Cara famiglia Rossi"]
    prova(rossi[3].value == "In attesa" and rossi[4].value is None and rossi[14].value == 2 and rossi[15].value == 2, "excel: in attesa senza numeri, con i previsti", [c.value for c in rossi])
    prova(righe["Gentili signori Bianchi"][3].value == "Da mandare" and righe["Caro Marco"][3].value == "No", "excel: stati")
    prova(righe["Ciao Giò"][13].value == "328 123 4567" and righe["Ciao Giò"][13].data_type == "s", "excel: telefono come testo")
    prova(ws.freeze_panes == "B7" and ws.auto_filter.ref == "A6:R18", "excel: intestazione bloccata e filtri", (ws.freeze_panes, ws.auto_filter.ref))
    prova("$A$1:$I$18" in str(ws.print_area) and ws.page_setup.orientation == "landscape" and ws.page_setup.paperSize in (9, "9"),
          "excel: in stampa le prime 9 colonne su A4 orizzontale", (ws.print_area, ws.page_setup.orientation, ws.page_setup.paperSize))
    dv = [(d.type, d.sqref.__str__(), d.formula1) for d in ws.data_validations.dataValidation]
    prova(any(t == "list" and f == '"Sì,No,In attesa,Da mandare"' and s == "D7:D1000" for t, s, f in dv), "excel: tendina sulla risposta", dv)
    prova(any(t == "list" and f == '"Ivan,Jessica"' and s == "C7:C1000" for t, s, f in dv), "excel: tendina su «Mandato da»", dv)
    prova(any(t == "whole" and s == "E7:F1000 O7:P1000" for t, s, f in dv), "excel: numeri da 0 a 20 su adulti, bambini e previsti", dv)
    prova(len(ws.conditional_formatting) >= 1, "excel: colori per la risposta")
    prova(ws["A6"].fill.fgColor.rgb == "FF6E1427" and ws["A6"].font.color.rgb == "FFFFFFFF", "excel: intestazione bordeaux")
    # copia senza i valori dei totali: LibreOffice deve calcolarli dalle formule
    senza = os.path.join(lavoro, "prova_ricalcolo.xlsx")
    with zipfile.ZipFile(io.BytesIO(dati)) as zi, zipfile.ZipFile(senza, "w", zipfile.ZIP_DEFLATED) as zo:
        for nome in zi.namelist():
            b = zi.read(nome)
            if nome == "xl/worksheets/sheet1.xml":
                import re as _re
                x = b.decode("utf-8")
                riga4 = _re.search(r'<row r="4".*?</row>', x).group(0)
                x = x.replace(riga4, _re.sub(r"</f><v>[^<]*</v>", "</f>", riga4))
                b = x.encode("utf-8")
            zo.writestr(nome, b)
    soffice = subprocess.run(["soffice", "--headless", "--convert-to", "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,false,false,false,-1",
                              "--outdir", lavoro, senza], capture_output=True, text=True, timeout=180)
    csv_percorso = os.path.join(lavoro, "prova_ricalcolo-Invitati.csv")
    if not os.path.exists(csv_percorso):
        csv_percorso = os.path.join(lavoro, "prova_ricalcolo.csv")
    if prova(os.path.exists(csv_percorso), "excel: LibreOffice lo apre", soffice.stderr[-300:]):
        righe_csv = list(csv.reader(open(csv_percorso, encoding="utf-8")))
        prova(righe_csv[3][:8] == ["12", "8", "5", "4", "1", "8", "3", "11"], "excel: LibreOffice calcola dalle formule gli stessi totali", righe_csv[3][:8])
    pdf = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", lavoro, percorso], capture_output=True, text=True, timeout=120)
    prova(os.path.exists(os.path.join(lavoro, "prova_lista.pdf")), "excel: si stampa (PDF da LibreOffice)", pdf.stderr[-200:])
    s.chiudi()
    s = Sessione(browser, mock={"iniziali": dati_esempio(), "senzaDownloads": True})
    pg = s.pagina(url)
    pg.click("#bExcel")
    pg.wait_for_timeout(300)
    tab = pg.evaluate("navigator.clipboard.readText()")
    prova(tab.split("\n")[0].split("\t") == INTESTAZIONI and len(tab.split("\n")) == 13, "excel: dove non si scaricano file, copia la tabella", tab[:120])
    prova("Ho copiato la tabella" in pg.inner_text("#toastTesto"), "excel: e lo dice", pg.inner_text("#toastTesto"))
    s.chiudi()
    s = Sessione(browser, mock={"iniziali": {}})
    pg = s.pagina(url)
    pg.click("#bExcel")
    pg.wait_for_function("window.__MOCK.salvati.length === 1", timeout=5000)
    vuoto = base64.b64decode(pg.evaluate("window.__MOCK.salvati[0].base64"))
    p2 = os.path.join(lavoro, "prova_vuota.xlsx")
    open(p2, "wb").write(vuoto)
    w = openpyxl.load_workbook(p2, data_only=True)["Invitati"]
    prova([w.cell(4, i).value for i in range(1, 9)] == [0] * 8, "excel: anche con la lista vuota")
    s.chiudi()


# ------------------------------------------------------------------ 11. stati: senza Claude, sola lettura, errori

def prova_stati(browser, url):
    s = Sessione(browser, mock={"senzaDb": True})
    pg = s.pagina(url, pronta=False)
    pg.wait_for_selector("#avvisoPagina:not([hidden])", timeout=6000)
    prova("Questa lista si apre solo da Claude" in pg.inner_text("#avvisoPagina") and pg.is_disabled("#bAggiungi") and pg.is_hidden("#vuoto"),
          "stati: fuori da Claude lo spiega e non fa finta di salvare")
    prova(pg.inner_text("#syncTesto") == "Lista non disponibile", "stati: stato in alto", pg.inner_text("#syncTesto"))
    s.chiudi()
    s = Sessione(browser, mock={"puoScrivere": False, "iniziali": dati_esempio()})
    pg = s.pagina(url, pronta=False)
    pg.wait_for_selector("#avvisoPagina:not([hidden])", timeout=6000)
    prova("Questa lista è privata" in pg.inner_text("#avvisoPagina") and pg.locator("#righe .riga").count() == 0 and pg.inner_text("#tAdulti") == "–",
          "stati: chi non ha il permesso non vede i dati")
    s.chiudi()
    s = Sessione(browser, mock={"iniziali": dati_esempio(), "erroreScrittura": "unavailable"})
    pg = s.pagina(url)
    pg.click('.riga[data-id="d06"] [data-invia]')
    pg.wait_for_function("document.getElementById('syncTesto').textContent === 'Non salvato'", timeout=6000)
    prova("controlla la connessione" in pg.inner_text("#toastTesto"), "stati: se il salvataggio non riesce lo dice", pg.inner_text("#toastTesto"))
    log = pg.evaluate("window.__MOCK.log.filter(x => x[0] === 'update').length")
    prova(log == 2, "stati: riprova una volta da sola prima di arrendersi", log)
    pg.wait_for_timeout(200)
    prova(pg.locator('.riga[data-id="d06"] [data-invia]').count() == 1, "stati: se non si salva, la riga torna «Da mandare»")
    s.chiudi()
    s = Sessione(browser, mock={"canNull": True, "iniziali": dati_esempio()})
    pg = s.pagina(url)
    prova(pg.locator("#righe .riga").count() == 12 and pg.is_enabled("#bAggiungi"), "stati: se Claude non dice i permessi, si prova a usare la lista")
    s.chiudi()
    s = Sessione(browser, mock={"maiRisponde": True})
    pg = s.pagina(url, pronta=False)
    prova(pg.inner_text("#syncTesto") == "Apro la lista…" and pg.is_visible("#caricamento"), "stati: mentre apre lo dice")
    pg.wait_for_function("document.getElementById('syncTesto').textContent === 'La lista non risponde'", timeout=14000)
    prova(True, "stati: dopo 10 secondi senza risposta lo dice")
    s.chiudi()


# ------------------------------------------------------------------ 12. telefono e computer: larghezze, temi, schermate

def sbordi(pg):
    return pg.evaluate("""() => {
        const W = document.documentElement.clientWidth;
        const fuori = [];
        if (document.documentElement.scrollWidth > W + 1) fuori.push('pagina ' + document.documentElement.scrollWidth + '>' + W);
        for (const el of document.querySelectorAll('.pagina *, dialog[open] *')) {
            const r = el.getBoundingClientRect();
            if (!r.width || getComputedStyle(el).position === 'fixed') continue;
            if (el.closest('.filtri') || el.closest('.nascosto')) continue;
            if (r.right > W + 1 || r.left < -1) fuori.push((el.id || el.className || el.tagName) + ' ' + Math.round(r.left) + '…' + Math.round(r.right));
        }
        for (const el of document.querySelectorAll('.btn, .chip, .vt > span, .filtro, .cifra .n, h1, h2')) {
            if (el.offsetParent && el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== 'hidden') fuori.push('testo che esce: ' + (el.id || el.className) + ' «' + el.textContent.slice(0, 30) + '»');
        }
        return fuori.slice(0, 8);
    }""")


def prova_larghezze(browser, url, cartella):
    for w in LARGHEZZE:
        h = 844 if w < 700 else 900
        s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": w, "height": h},
                     is_mobile=w < 700, has_touch=w < 1024, device_scale_factor=2 if w in (390, 1366) else 1)
        pg = s.pagina(url)
        f = sbordi(pg)
        prova(not f, f"larghezze {w}px: niente esce dallo schermo", f)
        tabella = pg.is_visible("#intest")
        prova(tabella == (w >= 1040), f"larghezze {w}px: {'foglio a colonne' if w >= 1040 else 'una scheda per invito'}", tabella)
        if w <= 414:
            tot = pg.evaluate("(() => { const r = document.querySelector('.totali').getBoundingClientRect(); return r.bottom; })()")
            prova(tot < h, f"larghezze {w}px: i totali stanno nel primo schermo", tot)
        if w in (390, 1366, 700, 320):
            pg.screenshot(path=os.path.join(cartella, f"lista_{w}.png"))
            pg.screenshot(path=os.path.join(cartella, f"lista_{w}_intera.png"), full_page=True)
        if w in (320, 390, 700, 1366):
            pg.locator('.riga[data-id="d00"] .apri').click()
            pg.wait_for_selector("#dScheda[open]")
            pg.wait_for_timeout(250)
            f = sbordi(pg)
            prova(not f, f"larghezze {w}px: la scheda dell'invito sta nello schermo", f)
            corpo = pg.evaluate("(() => { const c = document.querySelector('#dScheda .f-corpo'); return c.scrollWidth <= c.clientWidth + 1; })()")
            prova(corpo, f"larghezze {w}px: la scheda scorre solo in verticale")
            if w in (390, 1366):
                pg.screenshot(path=os.path.join(cartella, f"scheda_{w}.png"))
            chiudi_finestra(pg)
            pg.click("#bIncolla")
            pg.fill("#rTesto", "Ciao Ivan e Jessica!\nRispondo al vostro invito per il matrimonio di sabato 26 giugno 2027.\n\nNome: Paolo Gialli e Chiara Blu\n"
                    "Presenza: sì, con gioia\nAdulti: 3\nAltri adulti: Elena Gialli\nBambini: 2\nAllergie o intolleranze: nessuna\n\nGrazie di cuore, ci vediamo al parco!")
            pg.wait_for_timeout(250)
            f = sbordi(pg)
            prova(not f, f"larghezze {w}px: «Incolla un messaggio» sta nello schermo", f)
            if w in (390, 1366):
                pg.screenshot(path=os.path.join(cartella, f"incolla_{w}.png"))
            chiudi_finestra(pg)
        prova(not s.errori and not s.esterni, f"larghezze {w}px: nessun errore e nessuna richiesta esterna", (s.errori, s.esterni))
        s.chiudi()
    s = Sessione(browser, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = s.pagina(url)
    pg.screenshot(path=os.path.join(cartella, "vuota_390.png"), full_page=True)
    pg.click("#bAggiungi")
    pg.fill("#aNomi", "Cari Mario e Lucia\nCara zia Anna\nFamiglia Rossi\ncari mario e lucia")
    pg.wait_for_timeout(250)
    prova(not sbordi(pg), "larghezze 390px: «Aggiungi inviti» sta nello schermo", sbordi(pg))
    pg.screenshot(path=os.path.join(cartella, "aggiungi_390.png"))
    s.chiudi()


def prova_temi(browser, url, cartella):
    for nome, opz in (("scuro", {"color_scheme": "dark"}), ("chiaro", {"color_scheme": "light"})):
        s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2, **opz)
        pg = s.pagina(url)
        c = pg.evaluate("""() => ({fondo: getComputedStyle(document.body).backgroundColor, titolo: getComputedStyle(document.querySelector('.testa h1')).color,
            carta: getComputedStyle(document.querySelector('.totali')).backgroundColor, numero: getComputedStyle(document.querySelector('#tAdulti')).color})""")
        if nome == "scuro":
            prova(c["titolo"] == "rgb(246, 233, 220)" and c["carta"] == "rgb(255, 255, 255)", "temi: di notte fondo bordeaux scuro e cartoncini bianchi", c)
            pg.screenshot(path=os.path.join(cartella, "lista_390_scuro.png"))
        else:
            prova(c["titolo"] == "rgb(110, 20, 39)" and c["numero"] == "rgb(110, 20, 39)", "temi: di giorno titolo e numeri bordeaux", c)
        s.chiudi()
    s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": 1366, "height": 900}, color_scheme="light")
    pg = s.pagina(url)
    pg.evaluate("document.documentElement.dataset.theme = 'dark'")
    pg.wait_for_timeout(100)
    t = pg.evaluate("getComputedStyle(document.querySelector('.testa h1')).color")
    prova(t == "rgb(246, 233, 220)", "temi: segue anche il tema scelto in Claude (data-theme)", t)
    pg.screenshot(path=os.path.join(cartella, "lista_1366_scuro.png"))
    s.chiudi()
    s = Sessione(browser, mock={"iniziali": dati_esempio()}, reduced_motion="reduce")
    pg = s.pagina(url)
    a = pg.evaluate("[getComputedStyle(document.querySelector('.riga')).animationName, getComputedStyle(document.querySelector('#bSi')).transitionDuration]")
    prova(a[0] == "none" and a[1] in ("0s", "0s, 0s"), "movimento ridotto: niente animazioni", a)
    s.chiudi()


def prova_accessibilita(browser, url):
    s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = s.pagina(url)
    font = pg.evaluate("""[document.fonts.check('600 20px "Cormorant Garamond"'), document.fonts.check('italic 500 20px "Cormorant Garamond"'),
        document.fonts.check('400 30px "Pinyon Script"')]""")
    prova(all(font), "caratteri: Cormorant Garamond e Pinyon Script caricati", font)
    senza = pg.evaluate("""() => Array.from(document.querySelectorAll('button, a, input, select, textarea')).filter(el => {
        if (el.type === 'radio' || el.closest('.nascosto') || el.closest('[hidden]')) return false;
        const nome = (el.getAttribute('aria-label') || el.textContent || '').trim() || (el.labels && el.labels.length) || el.getAttribute('placeholder') && el.getAttribute('aria-label');
        return !nome; }).map(el => el.id || el.outerHTML.slice(0, 60))""")
    prova(not senza, "accessibilità: ogni comando ha un nome", senza)
    piccoli = pg.evaluate("""() => Array.from(document.querySelectorAll('.pagina button, .pagina a.btn, .pagina input, .pagina select')).filter(el => el.offsetParent)
        .map(el => [el.id || el.className, Math.round(el.getBoundingClientRect().height)]).filter(([, h]) => h < 40)""")
    prova(not piccoli, "accessibilità: comandi grandi almeno 40 px", piccoli)
    corpi = pg.evaluate("""() => Array.from(document.querySelectorAll('.pagina *')).filter(el => el.offsetParent && el.childNodes.length
        && Array.from(el.childNodes).some(n => n.nodeType === 3 && n.textContent.trim())).map(el => parseFloat(getComputedStyle(el).fontSize)).filter(f => f < 14)""")
    prova(not corpi, "accessibilità: niente testo sotto i 14 px", corpi[:5])
    ingr = pg.evaluate("Array.from(document.querySelectorAll('input:not([type=radio]), textarea, select')).filter(e => parseFloat(getComputedStyle(e).fontSize) < 16).map(e => e.id)")
    prova(not ingr, "accessibilità: campi da 16 px o più (niente zoom su iPhone)", ingr)
    pg.keyboard.press("Tab")
    pg.keyboard.press("Tab")
    f = pg.evaluate("document.activeElement.id || document.activeElement.className")
    prova(bool(f), "accessibilità: si naviga con la tastiera", f)
    s.chiudi()


def estrai_testi(browser, url, destinazione):
    """Tutti i testi visibili (pagina e finestre) e i messaggi che partono, in un file da rileggere."""
    s = Sessione(browser, mock={"iniziali": dati_esempio()}, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = s.pagina(url)
    parti = ["=== PAGINA (con 12 inviti di prova) ===", pg.inner_text(".pagina")]
    pg.locator('.riga[data-id="d03"] .apri').click()
    pg.wait_for_selector("#dScheda[open]")
    pg.click("#sIncollaBox summary")
    parti += ["", "=== SCHEDA DI UN INVITO (in attesa) ===", pg.inner_text("#dScheda")]
    chiudi_finestra(pg)
    pg.click("#bAggiungi")
    pg.fill("#aNomi", "Cari Mario e Lucia\nCari marco e luisa\nCaro Mario e Lucia\nFamiglia Verdi")
    pg.wait_for_timeout(250)
    parti += ["", "=== AGGIUNGI INVITI ===", pg.inner_text("#dAggiungi")]
    chiudi_finestra(pg)
    pg.click("#bIncolla")
    pg.fill("#rTesto", "Ci saremo!")
    pg.wait_for_timeout(150)
    parti += ["", "=== INCOLLA UNA RISPOSTA (messaggio scritto a mano) ===", pg.inner_text("#dIncolla")]
    chiudi_finestra(pg)
    pg.click("#bRiepilogo")
    parti += ["", "=== RIEPILOGO: SITUAZIONE ===", pg.inner_text("#qTesto")]
    pg.click(".pillola:has(input[name=qTipo][value=ristorante])")
    parti += ["", "=== RIEPILOGO: PER IL RISTORANTE ===", pg.inner_text("#qTesto")]
    chiudi_finestra(pg)
    for nome in ("Cari Mario e Lucia", "Cara zia Anna"):
        parti += ["", f"=== PROMEMORIA SU WHATSAPP ({nome}) ===",
                  pg.evaluate("n => window.__lista.testoPromemoria(window.__lista.calcolaInvito(n))", nome)]
    s.chiudi()
    s = Sessione(browser, ora=dt.datetime(2027, 6, 2, 12, 0, tzinfo=ROMA))
    pg = s.pagina(url)
    parti += ["", "=== PROMEMORIA DOPO IL 31 MAGGIO (Cari Mario e Lucia) ===",
              pg.evaluate("window.__lista.testoPromemoria(window.__lista.calcolaInvito('Cari Mario e Lucia'))")]
    s.chiudi()
    for opz, titolo in (({"senzaDb": True}, "FUORI DA CLAUDE"), ({"puoScrivere": False}, "SENZA PERMESSO")):
        s = Sessione(browser, mock=opz)
        pg = s.pagina(url, pronta=False)
        pg.wait_for_selector("#avvisoPagina:not([hidden])", timeout=6000)
        parti += ["", f"=== AVVISO {titolo} ===", pg.inner_text("#avvisoPagina")]
        s.chiudi()
    with open(destinazione, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parti) + "\n")
    prova(True, f"testi: estratti in {os.path.basename(destinazione)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--invito", required=True)
    ap.add_argument("--generatore", required=True)
    ap.add_argument("--report", default=None)
    ap.add_argument("--schermate", default=None)
    ap.add_argument("--lavoro", default="/tmp/prove_lista")
    ap.add_argument("--testi", default=None, help="file in cui scrivere tutti i testi da rileggere")
    a = ap.parse_args()
    percorso = os.path.realpath(a.html)
    url = pathlib.Path(percorso).as_uri()
    invito_url = pathlib.Path(os.path.realpath(a.invito)).as_uri()
    schermate = a.schermate or os.path.join(a.lavoro, "schermate")
    os.makedirs(schermate, exist_ok=True)
    os.makedirs(a.lavoro, exist_ok=True)
    global SCHERMATE_ELENCO, LAVORO_ELENCO
    SCHERMATE_ELENCO, LAVORO_ELENCO = schermate, a.lavoro

    def esegui(nome, funzione, *argomenti):
        try:
            funzione(*argomenti)
        except Exception as ex:  # una prova che si interrompe non deve fermare le altre
            prova(False, f"{nome}: prova interrotta", f"{type(ex).__name__}: {str(ex).splitlines()[0]}")

    esegui("file", prova_statica, percorso)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        esegui("link", prova_equivalenza, browser, url, os.path.realpath(a.generatore))
        esegui("risposte", prova_lettura_risposte, browser, url, invito_url)
        esegui("date", prova_date, browser, url)
        esegui("aggiungi", prova_aggiungi, browser, url)
        esegui("scheda", prova_scheda, browser, url)
        esegui("invio dalla lista", prova_invio_lista, browser, url)
        esegui("incolla", prova_incolla, browser, url, invito_url)
        if "leggiElenco" in open(percorso, encoding="utf-8").read():   # dalla v3
            esegui("elenco di Jessica", prova_elenco, browser, url, invito_url)
        esegui("totali", prova_totali, browser, url)
        esegui("excel", prova_excel, browser, url, a.lavoro)
        esegui("stati", prova_stati, browser, url)
        esegui("larghezze", prova_larghezze, browser, url, schermate)
        esegui("temi", prova_temi, browser, url, schermate)
        esegui("accessibilità", prova_accessibilita, browser, url)
        if a.testi:
            esegui("testi", estrai_testi, browser, url, a.testi)
        browser.close()
    righe = [("OK      " if e else "ERRORE  ") + n + (("  →  " + d) if d else "") for e, n, d in ESITI]
    falliti = sum(1 for e, _, _ in ESITI if not e)
    riepilogo = f"\n{len(ESITI) - falliti}/{len(ESITI)} prove superate, {falliti} non superate"
    testo = "\n".join(righe) + riepilogo
    print(testo if falliti else "\n".join(r for r in righe if r.startswith("ERRORE")) + riepilogo)
    if a.report:
        os.makedirs(os.path.dirname(os.path.realpath(a.report)), exist_ok=True)
        with open(a.report, "w", encoding="utf-8") as fh:
            fh.write(testo + "\n")
    sys.exit(1 if falliti else 0)


if __name__ == "__main__":
    main()
