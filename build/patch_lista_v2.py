"""Lista degli invitati, modello v1 -> v2: niente «autofocus» dentro la cornice di Claude.

Nel visualizzatore di Claude la pagina gira in una cornice di un altro dominio: lì il browser blocca l'attributo
autofocus e scrive un errore in console per ognuna delle quattro X delle finestre (quattro errori a ogni apertura).
In v2 le X non hanno più autofocus: quando si apre una finestra è la pagina a portare il fuoco sulla X
(dentro il tocco che apre la finestra), così all'apertura non parte la tastiera, come prima, e la console resta pulita.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, rep_n, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "lista_template_v1.html"))

t = rep_n(t, 'data-chiudi aria-label="Chiudi" autofocus><svg', 'data-chiudi aria-label="Chiudi"><svg', "X senza autofocus", 4)
t = rep(t,
        "  if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', '');\n}",
        "  if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', '');\n"
        "  const x = d.querySelector('.chiudi');   // il fuoco va sulla X: niente tastiera che si apre da sola\n"
        "  if (x) { try { x.focus({ preventScroll: true }); } catch (e) { /* niente */ } }\n}",
        "fuoco sulla X all'apertura")
t = rep(t, '<p class="versione">Lista degli invitati · versione 1</p>', '<p class="versione">Lista degli invitati · versione 2</p>',
        "numero di versione")

assert "autofocus" not in t
scrivi(os.path.join(RADICE, "src", "lista_template_v2.html"), t)
print("scritto src/lista_template_v2.html")
