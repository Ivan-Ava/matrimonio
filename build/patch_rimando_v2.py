"""Pagina di rimando v2: il nome «Ivan & Jessica» resta su una riga anche sui telefoni stretti (320 px)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune as C  # noqa: E402
from comune import rep  # noqa: E402

t = C.leggi(os.path.join(C.RADICE, "src", "rimando_v1.html"))
t = rep(t, ".nomi{font:400 clamp(46px,13vw,72px)/1.25 'Pinyon Script',cursive;",
        ".nomi{font:400 clamp(38px,13vw,72px)/1.25 'Pinyon Script',cursive;", "titolo su una riga fino a 320 px")
C.scrivi(os.path.join(C.RADICE, "src", "rimando_v2.html"), t)
