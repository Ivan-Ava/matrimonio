"""Prove automatiche dell'invito: file, struttura, comportamento su telefono e computer.

Uso: python3 -I test_invito.py <invito.html> --template <template.html> [--report file.txt]
Esce con codice 1 se almeno una prova non passa.
"""
import argparse
import datetime as dt
import os
import pathlib
import re
import sys
import tempfile
import urllib.parse
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")

import icalendar  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

import build_invito  # noqa: E402
import comune as C  # noqa: E402
import valida  # noqa: E402

ESITI = []
LARGHEZZE = [320, 360, 375, 390, 414, 430, 768, 1024, 1440]


def prova(cond, nome, dettaglio=""):
    ESITI.append((bool(cond), nome, "" if cond else str(dettaglio)[:400]))
    return bool(cond)


def hexx(s):
    return s.encode("utf-8").hex()


class Sessione:
    """Contesto del browser che blocca e registra ogni richiesta verso internet."""

    def __init__(self, browser, **opzioni):
        opzioni.setdefault("locale", "it-IT")
        opzioni.setdefault("timezone_id", "Europe/Rome")
        self.ctx = browser.new_context(**opzioni)
        self.esterni, self.errori, self.finestre = [], [], []

        def instrada(route):
            u = route.request.url
            if u.startswith(("file:", "data:", "blob:", "about:")):
                route.continue_()
            else:
                self.esterni.append(u)
                route.abort()

        self.ctx.route("**/*", instrada)

    def pagina(self, url, attendi_font=True):
        pg = self.ctx.new_page()
        pg.on("console", lambda m: self.errori.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: self.errori.append(f"pageerror: {e}"))
        pg.on("popup", lambda p: self.finestre.append(p))
        pg.on("dialog", lambda d: (self.errori.append(f"dialogo inatteso: {d.message}"), d.dismiss()))
        pg.goto(url)
        if attendi_font:
            pg.evaluate("document.fonts.ready.then(() => true)")
        return pg

    def chiudi(self):
        self.ctx.close()


def apri_busta(pg, attesa_apparizione=3600):
    pg.click("#sigillo")
    pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    pg.wait_for_timeout(attesa_apparizione)


# ------------------------------------------------------------------ 1. file e struttura

def prova_statica(percorso):
    testo = open(percorso, encoding="utf-8").read()
    prova(valida.valida(percorso), "struttura HTML, id unici, script valido (HTMLParser + node --check)")
    script = "".join(re.findall(r"<script>(.*?)</script>", testo, flags=re.S))
    prova(not re.search(r"\b(alert|confirm|prompt)\s*\(|window\.open", script), "nessun alert/confirm/prompt/window.open")
    prova(' style="' not in testo, "nessun attributo style in linea")
    prova(not re.search(r'<script[^>]+src=|<link[^>]+rel="stylesheet"|<img\b|fonts\.googleapis|@import', testo),
          "nessuna risorsa esterna da caricare (font, immagini, script)")
    prova(len(testo.encode("utf-8")) < 600_000, "peso del file sotto 600 KB", f"{len(testo.encode()) / 1024:.0f} KB")
    prova('<html lang="it">' in testo, "lingua italiana dichiarata")
    prova(testo.count("<h1") == 1, "un solo titolo principale h1")
    prova('href="tel:+393289667303"' in testo and 'href="tel:+393483241927"' in testo, "numeri di telefono cliccabili corretti")
    prova("iban" not in testo.lower() and not re.search(r"\bIT\d{2}[A-Z]\d{10}", testo), "nessun IBAN nella pagina")
    prova('name="robots" content="noindex, nofollow"' in testo, "pagina esclusa dai motori di ricerca")
    for l in ("parco", "comune", "bardotto"):
        prova(C.LUOGHI[l]["place_id"] in testo, f"collegamento Google Maps con place_id per {l}")


# ------------------------------------------------------------------ 2. tutte le larghezze

def prova_larghezze(browser, url):
    for w in LARGHEZZE:
        mobile = w < 768
        s = Sessione(browser, viewport={"width": w, "height": 800 if mobile else 900}, is_mobile=mobile,
                     has_touch=mobile, device_scale_factor=2 if mobile else 1)
        pg = s.pagina(url)
        prova(pg.is_visible("#busta"), f"{w}px: la busta compare alla prima apertura")
        trab = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        prova(trab <= 0, f"{w}px: busta senza scorrimento orizzontale", trab)
        apri_busta(pg)
        trab = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        prova(trab <= 0, f"{w}px: pagina senza scorrimento orizzontale", trab)
        fuori = pg.evaluate("""() => {
          const out = [];
          document.querySelectorAll('.carta').forEach(c => {
            if (c.hidden || !c.offsetParent) return;
            const r = c.getBoundingClientRect();
            c.querySelectorAll('*').forEach(el => {
              if (!el.getClientRects().length) return;
              const q = el.getBoundingClientRect();
              if (q.width === 0 && q.height === 0) return;
              if (q.left < r.left - 0.5 || q.right > r.right + 0.5)
                out.push((el.id || el.className.baseVal || el.className || el.tagName) + ' [' + Math.round(q.left) + ',' + Math.round(q.right) + ']');
            });
          });
          return out.slice(0, 6);
        }""")
        prova(not fuori, f"{w}px: nessun elemento esce dai cartoncini", fuori)
        tagli = pg.evaluate("""() => Array.from(document.querySelectorAll('.btn, .pillola span, .titolo, .data-n'))
            .filter(el => el.getClientRects().length && el.scrollWidth > el.clientWidth + 1)
            .map(el => el.textContent.trim().slice(0, 30))""")
        prova(not tagli, f"{w}px: nessun testo tagliato in tasti e titoli", tagli)
        font = pg.evaluate("""() => {
          const f = Array.from(document.fonts).map(x => [x.family.replace(/"/g, ''), x.weight, x.style, x.status]);
          return {errori: f.filter(x => x[3] === 'error'), caricati: f.filter(x => x[3] === 'loaded').map(x => x.slice(0, 3).join(' '))};
        }""")
        servono = ["Pinyon Script 400 normal", "Cormorant Garamond 500 normal", "Cormorant Garamond 600 normal",
                   "Cormorant Garamond 400 italic", "Cormorant Garamond 500 italic"]
        mancano = [x for x in servono if x not in font["caricati"]]
        prova(not font["errori"] and not mancano, f"{w}px: caratteri incorporati caricati", f"mancano {mancano}, errori {font['errori']}")
        prova(not s.esterni, f"{w}px: nessuna richiesta verso internet", s.esterni[:3])
        prova(not s.errori, f"{w}px: console senza errori", s.errori[:3])
        s.chiudi()


