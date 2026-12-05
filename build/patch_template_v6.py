"""Template v5 -> v6: correzioni trovate dalle prove automatiche.

- Esc e Invio aprono la busta anche subito dopo «Rivedi la busta» (ascolto sul documento, fuoco immediato).
- Dentro una cornice (anteprima di Claude) niente fuoco automatico senza un tocco: evitava un errore in console.
- «per la famiglia Rossi» sempre con la minuscola.
- Un link «x-...» rovinato (troncato da un'app) viene ignorato invece di mostrare un nome strano.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v5.html"))

t = rep(t,
        "function mostraBusta() {\n",
        "function mostraBusta(daUtente) {\n",
        "firma mostraBusta")
t = rep(t,
        "  setTimeout(() => { try { busta.focus({ preventScroll: true }); } catch (e) { /* niente */ } }, 60);\n",
        "  if (daUtente || !inCornice) { try { busta.focus({ preventScroll: true }); } catch (e) { /* niente */ } }\n",
        "fuoco immediato sulla busta")
t = rep(t,
        "  busta.addEventListener('keydown', e => {\n"
        "    if (e.key === 'Escape' || (e.target === busta && (e.key === 'Enter' || e.key === ' '))) { e.preventDefault(); apriBusta(); }\n"
        "  });\n"
        "  $('#rivediBusta').addEventListener('click', mostraBusta);\n"
        "  if (mostra) mostraBusta(); else rivela();\n",
        "  document.addEventListener('keydown', e => {\n"
        "    if (busta.hidden || apertura) return;\n"
        "    const suFondo = e.target === busta || e.target === document.body || e.target === document.documentElement;\n"
        "    if (e.key === 'Escape' || (suFondo && (e.key === 'Enter' || e.key === ' '))) { e.preventDefault(); apriBusta(); }\n"
        "  });\n"
        "  $('#rivediBusta').addEventListener('click', () => mostraBusta(true));\n"
        "  if (mostra) mostraBusta(false); else rivela();\n",
        "tastiera sul documento")
t = rep(t,
        "  per.textContent = 'per ' + (ospite.famiglia ? 'la ' : '') + ospite.nomi;\n",
        "  per.textContent = 'per ' + (ospite.famiglia ? 'la ' + ospite.nomi.charAt(0).toLowerCase() + ospite.nomi.slice(1) : ospite.nomi);\n",
        "per la famiglia minuscolo")
t = rep(t,
        "  if (/^x-(?:[0-9a-f]{2})+$/i.test(grezzo)) {\n",
        "  if (/^x-/i.test(grezzo)) {\n"
        "    if (!/^x-(?:[0-9a-f]{2})+$/i.test(grezzo)) return null;\n",
        "link x- rovinato")

scrivi(os.path.join(RADICE, "src", "invito_template_v6.html"), t)
print("scritto src/invito_template_v6.html")
