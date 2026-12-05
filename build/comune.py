"""Funzioni e dati condivisi dagli script di build, validazione, test ed export."""
import base64
import datetime as dt
import html
import os
import urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)


# ---------------------------------------------------------------- modifica con controllo di unicita'

def rep(testo, vecchio, nuovo, etichetta):
    """Sostituisce `vecchio` con `nuovo` solo se compare esattamente una volta."""
    n = testo.count(vecchio)
    if n != 1:
        raise SystemExit(f"[rep] {etichetta}: {n} occorrenze di {vecchio[:70]!r} (attesa 1)")
    return testo.replace(vecchio, nuovo)


def rep_n(testo, vecchio, nuovo, etichetta, attese):
    """Come rep, ma per segnaposto che devono comparire esattamente `attese` volte."""
    n = testo.count(vecchio)
    if n != attese:
        raise SystemExit(f"[rep_n] {etichetta}: {n} occorrenze di {vecchio[:70]!r} (attese {attese})")
    return testo.replace(vecchio, nuovo)


def grab(testo, inizio):
    """Estrae il blocco di graffe bilanciate che segue `inizio` (salta stringhe e commenti JS)."""
    i = testo.index(inizio)
    j = testo.index("{", i)
    prof = 0
    k = j
    stringa = None
    while k < len(testo):
        c = testo[k]
        if stringa:
            if c == "\\":
                k += 2
                continue
            if c == stringa:
                stringa = None
        else:
            if testo.startswith("//", k):
                k = testo.index("\n", k)
                continue
            if testo.startswith("/*", k):
                k = testo.index("*/", k) + 2
                continue
            if c in "'\"`":
                stringa = c
            elif c == "{":
                prof += 1
            elif c == "}":
                prof -= 1
                if prof == 0:
                    return testo[j:k + 1]
        k += 1
    raise SystemExit(f"[grab] graffa non chiusa dopo {inizio!r}")


# ---------------------------------------------------------------- dati dell'evento

TEL_IVAN = "393289667303"
TEL_JESSICA = "393483241927"
TEL_IVAN_VIS = "328 966 7303"
TEL_JESSICA_VIS = "348 324 1927"

LUOGHI = {
    "parco": {
        "nome": "Parco Pandora",
        "indirizzo": "Via Nuova 29, Segromigno in Monte, Capannori (LU)",
        "lat": 43.8800387, "lng": 10.5942133,
        "place_id": "ChIJeTCXHUOA1RIRVoRzvVFswwU",
    },
    "comune": {
        "nome": "Palazzo comunale di Capannori",
        "indirizzo": "Piazza Aldo Moro 1, Capannori (LU)",
        "lat": 43.8493275, "lng": 10.5751441,
        "place_id": "ChIJ7bAbAb6B1RIRhQuydyYYJ60",
    },
    "bardotto": {
        "nome": "Il Bardotto",
        "indirizzo": "Via delle Pinete, Nozzano, Lucca (LU)",
        "lat": 43.8369915, "lng": 10.4001079,
        "place_id": "ChIJ9-9EnQub1RIR646shIaWKIg",
    },
}

TITOLO_EVENTO = "Matrimonio di Ivan & Jessica"
INIZIO_UTC = "20270626T090000Z"   # sabato 26 giugno 2027, ore 11:00 (ora legale italiana, UTC+2)
FINE_UTC = "20270626T210000Z"     # ore 23:00
INIZIO_ROMA = "20270626T110000"   # stessi orari in ora italiana, per Google Calendar con ctz=Europe/Rome
FINE_ROMA = "20270626T230000"
INIZIO_ISO_UTC = "2027-06-26T09:00:00Z"
FINE_ISO_UTC = "2027-06-26T21:00:00Z"
NOME_ICS = "matrimonio-ivan-jessica.ics"


def q(s):
    return urllib.parse.quote(s, safe="")


def e(s):
    return html.escape(s, quote=True)


def etichetta(l):
    return f"{l['nome']}, {l['indirizzo']}"


def url_google_percorso(l):
    return ("https://www.google.com/maps/dir/?api=1"
            f"&destination={q(etichetta(l))}&destination_place_id={l['place_id']}&travelmode=driving")


def url_google_luogo(l):
    return ("https://www.google.com/maps/search/?api=1"
            f"&query={q(etichetta(l))}&query_place_id={l['place_id']}")


def url_apple_percorso(l):
    return f"https://maps.apple.com/?daddr={l['lat']},{l['lng']}&dirflg=d"


def url_apple_luogo(l):
    return f"https://maps.apple.com/?ll={l['lat']},{l['lng']}&q={q(l['nome'])}"


def url_waze(l):
    return f"https://waze.com/ul?ll={l['lat']}%2C{l['lng']}&navigate=yes"


NOME_ICS_COMUNE = "matrimonio-ivan-jessica-comune.ics"


def descrizione_evento(url_invito="", sede="parco"):
    if sede == "comune":
        righe = [
            "Per il maltempo il rito civile delle 11 si terrà nella sala del Palazzo comunale di Capannori, Piazza Aldo Moro 1.",
            "A seguire pranzo e festa al Bardotto, Via delle Pinete, Nozzano (Lucca).",
        ]
    else:
        righe = [
            "Rito civile alle 11 al Parco Pandora, Via Nuova 29, Segromigno in Monte (Capannori).",
            "A seguire pranzo e festa al Bardotto, Via delle Pinete, Nozzano (Lucca).",
            "Se piove, il rito si terrà nella sala del Palazzo comunale di Capannori, Piazza Aldo Moro 1.",
        ]
    righe.append(f"Conferme entro il 31 maggio: Ivan {TEL_IVAN_VIS}, Jessica {TEL_JESSICA_VIS}.")
    if url_invito:
        righe.append(f"Invito: {url_invito}")
    return "\n".join(righe)


