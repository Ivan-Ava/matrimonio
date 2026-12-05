"""Template v2 -> v3: numeri allineati ovunque, "&" coerente, scritta dell'annuncio su una riga, busta piu' presente."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v2.html"))

# 1. La scorciatoia CSS "font:" azzera font-variant-numeric: lo impongo su tutti gli elementi
t = rep(t,
        "*{box-sizing:border-box;min-width:0}",
        "*{box-sizing:border-box;min-width:0}\n*,*::before,*::after{font-variant-numeric:lining-nums!important}",
        "numeri allineati ovunque")
t = rep(t, "font:500 19px/1.55 var(--serif);font-variant-numeric:lining-nums;", "font:500 19px/1.55 var(--serif);",
        "regola ora superflua sul body")

# 2. Annuncio su una riga da 360 px in su
t = rep(t,
        ".annuncio{font:600 clamp(12.5px,3.5vw,15px)/1.45 var(--serif);letter-spacing:.2em;",
        ".annuncio{font:600 clamp(12px,3.3vw,15px)/1.45 var(--serif);letter-spacing:.16em;",
        "annuncio")
t = rep(t, "margin:14px auto 6px;padding-left:.2em;text-wrap:balance}", "margin:14px auto 6px;padding-left:.16em;text-wrap:balance}",
        "rientro ottico annuncio")

# 3. Verso un po' piu' largo sul computer (tre righe invece di quattro)
t = rep(t, "color:var(--inchiostro2);max-width:28ch;margin:0 auto 14px;text-wrap:balance}",
        "color:var(--inchiostro2);max-width:32ch;margin:0 auto 14px;text-wrap:balance}", "larghezza verso")

# 4. "&" in Cormorant corsivo anche sulla busta, sulla lettera e nella firma
t = rep(t, ".nomi:focus{outline:none}",
        ".nomi:focus{outline:none}\n.amp{font-family:var(--serif);font-style:italic;font-weight:400;font-size:.8em;padding:0 .04em}",
        "classe amp")
t = rep(t, '<p class="busta-nomi">Ivan &amp; Jessica</p>', '<p class="busta-nomi">Ivan <span class="amp">&amp;</span> Jessica</p>', "amp busta")
t = rep(t, '<p class="lettera-nomi">Ivan &amp; Jessica</p>', '<p class="lettera-nomi">Ivan <span class="amp">&amp;</span> Jessica</p>', "amp lettera")
t = rep(t, '<p class="firma">Ivan &amp; Jessica</p>', '<p class="firma">Ivan <span class="amp">&amp;</span> Jessica</p>', "amp firma")

# 5. Nomi sulla busta piu' grandi
t = rep(t, ".busta-nomi{font:400 clamp(44px,12.5vw,76px)/1.25 var(--corsivo);",
        ".busta-nomi{font:400 clamp(46px,14vw,80px)/1.25 var(--corsivo);", "nomi busta")

scrivi(os.path.join(RADICE, "src", "invito_template_v3.html"), t)
print("scritto src/invito_template_v3.html")
