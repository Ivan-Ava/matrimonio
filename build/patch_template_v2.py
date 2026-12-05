"""Template v1 -> v2: correzioni emerse dalle prime fotografie (telefono 390 px e computer 1366 px).

Ogni modifica usa rep(): se il testo da sostituire non compare esattamente una volta, lo script si ferma.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v1.html"))

# 1. Variabili: oro piu' scuro per il testo su carta bianca, bagliore dello sfondo per tema
t = rep(t,
        "  --lamina:linear-gradient(100deg,#7d5b22 0%,#b08a43 22%,#e7d29a 44%,#c9a457 60%,#9c7531 80%,#d9bd78 100%);\n}",
        "  --lamina:linear-gradient(100deg,#7d5b22 0%,#b08a43 22%,#e7d29a 44%,#c9a457 60%,#9c7531 80%,#d9bd78 100%);\n"
        "  --lamina-scura:linear-gradient(100deg,#6f4f1c 0%,#a07a35 22%,#d6bb76 44%,#b18c45 60%,#8a6629 80%,#c2a05c 100%);\n"
        "  --lamina-fuori:var(--lamina-scura);\n"
        "  --bagliore:rgba(255,255,255,.62);\n}",
        "variabili oro scuro e bagliore")
t = rep(t,
        ":root[data-theme=dark]{--fondo:#1b0910;--fondo2:#26101a;--fuori:#ead9cf;--ombra:",
        ":root[data-theme=dark]{--fondo:#1b0910;--fondo2:#26101a;--fuori:#ead9cf;--bagliore:rgba(122,23,48,.5);--lamina-fuori:var(--lamina);--ombra:",
        "tema scuro esplicito")
t = rep(t,
        ":root:not([data-theme=light]){--fondo:#1b0910;--fondo2:#26101a;--fuori:#ead9cf;--ombra:",
        ":root:not([data-theme=light]){--fondo:#1b0910;--fondo2:#26101a;--fuori:#ead9cf;--bagliore:rgba(122,23,48,.5);--lamina-fuori:var(--lamina);--ombra:",
        "tema scuro di sistema")

# 2. Sfondo senza background-attachment:fixed (su iPhone non funziona e nelle catture lascia una riga) + numeri allineati
t = rep(t,
        "body{margin:0;background:var(--fondo);background-image:radial-gradient(120% 60% at 50% 0%,rgba(255,255,255,.55),rgba(255,255,255,0) 70%),"
        "linear-gradient(var(--fondo),var(--fondo2));background-attachment:fixed;color:var(--inchiostro);font:500 19px/1.55 var(--serif);",
        "body{margin:0;background:radial-gradient(1000px 560px at 50% 0,var(--bagliore),transparent 72%) no-repeat,"
        "linear-gradient(var(--fondo),var(--fondo2)) var(--fondo2);color:var(--inchiostro);font:500 19px/1.55 var(--serif);"
        "font-variant-numeric:lining-nums;",
        "sfondo e numeri")
t = rep(t,
        ":root[data-theme=dark] body{background-image:radial-gradient(120% 60% at 50% 0%,rgba(122,23,48,.45),rgba(122,23,48,0) 70%),"
        "linear-gradient(var(--fondo),var(--fondo2))}\n"
        "@media (prefers-color-scheme:dark){:root:not([data-theme=light]) body{background-image:radial-gradient(120% 60% at 50% 0%,"
        "rgba(122,23,48,.45),rgba(122,23,48,0) 70%),linear-gradient(var(--fondo),var(--fondo2))}}\n",
        "",
        "vecchi sfondi del tema scuro")

# 3. Nomi: niente cornice di focus, oro piu' scuro con riflesso che scorre, "&" in Cormorant corsivo piu' presente
t = rep(t,
        ".nomi{font-weight:400;margin:6px 0 4px;line-height:1}\n"
        ".nomi .nome{display:block;font:400 clamp(60px,17.5vw,98px)/1.12 var(--corsivo);background:var(--lamina);",
        ".nomi{font-weight:400;margin:6px 0 4px;line-height:1}\n"
        ".nomi:focus{outline:none}\n"
        ".nomi .nome{display:block;font:400 clamp(60px,17.5vw,98px)/1.12 var(--corsivo);"
        "background:linear-gradient(100deg,rgba(255,248,225,0) 42%,rgba(255,248,225,.95) 50%,rgba(255,248,225,0) 58%) -10% 0/250% 100% no-repeat,var(--lamina-scura);",
        "nomi")
t = rep(t,
        ".nomi .e{display:block;font:400 clamp(34px,9.5vw,52px)/.9 var(--corsivo);color:var(--bordeaux);margin:-.02em 0 .04em}",
        ".nomi .e{display:block;font:italic 400 clamp(42px,11.5vw,62px)/.95 var(--serif);color:var(--bordeaux);margin:.02em 0 .06em}",
        "e commerciale")

# 4. "annunciano il loro matrimonio" su una riga da 360 px in su, centrato otticamente
t = rep(t,
        ".annuncio{font:600 clamp(13px,3.5vw,15px)/1.4 var(--serif);letter-spacing:.24em;text-transform:uppercase;color:var(--bordeaux);margin:14px 0 6px}",
        ".annuncio{font:600 clamp(12.5px,3.5vw,15px)/1.45 var(--serif);letter-spacing:.2em;text-transform:uppercase;color:var(--bordeaux);"
        "margin:14px auto 6px;padding-left:.2em;text-wrap:balance}",
        "annuncio")

# 5. Tasti dell'invito: "Conferma la presenza" in alto a tutta larghezza, sotto gli altri due affiancati
t = rep(t,
        ".azioni{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:24px}\n.azioni .btn{flex:1 1 140px;max-width:190px}",
        ".azioni{display:grid;grid-template-columns:1fr 1fr;gap:10px;max-width:400px;margin:26px auto 0}\n"
        ".azioni .btn{padding-left:12px;padding-right:12px}\n.azioni .primario{grid-column:1/-1}",
        "griglia tasti")
t = rep(t,
        '      <button type="button" class="btn" data-vai="giornata">Il programma</button>\n'
        '      <button type="button" class="btn" data-vai="calendario">Salva la data</button>\n'
        '      <button type="button" class="btn primario" data-vai="conferma">Conferma</button>\n',
        '      <button type="button" class="btn primario" data-vai="conferma">Conferma la presenza</button>\n'
        '      <button type="button" class="btn" data-vai="giornata">Il programma</button>\n'
        '      <button type="button" class="btn" data-vai="calendario">Salva la data</button>\n',
        "ordine tasti")

# 6. Contatori adulti/bambini: una riga ciascuno, tasti rotondi che non si schiacciano
t = rep(t,
        ".contatori{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:18px}\n"
        ".contatore{border:1px solid #e6d8bf;border-radius:14px;padding:10px 12px 12px;text-align:center}\n"
        ".contatore .etichetta{margin-bottom:6px}\n"
        ".ctl{display:flex;align-items:center;justify-content:center;gap:6px}\n"
        ".ctl button{width:44px;",
        ".contatori{display:grid;gap:10px;margin-bottom:18px}\n"
        ".contatore{display:flex;align-items:center;justify-content:space-between;gap:12px;border:1px solid #e6d8bf;border-radius:14px;padding:8px 8px 8px 16px}\n"
        ".contatore .etichetta{margin:0}\n"
        ".ctl{display:flex;align-items:center;gap:6px;flex:none}\n"
        ".ctl button{flex:none;width:44px;",
        "contatori")
t = rep(t,
        ".ctl input{width:56px;text-align:center;padding:8px 4px;font-weight:600;font-size:22px;border-radius:10px;-moz-appearance:textfield}",
        ".ctl input{width:54px;text-align:center;padding:7px 4px;font-weight:600;font-size:22px;border-radius:10px;-moz-appearance:textfield;appearance:textfield}",
        "campo numerico")
t = rep(t, "fieldset{border:0;margin:0;padding:0}", "fieldset{border:0;margin:0;padding:0;min-width:0}\nlegend{padding:0}", "legend")

# 7. Firma in fondo: oro scuro sullo sfondo chiaro, oro chiaro sul tema scuro
t = rep(t, ".firma{font:400 46px/1.25 var(--corsivo);background:var(--lamina);",
        ".firma{font:400 46px/1.25 var(--corsivo);background:var(--lamina-fuori);", "firma")

# 8. Busta: piu' grande sul computer, fodera oro dentro la patta, bordo della patta in rilievo, sigillo in proporzione
t = rep(t, ".busta.via{opacity:0;visibility:hidden}", ".busta.via{opacity:0;visibility:hidden}\n.busta:focus{outline:none}", "focus busta")
t = rep(t, ".busta-nomi{font:400 clamp(42px,12vw,60px)/1.25 var(--corsivo);",
        ".busta-nomi{font:400 clamp(44px,12.5vw,76px)/1.25 var(--corsivo);", "nomi sulla busta")
t = rep(t, ".env{--w:min(84vw,390px);",
        ".env{--w:min(86vw,500px,max(270px,calc((100vh - 340px) * 1.5)));", "misura busta")
t = rep(t, ".env-dentro{position:absolute;inset:0;border-radius:6px;background:linear-gradient(#e9dccb,#dccbb5)}",
        ".env-dentro{position:absolute;inset:0;border-radius:6px;background:repeating-linear-gradient(135deg,rgba(255,250,235,.16) 0 1px,transparent 1px 6px),"
        "linear-gradient(160deg,#b08a43,#e7d29a 45%,#c9a457 70%,#9c7531)}",
        "fodera interna")
t = rep(t, ".lettera-nomi{font:400 clamp(26px,8vw,38px)/1.2 var(--corsivo);color:var(--oro)}",
        ".lettera-nomi{font:400 calc(var(--w) * .1)/1.2 var(--corsivo);color:var(--oro)}", "nomi sulla lettera")
t = rep(t, ".lettera-sub{font:600 11px/1 var(--serif);",
        ".lettera-sub{font:600 max(11px,calc(var(--w) * .032))/1 var(--serif);", "sottotitolo lettera")
t = rep(t,
        ".patta-fuori,.patta-dentro{position:absolute;inset:0;clip-path:polygon(0 0,100% 0,50% 100%);-webkit-backface-visibility:hidden;backface-visibility:hidden}\n"
        ".patta-fuori{background:linear-gradient(#fbf6ee,#efe4d3)}\n"
        ".patta-dentro{transform:rotateX(180deg);background:linear-gradient(180deg,#5e1023,#7a1a31)}",
        ".patta-fuori,.patta-dentro{position:absolute;inset:0;-webkit-backface-visibility:hidden;backface-visibility:hidden}\n"
        ".patta-fuori{filter:drop-shadow(0 2px 2.5px rgba(74,38,20,.24))}\n"
        ".patta-fuori i{position:absolute;inset:0;display:block;clip-path:polygon(0 0,100% 0,50% 100%);background:linear-gradient(#fdf9f2,#efe4d3)}\n"
        ".patta-dentro{transform:rotateX(180deg);clip-path:polygon(0 0,100% 0,50% 100%);"
        "background:repeating-linear-gradient(135deg,rgba(255,250,235,.16) 0 1px,transparent 1px 6px),linear-gradient(0deg,#9c7531,#c9a457 30%,#e7d29a 62%,#b08a43)}",
        "patta")
t = rep(t,
        ".sigillo{position:absolute;left:50%;top:60%;z-index:5;width:clamp(78px,23vw,100px);height:clamp(78px,23vw,100px);",
        ".sigillo{position:absolute;left:50%;top:60%;z-index:5;width:calc(var(--w) * .26);height:calc(var(--w) * .26);",
        "misura sigillo")
t = rep(t,
        '<div class="env-patta" aria-hidden="true"><div class="patta-fuori"></div><div class="patta-dentro"></div></div>',
        '<div class="env-patta" aria-hidden="true"><div class="patta-fuori"><i></i></div><div class="patta-dentro"></div></div>',
        "struttura patta")
t = rep(t,
        'aria-label="La busta dell\'invito di Ivan e Jessica" hidden>',
        'aria-label="La busta dell\'invito di Ivan e Jessica" tabindex="-1" hidden>',
        "busta focalizzabile")

# 9. Apparizione dell'invito dopo la busta: l'arco cresce dal basso, i testi salgono, riflesso sull'oro dei nomi
t = rep(t,
        "@media (prefers-reduced-motion:reduce){",
        "@media (prefers-reduced-motion:no-preference){\n"
        "  html.anima .invito .arco-salici{clip-path:inset(100% 0 0 0)}\n"
        "  html.anima .invito .entra{opacity:0;transform:translateY(16px)}\n"
        "  html.anima.rivela .invito .arco-salici{clip-path:inset(0);transition:clip-path 2.4s cubic-bezier(.33,.55,.2,1) .15s}\n"
        "  html.anima.rivela .invito .entra{opacity:1;transform:none;"
        "transition:opacity 1.2s ease var(--rit,0s),transform 1.2s cubic-bezier(.2,.7,.2,1) var(--rit,0s)}\n"
        "  html.anima.rivela .nomi .nome{animation:luccichio 2.6s ease-in-out 1.9s both}\n"
        "  html.anima.rivela .nomi .e+.nome{animation-delay:2.2s}\n"
        "  @keyframes luccichio{from{background-position:110% 0,0 0}to{background-position:-10% 0,0 0}}\n"
        "}\n"
        "@media (prefers-reduced-motion:reduce){",
        "animazioni di apertura")
t = rep(t, '<p class="saluto" id="saluto" hidden></p>', '<p class="saluto entra" id="saluto" style="--rit:.35s" hidden></p>', "saluto animato")
t = rep(t, '<p class="verso">', '<p class="verso entra" style="--rit:.6s">', "verso animato")
t = rep(t, '<h1 class="nomi" id="titoloInvito" tabindex="-1">', '<h1 class="nomi entra" id="titoloInvito" tabindex="-1" style="--rit:.9s">', "nomi animati")
t = rep(t, '<p class="annuncio">', '<p class="annuncio entra" style="--rit:1.2s">', "annuncio animato")
t = rep(t, '<p class="felici">', '<p class="felici entra" style="--rit:1.3s">', "felici animato")
t = rep(t, '    @@RAMETTO_1@@\n    <div class="data">', '    <div class="entra" style="--rit:1.5s">\n    @@RAMETTO_1@@\n    <div class="data">', "apertura gruppo")
t = rep(t, '    </nav>\n  </article>', '    </nav>\n    </div>\n  </article>', "chiusura gruppo")

# 10. Testi
t = rep(t, "<span>Circa 20 km, 35 minuti in auto</span>", "<span>Circa 20 km, una quarantina di minuti in auto</span>", "tragitto")
t = rep(t,
        '<h2 class="titolo" id="tConf"><span data-num="p">Confermate la vostra presenza</span><span data-num="s" hidden>Conferma la tua presenza</span></h2>',
        '<h2 class="titolo" id="tConf"><span data-num="p">Ci sarete?</span><span data-num="s" hidden>Ci sarai?</span></h2>',
        "titolo conferma")
t = rep(t,
        '<legend><span data-num="p">Ci sarete?</span><span data-num="s" hidden>Ci sarai?</span></legend>',
        '<legend><span data-num="p">La vostra risposta</span><span data-num="s" hidden>La tua risposta</span></legend>',
        "legenda risposta")

# 11. Script: fuoco sulla busta (non sul sigillo, niente anello), barra del browser in tinta, apertura animata
t = rep(t,
        "function mostraBusta() {\n"
        "  busta.classList.remove('apre', 'apre2', 'via');\n"
        "  busta.hidden = false;\n"
        "  contenuto.inert = true;\n"
        "  document.documentElement.classList.add('con-busta');\n"
        "  setTimeout(() => { try { $('#sigillo').focus({ preventScroll: true }); } catch (e) { /* niente */ } }, 60);\n"
        "}\n"
        "function chiudiBusta() {\n"
        "  busta.hidden = true;\n"
        "  contenuto.inert = false;\n"
        "  document.documentElement.classList.remove('con-busta');\n"
        "  apertura = false;\n"
        "  window.scrollTo(0, 0);\n"
        "  try { $('#titoloInvito').focus({ preventScroll: true }); } catch (e) { /* niente */ }\n"
        "}\n",
        "const radice = document.documentElement;\n"
        "const coloreBarra = $('meta[name=theme-color]');\n"
        "function rivela() {\n"
        "  radice.classList.remove('rivela');\n"
        "  requestAnimationFrame(() => requestAnimationFrame(() => radice.classList.add('rivela')));\n"
        "}\n"
        "function mostraBusta() {\n"
        "  busta.classList.remove('apre', 'apre2', 'via');\n"
        "  busta.hidden = false;\n"
        "  contenuto.inert = true;\n"
        "  radice.classList.add('con-busta');\n"
        "  radice.classList.remove('rivela');\n"
        "  coloreBarra.content = '#5a1022';\n"
        "  setTimeout(() => { try { busta.focus({ preventScroll: true }); } catch (e) { /* niente */ } }, 60);\n"
        "}\n"
        "function chiudiBusta() {\n"
        "  busta.hidden = true;\n"
        "  contenuto.inert = false;\n"
        "  radice.classList.remove('con-busta');\n"
        "  coloreBarra.content = getComputedStyle(radice).getPropertyValue('--fondo').trim() || '#f3ece3';\n"
        "  apertura = false;\n"
        "  window.scrollTo(0, 0);\n"
        "  try { $('#titoloInvito').focus({ preventScroll: true }); } catch (e) { /* niente */ }\n"
        "  rivela();\n"
        "}\n",
        "mostra e chiudi busta")
t = rep(t,
        "  busta.addEventListener('keydown', e => { if (e.key === 'Escape') apriBusta(); });\n",
        "  busta.addEventListener('keydown', e => {\n"
        "    if (e.key === 'Escape' || (e.target === busta && (e.key === 'Enter' || e.key === ' '))) { e.preventDefault(); apriBusta(); }\n"
        "  });\n",
        "tastiera sulla busta")
t = rep(t, "  if (mostra) mostraBusta();\n}", "  if (mostra) mostraBusta(); else rivela();\n}", "apertura senza busta")
t = rep(t,
        "const generatore = String(location.hash).toLowerCase() === '#crea';\n",
        "const generatore = String(location.hash).toLowerCase() === '#crea';\n"
        "radice.classList.add('anima');\n"
        "if (window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches) $('#tocca').textContent = 'Clicca sul sigillo per aprire';\n",
        "avvio animazioni e testo del tasto")

scrivi(os.path.join(RADICE, "src", "invito_template_v2.html"), t)
print("scritto src/invito_template_v2.html")