# ------------------------------------------------------------------ 3. busta

def prova_busta(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = s.pagina(url)
    pg.wait_for_timeout(150)
    stato = pg.evaluate("""() => ({inerte: document.getElementById('contenuto').inert,
        classe: document.documentElement.classList.contains('con-busta'),
        fuoco: document.activeElement && document.activeElement.id,
        barra: document.querySelector('meta[name=theme-color]').content,
        tasto: document.getElementById('tocca').textContent})""")
    prova(stato["inerte"] and stato["classe"], "busta: contenuto bloccato e pagina ferma finche' e' chiusa", stato)
    prova(stato["fuoco"] == "busta", "busta: il fuoco della tastiera e' sulla busta, senza anello visibile", stato["fuoco"])
    prova(stato["barra"] == "#5a1022", "busta: barra del browser bordeaux", stato["barra"])
    prova(stato["tasto"] == "Tocca il sigillo per aprire", "busta: testo per il telefono", stato["tasto"])
    pg.keyboard.press("Tab")
    prova(pg.evaluate("document.activeElement.id") == "sigillo", "busta: Tab porta al sigillo")
    pg.focus("#busta")
    pg.keyboard.press("Enter")
    pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    pg.wait_for_timeout(400)
    stato = pg.evaluate("""() => ({inerte: document.getElementById('contenuto').inert,
        classe: document.documentElement.classList.contains('con-busta'),
        rivela: document.documentElement.classList.contains('rivela'),
        fuoco: document.activeElement && document.activeElement.id,
        barra: document.querySelector('meta[name=theme-color]').content,
        memoria: localStorage.getItem('ij-busta-aperta'), y: scrollY})""")
    prova(not stato["inerte"] and not stato["classe"] and stato["rivela"], "busta: Invio la apre e l'invito appare", stato)
    prova(stato["fuoco"] == "titoloInvito", "busta: dopo l'apertura il fuoco va sui nomi", stato["fuoco"])
    prova(stato["barra"] == "#f3ece3", "busta: barra del browser color avorio dopo l'apertura", stato["barra"])
    prova(stato["memoria"] == "1" and stato["y"] == 0, "busta: ricorda l'apertura e riparte dall'alto", stato)
    pg.reload()
    pg.wait_for_timeout(300)
    prova(pg.is_hidden("#busta"), "busta: alla seconda visita non ricompare")
    pg.wait_for_timeout(300)
    prova(pg.evaluate("document.documentElement.classList.contains('rivela')"), "busta: alla seconda visita l'invito appare comunque")
    pg.click("#rivediBusta")
    prova(pg.is_visible("#busta"), "busta: «Rivedi la busta» la mostra di nuovo")
    pg.keyboard.press("Escape")
    pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    prova(True, "busta: Esc la apre")
    pg.click("#rivediBusta")
    pg.click("#tocca")
    pg.wait_for_selector("#busta", state="hidden", timeout=6000)
    prova(True, "busta: anche il tasto «Tocca il sigillo» la apre")
    prova(not s.errori, "busta: console senza errori", s.errori[:3])
    s.chiudi()
    s = Sessione(browser, viewport={"width": 1366, "height": 900})
    pg = s.pagina(url)
    prova(pg.text_content("#tocca") == "Clicca sul sigillo per aprire", "busta: testo per il computer con il mouse")
    s.chiudi()


def prova_movimento_ridotto(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    pg = s.pagina(url)
    pg.click("#sigillo")
    pg.wait_for_timeout(600)
    prova(pg.is_hidden("#busta"), "movimento ridotto: la busta si apre subito, senza animazione")
    st = pg.evaluate("""() => ({clip: getComputedStyle(document.querySelector('.arco-salici')).clipPath,
        op: getComputedStyle(document.querySelector('.nomi')).opacity,
        anim: getComputedStyle(document.querySelector('.nomi .nome')).animationName})""")
    prova(st["clip"] == "none" and st["op"] == "1" and st["anim"] == "none", "movimento ridotto: invito subito visibile, nessun luccichio", st)
    s.chiudi()


def prova_temi(browser, url):
    def colori(pg):
        return pg.evaluate("""() => ({fondo: getComputedStyle(document.body).backgroundColor,
            carta: getComputedStyle(document.querySelector('.carta')).backgroundColor,
            chiusura: getComputedStyle(document.querySelector('.chiusura')).color,
            barra: document.querySelector('meta[name=theme-color]').content})""")
    s = Sessione(browser, viewport={"width": 390, "height": 844}, color_scheme="dark")
    pg = s.pagina(url)
    prova(pg.evaluate("getComputedStyle(document.getElementById('busta')).backgroundImage").startswith("radial-gradient"),
          "tema scuro: la busta resta bordeaux")
    apri_busta(pg, 300)
    c = colori(pg)
    prova(c["fondo"] == "rgb(38, 16, 26)" and c["carta"] == "rgb(255, 255, 255)" and c["chiusura"] == "rgb(234, 217, 207)",
          "tema scuro: fondo bordeaux scurissimo, cartoncini bianchi, testi chiari", c)
    prova(c["barra"] == "#1b0910", "tema scuro: barra del browser scura", c["barra"])
    pg.evaluate("document.documentElement.dataset.theme = 'light'")
    prova(colori(pg)["fondo"] == "rgb(233, 223, 210)", "tema: data-theme=light vince sul sistema scuro")
    s.chiudi()
    s = Sessione(browser, viewport={"width": 390, "height": 844}, color_scheme="light")
    pg = s.pagina(url)
    apri_busta(pg, 300)
    prova(colori(pg)["fondo"] == "rgb(233, 223, 210)", "tema chiaro: fondo avorio")
    pg.evaluate("document.documentElement.dataset.theme = 'dark'")
    prova(colori(pg)["fondo"] == "rgb(38, 16, 26)", "tema: data-theme=dark vince sul sistema chiaro")
    s.chiudi()


# ------------------------------------------------------------------ 4. invitati dal link

CASI_OSPITE = [
    ("cari-mario-e-lucia", "Cari Mario e Lucia,", "per Mario e Lucia", False, "Mario e Lucia", "2"),
    ("caro-marco", "Caro Marco,", "per Marco", True, "Marco", "1"),
    ("cara-zia-anna", "Cara zia Anna,", "per zia Anna", True, "Zia Anna", "1"),
    ("cara-famiglia-rossi", "Cara famiglia Rossi,", "per la famiglia Rossi", False, "Famiglia Rossi", "2"),
    ("famiglia-rossi", "Famiglia Rossi,", "per la famiglia Rossi", False, "Famiglia Rossi", "2"),
    ("care-anna-e-giulia-de-santis", "Care Anna e Giulia de Santis,", "per Anna e Giulia de Santis", False, "Anna e Giulia de Santis", "2"),
    ("marco", "Marco,", "per Marco", True, "Marco", "1"),
    ("mario-e-lucia", "Mario e Lucia,", "per Mario e Lucia", False, "Mario e Lucia", "2"),
    ("x-" + hexx("Cara zia Nicolò"), "Cara zia Nicolò,", "per zia Nicolò", True, "Zia Nicolò", "1"),
    ("x-" + hexx("Cari Nicolò e Zoë"), "Cari Nicolò e Zoë,", "per Nicolò e Zoë", False, "Nicolò e Zoë", "2"),
    ("Care-Anna-e-Giulia-De-Santis", "Care Anna e Giulia De Santis,", "per Anna e Giulia De Santis", False, "Anna e Giulia De Santis", "2"),
    ("x-" + hexx("<img src=x onerror=alert(1)>"), "<img src=x onerror=alert(1)>,", "per <img src=x onerror=alert(1)>", True,
     "<img src=x onerror=alert(1)>", "1"),
]
CASI_IGNORATI = ["giornata", "conferma", "%E0%A4", "a" * 100, "cari-", "x-zz", "x-" + hexx("Caro") + "f"]


def prova_ospiti(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    for h, saluto, per, sing, nome, adulti in CASI_OSPITE:
        pg = s.pagina(url + "#" + h, attendi_font=False)
        r = pg.evaluate("""() => ({saluto: document.getElementById('saluto').hidden ? null : document.getElementById('saluto').textContent,
            per: document.getElementById('bustaPer').hidden ? null : document.getElementById('bustaPer').textContent,
            numeri: Array.from(document.querySelectorAll('[data-num]')).filter(e => !e.hidden).map(e => e.dataset.num),
            nome: document.getElementById('fNome').value, adulti: document.getElementById('fAdulti').value,
            immagini: document.querySelectorAll('#saluto *, #bustaPer *').length})""")
        atteso_num = {"s"} if sing else {"p"}
        bene = (r["saluto"] == saluto and r["per"] == per and set(r["numeri"]) == atteso_num and r["nome"] == nome
                and r["adulti"] == adulti and r["immagini"] == 0)
        prova(bene, f"link personale #{h[:28]}: «{saluto}» {'singolare' if sing else 'plurale'}", r)
        pg.close()
    for h in CASI_IGNORATI:
        pg = s.pagina(url + "#" + h, attendi_font=False)
        r = pg.evaluate("[document.getElementById('saluto').hidden, document.getElementById('bustaPer').hidden, document.getElementById('fNome').value]")
        prova(r == [True, True, ""], f"link non valido o riservato ignorato: #{h[:24]}", r)
        pg.close()
    prova(not s.errori, "link personali: console senza errori", s.errori[:3])
    s.chiudi()


# ------------------------------------------------------------------ 5. conferma via WhatsApp

def testo_wa(href):
    u = urllib.parse.urlparse(href)
    return u.netloc + u.path, urllib.parse.parse_qs(u.query).get("text", [""])[0]


def prova_conferma(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = s.pagina(url)
    apri_busta(pg, 300)
    dest, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
    dest2, _ = testo_wa(pg.get_attribute("#waJessica", "href"))
    prova(dest == "wa.me/393289667303" and dest2 == "wa.me/393483241927", "conferma: i tasti scrivono a Ivan e a Jessica", (dest, dest2))
    prova("Presenza: sì, con gioia" in testo and "Adulti: 1" in testo and "Bambini: 0" in testo
          and "Allergie o intolleranze: nessuna" in testo, "conferma: messaggio predefinito completo", testo)
    pg.click("#waIvan")
    pg.wait_for_timeout(300)
    st = pg.evaluate("""() => ({err: !document.getElementById('errNome').hidden,
        inv: document.getElementById('fNome').getAttribute('aria-invalid'), fuoco: document.activeElement.id})""")
    prova(not s.finestre and st["err"] and st["inv"] == "true" and st["fuoco"] == "fNome",
          "conferma: senza nome non parte e chiede il nome", (len(s.finestre), st))
    pg.fill("#fNome", "Mario Rossi")
    prova(pg.is_hidden("#errNome") and pg.get_attribute("#fNome", "aria-invalid") is None, "conferma: scrivendo il nome l'avviso sparisce")
    pg.click('[data-campo="fAdulti"][data-passo="1"]')
    pg.click('[data-campo="fAdulti"][data-passo="1"]')
    pg.click('[data-campo="fBambini"][data-passo="1"]')
    pg.click('[data-campo="fBambini"][data-passo="-1"]')
    pg.click('[data-campo="fBambini"][data-passo="-1"]')
    pg.click('[data-campo="fBambini"][data-passo="1"]')
    pg.fill("#fAllergie", "lattosio")
    pg.fill("#fMsg", "Evviva gli sposi! 🎉 & auguri")
    _, testo = testo_wa(pg.get_attribute("#waJessica", "href"))
    prova("Nome: Mario Rossi" in testo and "Adulti: 3" in testo and "Bambini: 1" in testo
          and "Allergie o intolleranze: lattosio" in testo and testo.endswith("Evviva gli sposi! 🎉 & auguri"),
          "conferma: contatori, allergie e pensiero finiscono nel messaggio (anche emoji e &)", testo)
    pg.fill("#fAdulti", "57")
    _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
    prova("Adulti: 20" in testo, "conferma: i numeri restano tra 0 e 20", testo)
    pg.fill("#fAdulti", "-3")
    _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
    prova("Adulti: 0" in testo, "conferma: un numero negativo vale 0", testo)
    pg.fill("#fAdulti", "")
    _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
    prova("Adulti: 0" in testo, "conferma: un campo vuoto vale 0", testo)
    pg.click('[data-campo="fAdulti"][data-passo="1"]')
    pg.click('[data-campo="fAdulti"][data-passo="1"]')
    pg.click(".pillola:has(input[value=no])")
    _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
    prova(pg.is_hidden("#sePresente") and "Presenza: purtroppo no" in testo and "Adulti" not in testo,
          "conferma: «Purtroppo no» nasconde i contatori e lo scrive nel messaggio", testo)
    pg.click(".pillola:has(input[value=si])")
    prova(pg.is_visible("#sePresente"), "conferma: tornando a «Sì» i contatori ricompaiono")
    with pg.expect_popup() as info:
        pg.click("#waIvan")
    prova(info.value is not None, "conferma: con il nome il tasto apre WhatsApp")
    prova(pg.get_attribute("#waIvan", "target") == "_blank" and "noopener" in pg.get_attribute("#waIvan", "rel"),
          "conferma: WhatsApp si apre fuori dalla pagina")
    s.chiudi()


# ------------------------------------------------------------------ 6. calendario

def controlla_ics(percorso, sede):
    dati = open(percorso, "rb").read()
    nome = os.path.basename(percorso)
    righe = dati.split(b"\r\n")
    prova(b"\n" not in dati.replace(b"\r\n", b""), f"{nome}: solo fine riga CRLF")
    prova(all(len(r) <= 75 for r in righe), f"{nome}: righe ripiegate entro 75 byte", max(len(r) for r in righe))
    cal = icalendar.Calendar.from_ical(dati)
    ev = [c for c in cal.walk() if c.name == "VEVENT"]
    prova(len(ev) == 1, f"{nome}: un solo evento")
    ev = ev[0]
    roma = ZoneInfo("Europe/Rome")
    inizio = ev.decoded("DTSTART").astimezone(roma)
    fine = ev.decoded("DTEND").astimezone(roma)
    prova(inizio == dt.datetime(2027, 6, 26, 11, 0, tzinfo=roma) and fine == dt.datetime(2027, 6, 26, 23, 0, tzinfo=roma),
          f"{nome}: sabato 26 giugno 2027 dalle 11:00 alle 23:00 ora italiana", (inizio, fine))
    luogo = str(ev.get("LOCATION"))
    atteso = "Palazzo comunale di Capannori" if sede == "comune" else "Parco Pandora"
    prova(luogo.startswith(atteso), f"{nome}: luogo «{atteso}»", luogo)
    prova(str(ev.get("SUMMARY")) == "Matrimonio di Ivan & Jessica", f"{nome}: titolo dell'evento")
    allarmi = [str(a.get("TRIGGER").to_ical(), "ascii") for a in ev.walk("VALARM")]
    prova(sorted(allarmi) == ["-P1D", "-PT2H"], f"{nome}: promemoria il giorno prima e 2 ore prima", allarmi)
    prova(str(ev.get("UID")) == "matrimonio-ivan-jessica-20270626@invito" and int(ev.get("SEQUENCE")) == (1 if sede == "comune" else 0),
          f"{nome}: stesso UID, numero di revisione {'1' if sede == 'comune' else '0'}")
    prova("Ivan 328 966 7303" in str(ev.get("DESCRIPTION")), f"{nome}: descrizione con i numeri per le conferme")


def prova_calendario(browser, url, cartella):
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    pg = s.pagina(url, attendi_font=False)
    g = pg.get_attribute("#calGoogle", "href")
    o = pg.get_attribute("#calOutlook", "href")
    a = pg.get_attribute("#calApple", "href")
    qs = urllib.parse.parse_qs(urllib.parse.urlparse(g).query)
    prova(qs.get("dates") == ["20270626T110000/20270626T230000"] and qs.get("ctz") == ["Europe/Rome"]
          and qs.get("text") == ["Matrimonio di Ivan & Jessica"] and qs.get("location", [""])[0].startswith("Parco Pandora"),
          "Google Calendar: data, ora, titolo e luogo corretti", qs)
    qo = urllib.parse.parse_qs(urllib.parse.urlparse(o).query)
    prova(qo.get("startdt") == ["2027-06-26T09:00:00Z"] and qo.get("enddt") == ["2027-06-26T21:00:00Z"]
          and qo.get("location", [""])[0].startswith("Parco Pandora"), "Outlook: data, ora e luogo corretti", qo)
    prova(a == C.NOME_ICS and os.path.exists(os.path.join(cartella, C.NOME_ICS)), "iPhone: il file .ics e' accanto alla pagina", a)
    prova(pg.is_hidden("#notaCal"), "calendario: nessuna nota per iPhone fuori da una cornice")
    s.chiudi()
    controlla_ics(os.path.join(cartella, C.NOME_ICS), "parco")
    if os.path.exists(os.path.join(cartella, C.NOME_ICS_COMUNE)):
        controlla_ics(os.path.join(cartella, C.NOME_ICS_COMUNE), "comune")


# ------------------------------------------------------------------ 7. mappe

def prova_mappe(p, browser, url):
    for nome, opz, attesa in (("iPhone 13", p.devices["iPhone 13"], "https://maps.apple.com/?daddr="),
                              ("Pixel 5", p.devices["Pixel 5"], "https://www.google.com/maps/dir/?api=1"),
                              ("computer", {"viewport": {"width": 1366, "height": 900}}, "https://www.google.com/maps/dir/?api=1")):
        opz = {k: v for k, v in opz.items() if k != "default_browser_type"}
        s = Sessione(browser, **opz)
        pg = s.pagina(url, attendi_font=False)
        hrefs = pg.eval_on_selector_all(".mappe .btn.primario", "els => els.map(a => a.href)")
        prova(len(hrefs) == 3 and all(h.startswith(attesa) for h in hrefs), f"mappe su {nome}: «Portami lì» apre {attesa.split('/')[2]}", hrefs)
        s.chiudi()
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    pg = s.pagina(url, attendi_font=False)
    sec = pg.eval_on_selector_all(".altre-mappe a", "els => els.map(a => [a.textContent, a.href, a.target, a.rel])")
    prova(len(sec) == 9 and all(t == "_blank" and "noopener" in r for _, _, t, r in sec), "mappe: 9 collegamenti alternativi che si aprono fuori")
    for chiave in ("parco", "comune", "bardotto"):
        l = C.LUOGHI[chiave]
        waze = f"https://waze.com/ul?ll={l['lat']}%2C{l['lng']}&navigate=yes"
        prova(any(h == waze for _, h, _, _ in sec), f"mappe: Waze porta alle coordinate di {chiave}")
    s.chiudi()


# ------------------------------------------------------------------ 8. piano B

def controlla_piano_b(pg, etichetta):
    st = pg.evaluate("""() => {
      const vis = s => Array.from(document.querySelectorAll(s)).filter(e => e.getClientRects().length).length;
      return {avviso: vis('.avviso'), luogoC: vis('.luogo[data-sede=comune]'), luogoP: vis('.luogo[data-sede=parco]'),
        pioggia: vis('.nota-pioggia'), mappeC: vis('.mappe[data-sede=comune]'), mappeP: vis('.mappe[data-sede=parco]'),
        tragitto: Array.from(document.querySelectorAll('.tragitto span')).filter(e => e.getClientRects().length).map(e => e.textContent).join(''),
        info: Array.from(document.querySelectorAll('.info li')).filter(e => e.getClientRects().length).map(e => e.innerText).join(' | '),
        ics: document.getElementById('calApple').getAttribute('href'),
        g: document.getElementById('calGoogle').href, o: document.getElementById('calOutlook').href};
    }""")
    prova(st["avviso"] == 1 and st["luogoC"] == 1 and st["luogoP"] == 0 and st["pioggia"] == 0 and st["mappeC"] == 1 and st["mappeP"] == 0,
          f"piano B ({etichetta}): avviso, luogo e mappe del Palazzo comunale; parco nascosto", st)
    prova(st["tragitto"].startswith("Circa 18 km"), f"piano B ({etichetta}): tragitto dal Comune", st["tragitto"])
    prova("all’aperto" not in st["info"] and "sole" not in st["info"].lower() and "Sui prati" in st["info"],
          f"piano B ({etichetta}): niente «rito all’aperto» né consigli sul sole, resta quello sui prati del Bardotto", st["info"])
    prova(st["ics"] == C.NOME_ICS_COMUNE and "Palazzo%20comunale" in st["g"] and "Palazzo%20comunale" in st["o"],
          f"piano B ({etichetta}): calendario con il Palazzo comunale", st)


def prova_piano_b(browser, url, percorso, template):
    tmp = tempfile.mkdtemp(prefix="pianob_")
    costruito = build_invito.costruisci("comune", sede="comune", out=tmp, template=template)
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    pg = s.pagina(pathlib.Path(costruito).as_uri(), attendi_font=False)
    controlla_piano_b(pg, "costruito con --sede comune")
    # come farebbero gli sposi a giugno: cambiano solo la riga sedeRito nel file pubblicato
    t = open(percorso, encoding="utf-8").read()
    t = C.rep(t, "sedeRito: 'parco'", "sedeRito: 'comune'", "una riga")
    cart = os.path.join(tmp, "una_riga")
    C.scrivi(os.path.join(cart, "index.html"), t)
    pg = s.pagina(pathlib.Path(os.path.join(cart, "index.html")).as_uri(), attendi_font=False)
    controlla_piano_b(pg, "cambiando una sola riga")
    prova(not s.errori, "piano B: console senza errori", s.errori[:3])
    s.chiudi()


# ------------------------------------------------------------------ 9. generatore di link

ELENCO = ("Cari Mario e Lucia\nCara zia Anna\nCaro Marco\nfamiglia Rossi\nNicolò\nAnna e Luca\n\n  Care   Giulia e Sara  \n"
          "Care Anna e Giulia De Santis\nCarissimi zii\nCari famiglia Bianchi\nCara Anna e Marco\nCari mario e lucia\nGentile signora Rossi\n"
          "Cari Nicolò e Zoë")
ATTESI = [("cari-mario-e-lucia", "Cari Mario e Lucia", False), ("cara-zia-anna", "Cara zia Anna", True),
          ("caro-marco", "Caro Marco", True), ("cara-famiglia-rossi", "Cara famiglia Rossi", False),
          ("x-" + hexx("Nicolò"), "Nicolò", True), ("cari-anna-e-luca", "Cari Anna e Luca", False),
          ("care-giulia-e-sara", "Care Giulia e Sara", False),
          ("Care-Anna-e-Giulia-De-Santis", "Care Anna e Giulia De Santis", False),
          ("carissimi-zii", "Carissimi zii", False), ("cara-famiglia-bianchi", "Cara famiglia Bianchi", False),
          ("cara-anna-e-marco", "Cara Anna e Marco", False), ("Cari-mario-e-lucia", "Cari mario e lucia", False),
          ("Gentile-signora-Rossi", "Gentile signora Rossi", True), ("x-" + hexx("Cari Nicolò e Zoë"), "Cari Nicolò e Zoë", False)]
CON_AVVISO = {"Cara Anna e Marco": "singolare", "Cari mario e lucia": "maiuscole"}


def prova_generatore(browser, url, nome="generatore", con_hash=True, andata_ritorno=True, ufficiale=""):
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


MESI_IT = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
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


def prova_busta_per_nome(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    pg = s.pagina(url, attendi_font=False)
    apri_busta(pg, 200)
    q = s.pagina(url + "#caro-marco", attendi_font=False)
    q.wait_for_timeout(200)
    prova(q.is_visible("#busta") and q.text_content("#bustaPer") == "per Marco",
          "busta per nome: un link personale nuovo mostra la busta anche se l'invito era gia' stato aperto")
    apri_busta(q, 200)
    q.close()
    q = s.pagina(url + "#caro-marco", attendi_font=False)
    q.wait_for_timeout(200)
    prova(q.is_hidden("#busta"), "busta per nome: riaprendo lo stesso link la busta non ricompare")
    q.close()
    q = s.pagina(url + "#cari-mario-e-lucia", attendi_font=False)
    q.wait_for_timeout(200)
    prova(q.is_visible("#busta") and q.text_content("#bustaPer") == "per Mario e Lucia", "busta per nome: un altro nome la mostra di nuovo")
    q.close()
    q = s.pagina(url, attendi_font=False)
    q.wait_for_timeout(200)
    prova(q.is_hidden("#busta"), "busta per nome: l'invito senza nome resta gia' aperto")
    prova(not s.errori, "busta per nome: console senza errori", s.errori[:3])
    s.chiudi()


def prova_pagina_generatore(browser, percorso):
    url = pathlib.Path(percorso).as_uri()
    m = re.search(r"urlInvito: '([^']*)'", open(percorso, encoding="utf-8").read())
    prova_generatore(browser, url, "pagina «Crea i link»", con_hash=False, andata_ritorno=False, ufficiale=m.group(1) if m else "")
    for w in (320, 390, 1366):
        mobile = w < 768
        s = Sessione(browser, viewport={"width": w, "height": 844 if mobile else 900}, is_mobile=mobile, has_touch=mobile)
        pg = s.pagina(url)
        pg.fill("#gNomi", "Cari Mario e Lucia\nCara famiglia Bianchi De Santis Torrigiani\nNicolò")
        pg.click("#gCrea")
        trab = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        prova(trab <= 0, f"pagina «Crea i link» a {w}px: nessuno scorrimento orizzontale", trab)
        s.chiudi()
    tmp = tempfile.mkdtemp(prefix="cornice_gen_")
    guscio = os.path.join(tmp, "guscio.html")
    with open(guscio, "w", encoding="utf-8") as fh:
        fh.write(f'<!DOCTYPE html><html><body style="margin:0"><iframe src="{url}" sandbox="allow-scripts allow-popups allow-forms" '
                 'style="border:0;width:390px;height:844px"></iframe></body></html>')
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    pg = s.pagina(pathlib.Path(guscio).as_uri(), attendi_font=False)
    pg.wait_for_timeout(500)
    fr = pg.frames[1]
    fr.wait_for_selector("#crea", state="visible", timeout=4000)
    fr.fill("#gNomi", "Caro Marco")
    fr.click("#gCrea")
    fr.click("#gLista .g-prova")
    fr.wait_for_selector("#busta", state="visible", timeout=4000)
    fr.click("#sigillo")
    fr.wait_for_selector("#busta", state="hidden", timeout=6000)
    prova(fr.text_content("#saluto") == "Caro Marco," and not s.errori,
          "pagina «Crea i link» dentro la cornice di Claude: anteprima senza errori", s.errori[:3])
    s.chiudi()


def prova_testi(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    for h in ("", "#cari-mario-e-lucia", "#caro-marco", "#cara-famiglia-rossi", "#crea"):
        pg = s.pagina(url + h, attendi_font=False)
        r = pg.evaluate("""() => ({testo: document.body.innerText,
            etichette: Array.from(document.querySelectorAll('[aria-label],[placeholder]')).map(e => (e.getAttribute('aria-label') || '') + (e.getAttribute('placeholder') || '')).join(' '),
            mappe: Array.from(document.querySelectorAll('.altre-mappe')).filter(e => e.getClientRects().length).map(e => e.textContent.trim().slice(0, 11)),
            adulti: document.querySelector('label[for=fAdulti]').innerText.replace(/\\s+/g, ' ').trim()})""")
        dritti = [m for m in re.findall(r".{0,12}'.{0,12}", r["testo"] + " " + r["etichette"])]
        prova(not dritti, f"testi {h or '(senza nome)'}: apostrofi tipografici ovunque", dritti[:3])
        prova(all(m == "Oppure con " for m in r["mappe"]) and r["mappe"], f"testi {h or '(senza nome)'}: «Oppure con Google Maps…»", r["mappe"])
        prova(r["adulti"] == "Adulti in tutto", f"testi {h or '(senza nome)'}: etichetta «Adulti in tutto»", r["adulti"])
        for vietata in ("Il sole di giugno", "basta premere invia", "Apri con", "un’unica strada"):
            prova(vietata not in r["testo"], f"testi {h or '(senza nome)'}: niente «{vietata}»")
        prova("I rami del salice, intrecciandosi, si fanno riparo: così le nostre vite, unite, sono diventate casa." in re.sub(r"\s+", " ", r["testo"]),
              f"testi {h or '(senza nome)'}: frase d'apertura nuova")
        pg.close()
    s.chiudi()


def prova_altri_adulti(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    for h, base in (("#caro-marco", 1), ("#cari-mario-e-lucia", 2), ("", 1)):
        pg = s.pagina(url + h, attendi_font=False)
        if pg.is_visible("#busta"):
            apri_busta(pg, 300)
        prova(pg.is_hidden("#campoAltri") and pg.input_value("#fAdulti") == str(base),
              f"altri adulti {h or '(senza nome)'}: campo nascosto con {base} adulti")
        pg.click('[data-campo="fAdulti"][data-passo="1"]')
        prova(pg.is_visible("#campoAltri"), f"altri adulti {h or '(senza nome)'}: con un adulto in più compare «Nomi degli altri adulti»")
        if not pg.input_value("#fNome"):
            pg.fill("#fNome", "Mario Rossi")
        pg.fill("#fAltri", "Laura Bianchi")
        _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
        prova(f"Adulti: {base + 1}" in testo and "Altri adulti: Laura Bianchi" in testo,
              f"altri adulti {h or '(senza nome)'}: i nomi finiscono nel messaggio", testo)
        pg.click('[data-campo="fAdulti"][data-passo="-1"]')
        _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
        prova(pg.is_hidden("#campoAltri") and "Altri adulti" not in testo,
              f"altri adulti {h or '(senza nome)'}: tornando a {base} il campo sparisce e non entra nel messaggio", testo)
        pg.click('[data-campo="fAdulti"][data-passo="1"]')
        pg.click(".pillola:has(input[value=no])")
        _, testo = testo_wa(pg.get_attribute("#waIvan", "href"))
        prova(pg.is_hidden("#campoAltri") and "Altri adulti" not in testo, f"altri adulti {h or '(senza nome)'}: con «Purtroppo no» non compare", testo)
        pg.close()
    prova(not s.errori, "altri adulti: console senza errori", s.errori[:3])
    s.chiudi()


def prova_anteprima_link(percorso):
    testo = open(percorso, encoding="utf-8").read()
    m = re.search(r"urlInvito: '([^']*)'", testo)
    url = m.group(1) if m else ""
    if not url:
        prova('property="og:url"' not in testo, "anteprima del link: senza indirizzo niente og:url")
        return
    og_img = re.search(r'<meta property="og:image" content="([^"]+)"', testo).group(1)
    og_url = re.search(r'<meta property="og:url" content="([^"]+)"', testo).group(1)
    prova(og_img == url + "anteprima-link.png" and og_url == url, "anteprima del link: og:image e og:url con l'indirizzo del sito", (og_img, og_url))
    ics = open(os.path.join(os.path.dirname(percorso), C.NOME_ICS), "rb").read().decode()
    prova(("URL:" + url) in ics.replace("\r\n ", ""), "calendario: il file .ics contiene il link all'invito")


def prova_rimando(browser, percorso, ufficiale):
    url = pathlib.Path(percorso).as_uri()
    for w in (320, 390, 1366):
        mobile = w < 768
        s = Sessione(browser, viewport={"width": w, "height": 700 if mobile else 900}, is_mobile=mobile, has_touch=mobile)
        pg = s.pagina(url)
        st = pg.evaluate("""() => ({href: document.getElementById('apri').href, testo: document.body.innerText,
            trab: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            font: Array.from(document.fonts).filter(f => f.status === 'loaded').length,
            righe: (() => { const h = document.querySelector('.nomi'); return Math.round(h.clientHeight / (parseFloat(getComputedStyle(h).fontSize) * 1.25)); })()})""")
        prova(st["href"] == ufficiale and st["trab"] <= 0 and st["font"] >= 2 and "Apri l’invito" in st["testo"],
              f"rimando a {w}px: tasto verso il sito ufficiale, niente scorrimento, caratteri caricati", st)
        prova(st["righe"] == 1, f"rimando a {w}px: «Ivan & Jessica» su una sola riga", st["righe"])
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


# ------------------------------------------------------------------ 10. dentro una cornice (come l'anteprima di Claude)

def prova_cornice(browser, percorso):
    tmp = tempfile.mkdtemp(prefix="cornice_")
    for sandbox in ("allow-scripts allow-popups allow-forms", "allow-scripts allow-popups allow-forms allow-same-origin"):
        guscio = os.path.join(tmp, f"guscio_{len(sandbox)}.html")
        with open(guscio, "w", encoding="utf-8") as fh:
            fh.write(f'<!DOCTYPE html><html><body style="margin:0"><iframe src="{pathlib.Path(percorso).as_uri()}" '
                     f'sandbox="{sandbox}" style="border:0;width:390px;height:844px"></iframe></body></html>')
        s = Sessione(browser, viewport={"width": 390, "height": 844})
        pg = s.pagina(pathlib.Path(guscio).as_uri(), attendi_font=False)
        pg.wait_for_timeout(500)
        fr = pg.frames[1]
        fr.wait_for_selector("#busta", state="visible", timeout=4000)
        fr.click("#sigillo")
        fr.wait_for_selector("#busta", state="hidden", timeout=6000)
        nota = fr.is_visible("#notaCal") and fr.is_hidden("#calApple")
        tipo = "senza" if "same-origin" not in sandbox else "con"
        prova(nota, f"cornice ({tipo} stessa origine): tasto .ics nascosto e nota per Google Calendar")
        prova(not s.errori, f"cornice ({tipo} stessa origine): nessun errore anche senza memoria del browser", s.errori[:3])
        s.chiudi()


# ------------------------------------------------------------------ 11. stampa e accessibilita'

def contrasto(a, b):
    def lum(h):
        h = h.lstrip("#")
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    l1, l2 = sorted((lum(a), lum(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def prova_accessibilita(browser, url):
    s = Sessione(browser, viewport={"width": 390, "height": 844})
    pg = s.pagina(url, attendi_font=False)
    r = pg.evaluate("""() => ({
      tasti: Array.from(document.querySelectorAll('button, a[href]')).filter(b => !(b.textContent.trim() || b.getAttribute('aria-label'))).length,
      campi: Array.from(document.querySelectorAll('input:not([type=radio]), textarea')).filter(i => !i.labels.length && !i.getAttribute('aria-label')).map(i => i.id),
      nascosti: Array.from(document.querySelectorAll('[aria-hidden=true] a, [aria-hidden=true] button, [aria-hidden=true] input')).length,
      titoli: Array.from(document.querySelectorAll('h1, h2')).map(h => h.tagName)[0]})""")
    prova(r["tasti"] == 0, "accessibilita': ogni tasto e collegamento ha un nome", r["tasti"])
    prova(not r["campi"], "accessibilita': ogni campo ha la sua etichetta", r["campi"])
    prova(r["nascosti"] == 0 and r["titoli"] == "H2", "accessibilita': niente di cliccabile nascosto ai lettori di schermo", r)
    pg.emulate_media(media="print")
    st = pg.evaluate("[getComputedStyle(document.getElementById('busta')).display, getComputedStyle(document.querySelector('.azioni')).display]")
    prova(st == ["none", "none"], "stampa: busta e tasti non vengono stampati", st)
    s.chiudi()
    coppie = [("testo tenue su carta", "#6f5f62", "#ffffff"), ("oro scuro su carta", "#8a6427", "#ffffff"),
              ("bordeaux su carta", "#6e1427", "#ffffff"), ("bianco su bordeaux (tasti)", "#ffffff", "#6e1427"),
              ("testo su fondo avorio", "#5b4a4d", "#e9dfd2"), ("testo chiaro su fondo scuro", "#ead9cf", "#26101a"),
              ("testo della busta", "#f3e3d1", "#7d1932"), ("data dorata della busta", "#e6d29b", "#7d1932"),
              ("bordeaux su rosa (nota pioggia)", "#6e1427", "#f8eef0"), ("testo su rosa", "#57474a", "#f8eef0")]
    for nome, a, b in coppie:
        c = contrasto(a, b)
        prova(c >= 4.5, f"contrasto {nome}: {c:.1f}:1 (minimo 4,5)", f"{c:.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--template", required=True)
    ap.add_argument("--report", default=None)
    ap.add_argument("--generatore", default=None, help="pagina «Crea i link personali» da provare")
    ap.add_argument("--rimando", default=None, help="pagina di rimando all'invito ufficiale")
    a = ap.parse_args()
    percorso = os.path.realpath(a.html)
    url = pathlib.Path(percorso).as_uri()
    def esegui(nome, funzione, *argomenti):
        try:
            funzione(*argomenti)
        except Exception as ex:  # una prova che si interrompe non deve fermare le altre
            prova(False, f"{nome}: prova interrotta", f"{type(ex).__name__}: {str(ex).splitlines()[0]}")

    esegui("file", prova_statica, percorso)
    esegui("anteprima del link", prova_anteprima_link, percorso)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        esegui("larghezze", prova_larghezze, browser, url)
        esegui("busta", prova_busta, browser, url)
        esegui("movimento ridotto", prova_movimento_ridotto, browser, url)
        esegui("temi", prova_temi, browser, url)
        esegui("link personali", prova_ospiti, browser, url)
        esegui("conferma", prova_conferma, browser, url)
        esegui("calendario", prova_calendario, browser, url, os.path.dirname(percorso))
        esegui("mappe", prova_mappe, p, browser, url)
        esegui("piano B", prova_piano_b, browser, url, percorso, os.path.realpath(a.template))
        ufficiale = (re.search(r"urlInvito: '([^']*)'", open(percorso, encoding="utf-8").read()) or [None, ""])[1]
        esegui("generatore", prova_generatore, browser, url, "generatore", True, True, ufficiale)
        if "gRiferisci" in open(percorso, encoding="utf-8").read():   # dalla v16
            esegui("inviti mandati", prova_mandati, browser, url + "#crea", "inviti mandati (sito)", ufficiale, False)
        if a.rimando:
            esegui("rimando", prova_rimando, browser, os.path.realpath(a.rimando), ufficiale)
        esegui("busta per nome", prova_busta_per_nome, browser, url)
        esegui("testi", prova_testi, browser, url)
        esegui("altri adulti", prova_altri_adulti, browser, url)
        if a.generatore:
            esegui("pagina del generatore", prova_pagina_generatore, browser, os.path.realpath(a.generatore))
            if "gRiferisci" in open(a.generatore, encoding="utf-8").read():
                esegui("inviti mandati (pagina)", prova_mandati, browser, pathlib.Path(os.path.realpath(a.generatore)).as_uri(),
                       "inviti mandati (pagina «Crea i link»)", ufficiale, True)
        esegui("cornice", prova_cornice, browser, percorso)
        esegui("accessibilita'", prova_accessibilita, browser, url)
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
