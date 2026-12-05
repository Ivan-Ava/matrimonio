"""Validazione statica: struttura HTML (HTMLParser), id duplicati, link esterni, script con node --check.

Uso: python3 -I valida.py <file.html> [altri file...]
Esce con codice 1 se trova errori.
"""
import os
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

VUOTI = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# elementi SVG che possono chiudersi da soli (<path/>) o con tag di chiusura
SVG = {"svg", "path", "circle", "rect", "g", "defs", "lineargradient", "radialgradient", "stop", "filter",
       "fedropshadow", "text", "tspan", "line", "polygon", "polyline", "ellipse", "use", "clippath", "mask"}


class Controllo(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pila, self.errori, self.id, self.script = [], [], {}, []
        self.in_script = False
        self.link_esterni = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.id.setdefault(a["id"], 0)
            self.id[a["id"]] += 1
        if tag == "a" and a.get("target") == "_blank":
            self.link_esterni += 1
            if "noopener" not in (a.get("rel") or ""):
                self.errori.append(f"riga {self.getpos()[0]}: link target=_blank senza rel=noopener")
            href = a.get("href") or ""
            if not href.startswith(("https://", "http://")):
                self.errori.append(f"riga {self.getpos()[0]}: link esterno non https: {href[:60]}")
        if tag == "img" and not a.get("alt") and a.get("alt") != "":
            self.errori.append(f"riga {self.getpos()[0]}: img senza alt")
        if tag == "button" and not (a.get("type")):
            self.errori.append(f"riga {self.getpos()[0]}: button senza type")
        if tag in VUOTI:
            return
        self.pila.append((tag, self.getpos()[0]))
        if tag == "script":
            self.in_script = True
            self.script.append("")

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.id.setdefault(a["id"], 0)
            self.id[a["id"]] += 1
        if tag not in VUOTI and tag not in SVG:
            self.errori.append(f"riga {self.getpos()[0]}: <{tag}/> autochiuso non valido in HTML")

    def handle_endtag(self, tag):
        if tag in VUOTI:
            self.errori.append(f"riga {self.getpos()[0]}: </{tag}> di un elemento vuoto")
            return
        if not self.pila:
            self.errori.append(f"riga {self.getpos()[0]}: </{tag}> senza apertura")
            return
        aperto, riga = self.pila.pop()
        if aperto != tag:
            self.errori.append(f"riga {self.getpos()[0]}: chiuso </{tag}> ma era aperto <{aperto}> (riga {riga})")
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.script[-1] += data


def valida(percorso):
    testo = open(percorso, encoding="utf-8").read()
    c = Controllo()
    c.feed(testo)
    c.close()
    errori = list(c.errori)
    if c.pila:
        errori.append("elementi non chiusi: " + ", ".join(f"<{t}> riga {r}" for t, r in c.pila))
    doppi = [k for k, v in c.id.items() if v > 1]
    if doppi:
        errori.append("id duplicati: " + ", ".join(doppi))
    if "@@" in testo:
        errori.append("segnaposto @@ rimasto nel file")
    if not testo.lstrip().lower().startswith("<!doctype html>"):
        errori.append("manca <!DOCTYPE html> all'inizio")
    # riferimenti url(#id) e href="#id" verso id inesistenti
    for ref in set(re.findall(r"url\(#([A-Za-z0-9_-]+)\)", testo)):
        if ref not in c.id:
            errori.append(f"url(#{ref}) punta a un id inesistente")
    for i, js in enumerate(c.script):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
            fh.write(js)
            nome = fh.name
        r = subprocess.run(["node", "--check", nome], capture_output=True, text=True)
        os.unlink(nome)
        if r.returncode != 0:
            errori.append(f"script {i + 1}: node --check fallito\n{r.stderr.strip()}")
    print(f"{os.path.basename(percorso)}: {len(c.id)} id, {len(c.script)} script, {c.link_esterni} link esterni, "
          f"{len(errori)} errori")
    for er in errori:
        print("  - " + er)
    return not errori


if __name__ == "__main__":
    ok = all([valida(p) for p in sys.argv[1:]])
    sys.exit(0 if ok else 1)