def luogo_evento(sede="parco"):
    return etichetta(LUOGHI["comune" if sede == "comune" else "parco"])


def url_google_calendar(url_invito="", sede="parco"):
    return ("https://calendar.google.com/calendar/render?action=TEMPLATE"
            f"&text={q(TITOLO_EVENTO)}&dates={INIZIO_ROMA}%2F{FINE_ROMA}"
            f"&details={q(descrizione_evento(url_invito, sede))}&location={q(luogo_evento(sede))}"
            "&ctz=Europe%2FRome")


def url_outlook(url_invito="", sede="parco"):
    return ("https://outlook.live.com/calendar/0/deeplink/compose?path=%2Fcalendar%2Faction%2Fcompose&rru=addevent"
            f"&subject={q(TITOLO_EVENTO)}&startdt={q(INIZIO_ISO_UTC)}&enddt={q(FINE_ISO_UTC)}"
            f"&location={q(luogo_evento(sede))}&body={q(descrizione_evento(url_invito, sede))}")


# ---------------------------------------------------------------- file calendario (RFC 5545)

def _ics_testo(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _piega(riga):
    """Ripiega a 75 ottetti senza spezzare i caratteri UTF-8."""
    out, corrente, limite = [], b"", 75
    for ch in riga:
        b = ch.encode("utf-8")
        if len(corrente) + len(b) > limite:
            out.append(corrente)
            corrente, limite = b" " + b, 75
        else:
            corrente += b
    out.append(corrente)
    return b"\r\n".join(out)


def crea_ics(url_invito="", adesso=None, sede="parco"):
    adesso = adesso or dt.datetime.now(dt.timezone.utc)
    stamp = adesso.strftime("%Y%m%dT%H%M%SZ")
    comune = sede == "comune"
    p = LUOGHI["comune" if comune else "parco"]
    indirizzo_breve = "Piazza Aldo Moro 1, Capannori" if comune else "Via Nuova 29, Segromigno in Monte, Capannori"
    titolo_luogo = "Palazzo comunale di Capannori" if comune else "Parco Pandora"
    righe = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Ivan e Jessica//Invito di matrimonio//IT",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        "UID:matrimonio-ivan-jessica-20270626@invito",
        f"SEQUENCE:{1 if comune else 0}",
        f"DTSTAMP:{stamp}",
        f"DTSTART:{INIZIO_UTC}",
        f"DTEND:{FINE_UTC}",
        f"SUMMARY:{_ics_testo(TITOLO_EVENTO)}",
        f"LOCATION:{_ics_testo(luogo_evento(sede))}",
        f"GEO:{p['lat']};{p['lng']}",
        (f"X-APPLE-STRUCTURED-LOCATION;VALUE=URI;X-ADDRESS=\"{indirizzo_breve}\";"
         f"X-APPLE-RADIUS=120;X-TITLE=\"{titolo_luogo}\":geo:{p['lat']},{p['lng']}"),
        f"DESCRIPTION:{_ics_testo(descrizione_evento(url_invito, sede))}",
    ]
    if url_invito:
        righe.append(f"URL:{url_invito}")
    righe += [
        "STATUS:CONFIRMED",
        "TRANSP:OPAQUE",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{_ics_testo('Domani il matrimonio di Ivan & Jessica')}",
        "TRIGGER:-P1D",
        "END:VALARM",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{_ics_testo('Oggi alle 11 il matrimonio di Ivan & Jessica')}",
        "TRIGGER:-PT2H",
        "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return b"\r\n".join(_piega(r) for r in righe) + b"\r\n"


# ---------------------------------------------------------------- icone (tratto, colore del testo)

_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
        'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">')
ICONA_CAL = _SVG + '<rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M8.5 14.5h3"/></svg>'
ICONA_MSG = _SVG + '<path d="M20 11.4a8 8 0 0 1-11.7 7.1L4 20l1.5-4.1A8 8 0 1 1 20 11.4Z"/></svg>'
ICONA_PIN = _SVG + '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.4"/></svg>'


def blocco_mappe(chiave, sede=None):
    l = LUOGHI[chiave]
    attr = ""
    if sede:
        attr = f' data-sede="{sede}"' + (" hidden" if sede == "comune" else "")
    return (
        f'<div class="mappe"{attr}>'
        f'<a class="btn primario" href="{e(url_google_percorso(l))}" data-apple="{e(url_apple_percorso(l))}" '
        f'target="_blank" rel="noopener">{ICONA_PIN}Portami lì</a>'
        '<p class="altre-mappe">Oppure con '
        f'<a href="{e(url_google_luogo(l))}" target="_blank" rel="noopener">Google Maps</a> · '
        f'<a href="{e(url_apple_luogo(l))}" target="_blank" rel="noopener">Apple Maps</a> · '
        f'<a href="{e(url_waze(l))}" target="_blank" rel="noopener">Waze</a></p>'
        "</div>"
    )


def data_uri_svg(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def leggi(percorso):
    with open(percorso, encoding="utf-8") as fh:
        return fh.read()


def scrivi(percorso, contenuto, binario=False):
    if os.path.exists(percorso):
        raise SystemExit(f"[scrivi] {percorso} esiste gia': le versioni non si sovrascrivono")
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    if binario:
        with open(percorso, "wb") as fh:
            fh.write(contenuto)
    else:
        with open(percorso, "w", encoding="utf-8") as fh:
            fh.write(contenuto)
