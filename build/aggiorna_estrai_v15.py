"""estrai_testi.py per la v15: nel generatore l'indirizzo e' fisso (sola lettura), quindi non si prova a cambiarlo."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import rep  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estrai_testi.py")
t = open(P, encoding="utf-8").read()
t = rep(t, '''        pg.click("#gCrea")
        fh.write("\\n--- lista senza indirizzo ---\\n" + pg.inner_text("#gLista") + "\\n")
        pg.fill("#gUrl", "https://ivan-ava.github.io/matrimonio/")
        pg.click("#gCrea")
        fh.write("\\n--- lista con indirizzo ---\\n" + pg.inner_text("#gLista") + "\\n")
''', '''        pg.click("#gCrea")
        if pg.evaluate("document.getElementById('gUrl').readOnly"):
            fh.write("\\n--- lista con indirizzo fisso (" + pg.input_value("#gUrl") + ") ---\\n" + pg.inner_text("#gLista") + "\\n")
        else:
            fh.write("\\n--- lista senza indirizzo ---\\n" + pg.inner_text("#gLista") + "\\n")
            pg.fill("#gUrl", "https://ivan-ava.github.io/matrimonio/")
            pg.click("#gCrea")
            fh.write("\\n--- lista con indirizzo ---\\n" + pg.inner_text("#gLista") + "\\n")
''', "generatore con indirizzo fisso")
open(P, "w", encoding="utf-8").write(t)
print("estrai_testi.py aggiornato")
