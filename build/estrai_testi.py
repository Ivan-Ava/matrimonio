"""Estrae tutte le scritte che un invitato puo' vedere, per la rilettura.

Uso: python3 -I estrai_testi.py <invito.html> <generatore.html> <export.html> <uscita.txt>
Per ogni modalita' (plurale, singolare, famiglia, piano B, generatore) elenca i testi visibili in ordine,
piu' etichette, segnaposto, aria-label, title, i messaggi WhatsApp e la risposta di conferma.
"""
import os
import pathlib
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")
from playwright.sync_api import sync_playwright  # noqa: E402

import comune as C  # noqa: E402

JS_TESTI = """() => {
  const out = [];
  const vis = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n, ultimo = null;
  while ((n = walker.nextNode())) {
    const t = n.textContent.replace(/\\s+/g, ' ').trim();
    if (!t) continue;
    const el = n.parentElement;
    if (!el || el.closest('script,style,svg')) continue;
    if (!vis(el)) continue;
    const blocco = el.closest('p,h1,h2,h3,li,button,a,label,legend,span,div');
    const chiave = blocco || el;
    if (chiave === ultimo) { out[out.length - 1] += ' ' + t; continue; }
    ultimo = chiave;
    out.push(t);
  }
  const attr = [];
  document.querySelectorAll('[aria-label],[placeholder],[title]').forEach(el => {
    for (const a of ['aria-label', 'placeholder', 'title']) if (el.getAttribute(a)) attr.push(a + ': ' + el.getAttribute(a));
  });
  return {testi: out, attributi: attr, titolo: document.title,
          meta: Array.from(document.querySelectorAll('meta[name=description],meta[property^=og]')).map(m => (m.name || m.getAttribute('property')) + ': ' + m.content)};
}"""


def apri(pg):
    if pg.is_visible("#busta"):
        pg.click("#sigillo")


def sezione(fh, titolo, dati):
    fh.write(f"\n===== {titolo} =====\n")
    for t in dati["testi"]:
        fh.write(t + "\n")
    fh.write("--- attributi ---\n")
    for a in sorted(set(dati["attributi"])):
        fh.write(a + "\n")


def main():
    invito, generatore, export, uscita = sys.argv[1:5]
    u = pathlib.Path(os.path.realpath(invito)).as_uri()
    with sync_playwright() as p, open(uscita, "w", encoding="utf-8") as fh:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", is_mobile=True, has_touch=True)
        for nome, h in (("PLURALE (senza nome)", ""), ("PLURALE con nome", "#cari-mario-e-lucia"), ("SINGOLARE", "#caro-marco"),
                        ("FAMIGLIA", "#cara-famiglia-rossi")):
            pg = ctx.new_page()
            pg.goto(u + h)
            busta = pg.evaluate(JS_TESTI)
            sezione(fh, nome + " — busta", busta)
            apri(pg)
            pg.wait_for_timeout(500)
            sezione(fh, nome + " — pagina", pg.evaluate(JS_TESTI))
            if nome.startswith("PLURALE (senza"):
                d = pg.evaluate(JS_TESTI)
                fh.write("--- titolo e meta ---\n" + d["titolo"] + "\n" + "\n".join(d["meta"]) + "\n")
            pg.fill("#fNome", "Mario Rossi")
            fh.write("--- risposta WhatsApp (sì) ---\n" + urllib.parse.parse_qs(urllib.parse.urlparse(pg.get_attribute("#waIvan", "href")).query)["text"][0] + "\n")
            pg.click(".pillola:has(input[value=no])")
            fh.write("--- risposta WhatsApp (no) ---\n" + urllib.parse.parse_qs(urllib.parse.urlparse(pg.get_attribute("#waIvan", "href")).query)["text"][0] + "\n")
            pg.close()
        # piano B: stessa pagina con una riga cambiata
        t = open(invito, encoding="utf-8").read().replace("sedeRito: 'parco'", "sedeRito: 'comune'")
        tmp = os.path.join(os.path.dirname(os.path.realpath(uscita)), "_pianob_tmp.html")
        open(tmp, "w", encoding="utf-8").write(t)
        pg = ctx.new_page()
        pg.goto(pathlib.Path(tmp).as_uri())
        apri(pg)
        pg.wait_for_timeout(500)
        sezione(fh, "PIANO B (sedeRito = comune)", pg.evaluate(JS_TESTI))
        pg.close()
        os.remove(tmp)
        # errore nome mancante
        pg = ctx.new_page()
        pg.goto(u)
        apri(pg)
        pg.wait_for_timeout(400)
        pg.click("#waIvan")
        fh.write("\n===== ERRORE NOME =====\n" + pg.text_content("#errNome") + "\n")
        pg.close()
        # generatore
        g = pathlib.Path(os.path.realpath(generatore)).as_uri()
        pg = ctx.new_page()
        pg.goto(g)
        sezione(fh, "GENERATORE (vuoto)", pg.evaluate(JS_TESTI))
        pg.fill("#gNomi", "Cari Mario e Lucia\nCara zia Anna\nfamiglia Rossi\nNicolò")
        pg.click("#gCrea")
        if pg.evaluate("document.getElementById('gUrl').readOnly"):
            fh.write("\n--- lista con indirizzo fisso (" + pg.input_value("#gUrl") + ") ---\n" + pg.inner_text("#gLista") + "\n")
        else:
            fh.write("\n--- lista senza indirizzo ---\n" + pg.inner_text("#gLista") + "\n")
            pg.fill("#gUrl", "https://ivan-ava.github.io/matrimonio/")
            pg.click("#gCrea")
            fh.write("\n--- lista con indirizzo ---\n" + pg.inner_text("#gLista") + "\n")
        for i, sel in enumerate(["#gLista li:nth-child(1) .g-azioni a", "#gLista li:nth-child(2) .g-azioni a"]):
            href = pg.get_attribute(sel, "href")
            fh.write(f"--- messaggio WhatsApp {i + 1} ---\n" + urllib.parse.parse_qs(urllib.parse.urlparse(href).query)["text"][0] + "\n")
        pg.close()
        # export (immagine, anteprima, PDF)
        e = pathlib.Path(os.path.realpath(export)).as_uri()
        pg = ctx.new_page()
        pg.goto(e)
        fh.write("\n===== IMMAGINE WHATSAPP =====\n" + pg.inner_text("#png") + "\n")
        fh.write("\n===== ANTEPRIMA LINK =====\n" + pg.inner_text("#og") + "\n")
        pg.emulate_media(media="print")
        fh.write("\n===== PDF =====\n" + pg.inner_text(".pdf") + "\n")
        pg.close()
        b.close()
        fh.write("\n===== CALENDARIO (descrizione, parco) =====\n" + C.descrizione_evento("https://ivan-ava.github.io/matrimonio/") + "\n")
        fh.write("\n===== CALENDARIO (descrizione, comune) =====\n" + C.descrizione_evento("https://ivan-ava.github.io/matrimonio/", "comune") + "\n")
    print("scritto", uscita)


if __name__ == "__main__":
    main()
