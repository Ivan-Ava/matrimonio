"""Template v7 -> v8: apertura della busta piu' fedele e piu' pulita.

- La fodera dorata dentro la patta aveva il triangolo capovolto: ora, aperta, la patta punta verso l'alto come una busta vera.
- All'apertura nomi, data, «per ...» e il tasto svaniscono e la busta scende un poco: la patta e la lettera hanno spazio.
- Alla fine la lettera si avvicina appena mentre tutto sfuma.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v7.html"))

t = rep(t,
        ".patta-dentro{transform:rotateX(180deg);",
        ".patta-dentro{transform:rotateX(180deg);-webkit-clip-path:polygon(0 100%,100% 100%,50% 0);clip-path:polygon(0 100%,100% 100%,50% 0);",
        "fodera della patta nel verso giusto")
t = rep(t,
        ".busta.apre .sigillo{opacity:0;transform:translate(-50%,-50%) scale(1.18)}",
        ".busta.apre .sigillo{opacity:0;transform:translate(-50%,-50%) scale(1.18)}\n"
        ".busta-nomi,.busta-data,.busta-per,.busta-tocca{transition:opacity .45s ease}\n"
        ".busta.apre .busta-nomi,.busta.apre .busta-data,.busta.apre .busta-per,.busta.apre .busta-tocca{opacity:0}\n"
        ".env{transition:transform .9s cubic-bezier(.3,.7,.2,1)}\n"
        ".busta.apre .env{transform:translateY(calc(var(--w) * .14))}\n"
        ".busta.via .env-lettera{transform:translateY(-62%) scale(1.06)}",
        "coreografia apertura")

scrivi(os.path.join(RADICE, "src", "invito_template_v8.html"), t)
print("scritto src/invito_template_v8.html")
