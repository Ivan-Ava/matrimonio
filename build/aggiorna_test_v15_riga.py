"""Prove della pagina di rimando: il nome deve stare su una sola riga a ogni larghezza."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import rep  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_invito.py")
t = open(P, encoding="utf-8").read()
t = rep(t, """            font: Array.from(document.fonts).filter(f => f.status === 'loaded').length})\""")
        prova(st["href"] == ufficiale and st["trab"] <= 0 and st["font"] >= 2 and "Apri l’invito" in st["testo"],
              f"rimando a {w}px: tasto verso il sito ufficiale, niente scorrimento, caratteri caricati", st)""",
        """            font: Array.from(document.fonts).filter(f => f.status === 'loaded').length,
            righe: (() => { const h = document.querySelector('.nomi'); return Math.round(h.clientHeight / (parseFloat(getComputedStyle(h).fontSize) * 1.25)); })()})\""")
        prova(st["href"] == ufficiale and st["trab"] <= 0 and st["font"] >= 2 and "Apri l’invito" in st["testo"],
              f"rimando a {w}px: tasto verso il sito ufficiale, niente scorrimento, caratteri caricati", st)
        prova(st["righe"] == 1, f"rimando a {w}px: «Ivan & Jessica» su una sola riga", st["righe"])""", "nome su una riga")
open(P, "w", encoding="utf-8").write(t)
print("prova del nome su una riga aggiunta")
