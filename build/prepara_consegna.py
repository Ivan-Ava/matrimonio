"""Prepara i file da consegnare per una versione gia' costruita e provata.

Uso: python3 -I prepara_consegna.py <versione>

Scrive (senza mai sovrascrivere):
  out/<v>/sito/       i 4 file del sito GitHub (index.html, i due .ics, anteprima-link.png)
  out/<v>/consegna/   sito-matrimonio-ivan-jessica-<v>.zip, invito-ivan-jessica-<v>.png, invito-ivan-jessica-<v>.pdf
e controlla con l'impronta SHA-256 che ogni copia sia identica all'originale.
"""
import argparse
import hashlib
import os
import shutil
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune as C  # noqa: E402

FILE_SITO = ("index.html", "matrimonio-ivan-jessica.ics", "matrimonio-ivan-jessica-comune.ics", "anteprima-link.png")


def impronta(dati):
    return hashlib.sha256(dati).hexdigest()


def leggi_byte(percorso):
    with open(percorso, "rb") as fh:
        return fh.read()


def prepara(versione):
    base = os.path.join(C.RADICE, "out", versione)
    origini = {
        "index.html": os.path.join(base, f"invito_ivan_jessica_{versione}.html"),
        "matrimonio-ivan-jessica.ics": os.path.join(base, "matrimonio-ivan-jessica.ics"),
        "matrimonio-ivan-jessica-comune.ics": os.path.join(base, "matrimonio-ivan-jessica-comune.ics"),
        "anteprima-link.png": os.path.join(base, "export", "anteprima-link.png"),
    }
    altri = {
        f"invito-ivan-jessica-{versione}.png": os.path.join(base, "export", "invito-ivan-jessica.png"),
        f"invito-ivan-jessica-{versione}.pdf": os.path.join(base, "export", "invito-ivan-jessica.pdf"),
    }
    for p in list(origini.values()) + list(altri.values()):
        if not os.path.isfile(p):
            sys.exit(f"manca {p}: costruisci prima la versione {versione}")
    sito, consegna = os.path.join(base, "sito"), os.path.join(base, "consegna")
    for d in (sito, consegna):
        if os.path.exists(d):
            sys.exit(f"{d} esiste gia': non lo sovrascrivo")
    os.makedirs(sito)
    os.makedirs(consegna)
    for nome in FILE_SITO:
        shutil.copyfile(origini[nome], os.path.join(sito, nome))
    zp = os.path.join(consegna, f"sito-matrimonio-ivan-jessica-{versione}.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for nome in FILE_SITO:
            z.write(os.path.join(sito, nome), nome)
    for nome, p in altri.items():
        shutil.copyfile(p, os.path.join(consegna, nome))
    # verifica: ogni copia identica all'originale
    with zipfile.ZipFile(zp) as z:
        if sorted(z.namelist()) != sorted(FILE_SITO):
            sys.exit(f"lo zip contiene {z.namelist()}")
        for nome in FILE_SITO:
            atteso = impronta(leggi_byte(origini[nome]))
            if impronta(z.read(nome)) != atteso or impronta(leggi_byte(os.path.join(sito, nome))) != atteso:
                sys.exit(f"{nome}: copia diversa dall'originale")
    for nome, p in altri.items():
        if impronta(leggi_byte(os.path.join(consegna, nome))) != impronta(leggi_byte(p)):
            sys.exit(f"{nome}: copia diversa dall'originale")
    print(f"sito/ e consegna/ della {versione} pronti e verificati:")
    for nome in FILE_SITO:
        print(f"  sito/{nome}  {impronta(leggi_byte(os.path.join(sito, nome)))[:16]}")
    for nome in sorted(os.listdir(consegna)):
        print(f"  consegna/{nome}  {os.path.getsize(os.path.join(consegna, nome)) // 1024} KB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("versione")
    prepara(ap.parse_args().versione)
