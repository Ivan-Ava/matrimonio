"""Template v6 -> v7: robustezza su iPhone e in caso di errori.

- L'ombra della patta diventa un elemento a parte, fuori dalla rotazione 3D: Safari non ama i filtri dentro preserve-3d.
- L'avvio esegue ogni parte separatamente: se una fallisse, l'invito resta comunque visibile e funzionante.
- La classe che nasconde i testi per l'animazione viene messa solo all'ultimo, quando busta o apparizione sono pronte.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v6.html"))

# 1. Patta senza filtro dentro il contesto 3D; ombra statica sotto, che svanisce all'apertura
t = rep(t,
        ".env-patta{position:absolute;left:0;right:0;top:0;height:60%;z-index:4;",
        ".env-patta{position:absolute;left:0;right:0;top:0;height:60%;z-index:5;",
        "livello patta")
t = rep(t,
        ".patta-fuori,.patta-dentro{position:absolute;inset:0;-webkit-backface-visibility:hidden;backface-visibility:hidden}\n"
        ".patta-fuori{filter:drop-shadow(0 2px 2.5px rgba(74,38,20,.24))}\n"
        ".patta-fuori i{position:absolute;inset:0;display:block;clip-path:polygon(0 0,100% 0,50% 100%);background:linear-gradient(#fdf9f2,#efe4d3)}\n"
        ".patta-dentro{transform:rotateX(180deg);clip-path:polygon(0 0,100% 0,50% 100%);",
        ".patta-fuori,.patta-dentro{position:absolute;inset:0;-webkit-clip-path:polygon(0 0,100% 0,50% 100%);clip-path:polygon(0 0,100% 0,50% 100%);"
        "-webkit-backface-visibility:hidden;backface-visibility:hidden}\n"
        ".patta-fuori{background:linear-gradient(#fdf9f2,#efe4d3)}\n"
        ".env-patta-ombra{position:absolute;left:0;right:0;top:0;height:60%;z-index:4;filter:drop-shadow(0 2px 2.5px rgba(74,38,20,.24));transition:opacity .25s ease}\n"
        ".env-patta-ombra i{position:absolute;inset:0;display:block;-webkit-clip-path:polygon(0 0,100% 0,50% 100%);clip-path:polygon(0 0,100% 0,50% 100%);background:#efe4d3}\n"
        ".busta.apre .env-patta-ombra{opacity:0}\n"
        ".patta-dentro{transform:rotateX(180deg);",
        "patta senza filtro")
t = rep(t,
        ".sigillo{position:absolute;left:50%;top:60%;z-index:5;",
        ".sigillo{position:absolute;left:50%;top:60%;z-index:6;",
        "livello sigillo")
t = rep(t,
        '<div class="env-patta" aria-hidden="true"><div class="patta-fuori"><i></i></div><div class="patta-dentro"></div></div>',
        '<div class="env-patta-ombra" aria-hidden="true"><i></i></div>\n'
        '      <div class="env-patta" aria-hidden="true"><div class="patta-fuori"></div><div class="patta-dentro"></div></div>',
        "struttura patta")

# 2. Avvio a prova di errore
t = rep(t,
        "/* ---------- avvio ---------- */\n"
        "const generatore = String(location.hash).toLowerCase() === '#crea';\n"
        "radice.classList.add('anima');\n"
        "if (window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches) $('#tocca').textContent = 'Clicca sul sigillo per aprire';\n"
        "applicaSede();\n"
        "applicaOspite();\n"
        "contoAllaRovescia();\n"
        "preparaMappe();\n"
        "preparaScorciatoie();\n"
        "preparaModulo();\n"
        "if (inCornice) $('#notaCal').hidden = false;\n"
        "preparaGeneratore(generatore);\n"
        "preparaBusta(!generatore && memoria.leggi('ij-busta-aperta') !== '1');\n",
        "/* ---------- avvio: ogni parte e' indipendente, un errore in una non blocca le altre ---------- */\n"
        "const generatore = String(location.hash).toLowerCase() === '#crea';\n"
        "const avvia = (passo, ...argomenti) => { try { passo(...argomenti); } catch (e) { console.error(e); } };\n"
        "avvia(() => { if (window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches) $('#tocca').textContent = 'Clicca sul sigillo per aprire'; });\n"
        "avvia(applicaSede);\n"
        "avvia(applicaOspite);\n"
        "avvia(contoAllaRovescia);\n"
        "avvia(preparaMappe);\n"
        "avvia(preparaScorciatoie);\n"
        "avvia(preparaModulo);\n"
        "avvia(() => { if (inCornice) $('#notaCal').hidden = false; });\n"
        "avvia(preparaGeneratore, generatore);\n"
        "avvia(preparaBusta, !generatore && memoria.leggi('ij-busta-aperta') !== '1');\n",
        "avvio protetto")
t = rep(t,
        "  if (mostra) mostraBusta(false); else rivela();\n}",
        "  if (mostra) mostraBusta(false); else rivela();\n  radice.classList.add('anima');\n}",
        "classe anima all'ultimo")

scrivi(os.path.join(RADICE, "src", "invito_template_v7.html"), t)
print("scritto src/invito_template_v7.html")
