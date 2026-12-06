"""Template v15 -> v16: in «Crea i link» si tiene il conto degli inviti mandati e lo si riferisce a Ivan.

Cambia solo la parte #crea (generatore), che gli invitati non vedono:
- sotto ogni invitato, toccando «Invia su WhatsApp», compare «Mandato il 6 dicembre» con «Annulla»;
  dopo «Copia il messaggio» compare «Segna come mandato» (per SMS, email o altro);
- in fondo il riquadro «Inviti mandati»: quanti ne sono partiti da qui e quanti sono ancora da riferire,
  «Manda l'elenco a Ivan» (WhatsApp verso il numero di Ivan, con l'elenco già scritto), «Copia l'elenco»,
  «Annulla» e l'elenco completo da rimandare; la scelta «Chi li manda da qui» (Jessica o Ivan);
- i segni restano solo nella memoria del browser (chiave ij-gen-mandati), come già i nomi scritti;
- riaprendo la pagina con i nomi salvati, i link compaiono da soli, con i loro segni.
L'elenco ha un formato fisso che la Lista degli invitati (v3) sa leggere:
  Inviti mandati da Jessica (3)
  • Cari Mario e Lucia · 6/12/2026
  ...
  Da incollare nella Lista degli invitati
Link, messaggi e tutto quello che vedono gli invitati restano identici alla v15.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "invito_template_v15.html"))

# ---------------------------------------------------------------- stile (solo per #crea)
t = rep(t,
        ".g-lista li.g-avviso{background:var(--rosa);border-color:transparent;font-size:16.5px;line-height:1.45;color:var(--inchiostro2)}\n",
        ".g-lista li.g-avviso{background:var(--rosa);border-color:transparent;font-size:16.5px;line-height:1.45;color:var(--inchiostro2)}\n"
        ".g-stato{display:flex;flex-wrap:wrap;align-items:center;gap:2px 14px;margin-top:12px;padding-top:10px;border-top:1px dashed var(--filo);"
        "font:600 16.5px/1.35 var(--serif);color:var(--oro)}\n"
        ".g-stato:empty{display:none}\n"
        ".g-piccolo{min-height:44px;padding:6px 2px;background:none;border:0;font:600 16.5px/1.25 var(--serif);color:var(--bordeaux);"
        "text-decoration:underline;text-decoration-color:rgba(110,20,39,.4);text-underline-offset:3px;cursor:pointer}\n"
        ".g-riferisci{margin-top:22px;border:1px solid var(--filo);border-radius:14px;padding:16px;background:#fffdfa}\n"
        ".g-riferisci h3{font:600 20px/1.25 var(--serif);color:var(--bordeaux);margin:0 0 6px}\n"
        ".g-conto{font-size:17px;line-height:1.45;color:var(--inchiostro2);margin:0 0 14px}\n"
        ".g-chi{margin:0 0 14px}\n"
        ".g-chi legend{display:block;font:600 16px/1.3 var(--serif);color:var(--tenue);margin-bottom:8px}\n"
        ".g-riferisci .g-azioni .btn{flex:1 1 200px}\n"
        ".g-esito{display:flex;flex-wrap:wrap;align-items:center;gap:2px 12px;font-size:16.5px;line-height:1.45;color:var(--inchiostro2);margin-top:12px}\n"
        ".g-esito:empty{display:none}\n"
        ".g-tutti{text-align:center;margin-top:6px}\n",
        "stile dei segni e del riquadro")

# ---------------------------------------------------------------- riquadro «Inviti mandati»
t = rep(t,
        '    <ol class="g-lista" id="gLista"></ol>\n  </section>\n',
        '    <ol class="g-lista" id="gLista"></ol>\n'
        '    <div class="g-riferisci" id="gRiferisci" hidden>\n'
        '      <h3 id="tRiferisci">Inviti mandati</h3>\n'
        '      <p class="g-conto" id="gConto"></p>\n'
        '      <fieldset class="g-chi">\n'
        '        <legend>Chi li manda da qui</legend>\n'
        '        <div class="pillole">\n'
        '          <label class="pillola"><input type="radio" name="gChi" value="Jessica"><span>Jessica</span></label>\n'
        '          <label class="pillola"><input type="radio" name="gChi" value="Ivan"><span>Ivan</span></label>\n'
        '        </div>\n'
        '      </fieldset>\n'
        '      <div class="g-azioni">\n'
        '        <a class="btn primario" id="gManda" href="https://wa.me/" target="_blank" rel="noopener">Manda l’elenco a Ivan</a>\n'
        '        <button type="button" class="btn" id="gCopiaElenco">Copia l’elenco</button>\n'
        '      </div>\n'
        '      <p class="g-esito" id="gEsito" role="status" aria-live="polite"></p>\n'
        '      <p class="g-tutti"><a class="g-piccolo" id="gTutto" href="https://wa.me/" target="_blank" rel="noopener">Rimanda a Ivan l’elenco completo</a>'
        '<button type="button" class="g-piccolo" id="gTuttoCopia" hidden>Copia l’elenco completo</button></p>\n'
        '    </div>\n'
        '  </section>\n',
        "riquadro degli inviti mandati")

# ---------------------------------------------------------------- funzioni nuove (prima di creaLink)
NUOVE = r"""/* ---------- inviti mandati da qui: segni ed elenco per Ivan (dalla v16) ---------- */
const CHIAVE_MANDATI = 'ij-gen-mandati';   // { codice: { t: saluto, d: data di invio, r: data dell'elenco riferito, n: ordine } }
const CHIAVE_CHI = 'ij-gen-chi';           // 'Jessica' o 'Ivan': chi manda gli inviti da qui
const MESI_G = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'];
let mandati = null;          // letti una volta dalla memoria; se la memoria non c'è, valgono finché la pagina è aperta
let chiScelto = '';
let ultimoElenco = [];       // codici dell'ultimo elenco riferito, per «Annulla»
let riferisciPronto = false;
function isoDi(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function oggiIso() { return isoDi(new Date()); }
function dataValida(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s || ''));
  return m && isoDi(new Date(+m[1], +m[2] - 1, +m[3])) === s ? s : '';
}
function caricaMandati() {
  if (mandati) return mandati;
  mandati = {};
  try {
    const o = JSON.parse(memoria.leggi(CHIAVE_MANDATI) || '{}');
    if (o && typeof o === 'object' && !Array.isArray(o)) {
      for (const [k, v] of Object.entries(o)) {
        const saluto = v && typeof v.t === 'string' ? v.t.replace(/\s+/g, ' ').trim().slice(0, 120) : '';
        const d = v ? dataValida(v.d) : '';
        if (/^[A-Za-z0-9-]{1,800}$/.test(k) && saluto && d) mandati[k] = { t: saluto, d, r: dataValida(v.r), n: Number.isFinite(v.n) ? v.n : 0 };
      }
    }
  } catch (e) { /* memoria illeggibile: si riparte da capo */ }
  return mandati;
}
function salvaMandati() { memoria.scrivi(CHIAVE_MANDATI, JSON.stringify(mandati)); }
function chiManda() {
  if (!chiScelto) {
    const s = memoria.leggi(CHIAVE_CHI);
    chiScelto = s === 'Ivan' || s === 'Jessica' ? s : (CONFIG.apriGeneratore === true ? 'Ivan' : 'Jessica');
  }
  return chiScelto;
}
function conIl(iso) {   // «il 6 dicembre», «l’8 dicembre», «il 1° dicembre»; l'anno solo se non è quello di oggi
  const d = new Date(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10));
  const g = d.getDate();
  const resto = MESI_G[d.getMonth()] + (d.getFullYear() !== new Date().getFullYear() ? ' ' + d.getFullYear() : '');
  if (g === 1) return 'il 1° ' + resto;
  if (g === 8 || g === 11) return 'l’' + g + ' ' + resto;
  return 'il ' + g + ' ' + resto;
}
function dataElenco(iso) { return +iso.slice(8, 10) + '/' + +iso.slice(5, 7) + '/' + iso.slice(0, 4); }
function quantiInviti(n) { return n + (n === 1 ? ' invito' : ' inviti'); }
function vociMandate(soloNuove) {
  return Object.entries(caricaMandati()).filter(([, v]) => !soloNuove || !v.r)
    .sort((a, b) => a[1].d.localeCompare(b[1].d) || a[1].n - b[1].n);
}
function testoElenco(voci) {   // formato fisso: la Lista degli invitati lo legge così com'è
  return 'Inviti mandati da ' + chiManda() + ' (' + voci.length + ')\n'
    + voci.map(([, v]) => '• ' + v.t + ' · ' + dataElenco(v.d)).join('\n')
    + '\nDa incollare nella Lista degli invitati';
}
function segnaMandato(codice, saluto) {
  const m = caricaMandati();
  if (m[codice]) return;
  m[codice] = { t: saluto, d: oggiIso(), r: '', n: Date.now() };
  salvaMandati();
}
function statoRiga(p) {
  const v = caricaMandati()[p.dataset.codice];
  p.replaceChildren();
  const tasto = (testo, azione) => {
    const b = creaElemento('button', 'g-piccolo', testo);
    b.type = 'button';
    b.addEventListener('click', azione);
    p.append(b);
  };
  if (v) {
    const gia = chiManda() === 'Ivan' ? ', già copiato per la lista' : ', già riferito a Ivan';
    p.append(creaElemento('span', null, 'Mandato ' + conIl(v.d) + (v.r ? gia : '')));
    if (!v.r) tasto('Annulla', () => { delete caricaMandati()[p.dataset.codice]; salvaMandati(); aggiornaSegni(); });
  } else if (p.dataset.copiato === '1') {
    tasto('Segna come mandato', () => { segnaMandato(p.dataset.codice, p.dataset.saluto); aggiornaSegni(); });
  }
}
function contoMandati(tot, nuove, perIvan) {
  const dove = perIvan ? 'riferire a Ivan' : 'copiare nella lista';
  const fatto = n => (perIvan ? (n === 1 ? 'riferito' : 'riferiti') + ' a Ivan' : (n === 1 ? 'copiato' : 'copiati') + ' nella lista');
  const inizio = (tot === 1 ? '1 invito mandato' : tot + ' inviti mandati') + ' da qui, ';
  if (!nuove) return inizio + (tot === 1 ? 'già ' : 'tutti già ') + fatto(tot) + '.';
  if (nuove === tot) return inizio + (tot === 1 ? '' : 'tutti ') + 'ancora da ' + dove + '.';
  return inizio + nuove + ' ancora da ' + dove + '.';
}
function aggiornaRiferisci() {
  const box = $('#gRiferisci');
  const tutte = vociMandate(false);
  const nuove = vociMandate(true);
  box.hidden = !tutte.length;
  if (!tutte.length) return;
  const chi = chiManda();
  const perIvan = chi !== 'Ivan';
  $$('input[name=gChi]').forEach(r => { r.checked = r.value === chi; });
  $('#gConto').textContent = contoMandati(tutte.length, nuove.length, perIvan);
  const manda = $('#gManda');
  manda.hidden = !perIvan || !nuove.length;
  manda.href = 'https://wa.me/' + CONFIG.telefoni.ivan + '?text=' + encodeURIComponent(testoElenco(nuove));
  const copia = $('#gCopiaElenco');
  copia.hidden = !nuove.length;
  copia.className = perIvan ? 'btn' : 'btn primario';
  copia.textContent = perIvan ? 'Copia l’elenco' : 'Copia l’elenco per la lista';
  const tutto = $('#gTutto');
  tutto.hidden = !perIvan;
  tutto.href = 'https://wa.me/' + CONFIG.telefoni.ivan + '?text=' + encodeURIComponent(testoElenco(tutte));
  $('#gTuttoCopia').hidden = perIvan;
}
function aggiornaSegni() {
  $$('#gLista .g-stato').forEach(statoRiga);
  aggiornaRiferisci();
}
function esitoElenco(testo, conAnnulla) {
  const p = $('#gEsito');
  p.replaceChildren(creaElemento('span', null, testo));
  if (!conAnnulla) return;
  const b = creaElemento('button', 'g-piccolo', 'Annulla');
  b.type = 'button';
  b.addEventListener('click', () => {
    const m = caricaMandati();
    ultimoElenco.forEach(k => { if (m[k]) m[k].r = ''; });
    ultimoElenco = [];
    salvaMandati();
    p.replaceChildren();
    aggiornaSegni();
  });
  p.append(b);
}
function segnaRiferiti(voci) {
  const oggi = oggiIso();
  const m = caricaMandati();
  ultimoElenco = voci.map(([k]) => k);
  ultimoElenco.forEach(k => { if (m[k]) m[k].r = oggi; });
  salvaMandati();
  aggiornaSegni();
}
function preparaRiferisci() {
  if (riferisciPronto) return;
  riferisciPronto = true;
  $$('input[name=gChi]').forEach(r => r.addEventListener('change', () => {
    if (!r.checked) return;
    chiScelto = r.value;
    memoria.scrivi(CHIAVE_CHI, r.value);
    $('#gEsito').replaceChildren();
    aggiornaSegni();
  }));
  $('#gManda').addEventListener('click', () => {   // il link apre WhatsApp: qui si segna soltanto che l'elenco è partito
    const nuove = vociMandate(true);
    if (!nuove.length) return;
    segnaRiferiti(nuove);
    esitoElenco('Ho aperto WhatsApp con l’elenco di ' + quantiInviti(nuove.length) + ' per Ivan. Se non l’hai mandato:', true);
  });
  $('#gCopiaElenco').addEventListener('click', () => {
    const nuove = vociMandate(true);
    if (!nuove.length) return;
    const perIvan = chiManda() !== 'Ivan';
    copiaTesto(testoElenco(nuove)).then(() => {
      segnaRiferiti(nuove);
      esitoElenco('Elenco di ' + quantiInviti(nuove.length) + ' copiato: '
        + (perIvan ? 'incollalo nella chat con Ivan.' : 'incollalo nella Lista degli invitati, con «Incolla un messaggio».'), true);
    }, () => esitoElenco('Non riesco a copiare l’elenco' + (perIvan ? ': usa «Manda l’elenco a Ivan».' : '.'), false));
  });
  $('#gTutto').addEventListener('click', () => {
    esitoElenco('Ho aperto WhatsApp con l’elenco completo per Ivan: ' + quantiInviti(vociMandate(false).length) + '.', false);
  });
  $('#gTuttoCopia').addEventListener('click', () => {
    const tutte = vociMandate(false);
    copiaTesto(testoElenco(tutte)).then(() => esitoElenco('Elenco completo copiato: ' + quantiInviti(tutte.length) + '.', false),
      () => esitoElenco('Non riesco a copiare l’elenco.', false));
  });
}
function creaLink() {"""
t = rep(t, "function creaLink() {", NUOVE, "funzioni dei segni e dell'elenco")

# ---------------------------------------------------------------- creaLink: segno sotto ogni invitato
t = rep(t,
        "    const az = creaElemento('div', 'g-azioni');\n    if (conIndirizzo) {\n",
        "    const az = creaElemento('div', 'g-azioni');\n    let stato = null;\n    if (conIndirizzo) {\n",
        "spazio per il segno")
t = rep(t,
        "      const copia = creaElemento('button', 'btn', 'Copia il messaggio');\n"
        "      copia.type = 'button';\n"
        "      copia.addEventListener('click', () => {\n"
        "        const fatto = () => { copia.textContent = 'Copiato'; setTimeout(() => { copia.textContent = 'Copia il messaggio'; }, 1800); };\n"
        "        copiaTesto(messaggio).then(fatto, () => { copia.textContent = 'Copia non riuscita'; });\n"
        "      });\n"
        "      az.append(wa, copia);\n",
        "      const copia = creaElemento('button', 'btn', 'Copia il messaggio');\n"
        "      copia.type = 'button';\n"
        "      const segno = creaElemento('p', 'g-stato');\n"
        "      segno.dataset.codice = codice;\n"
        "      segno.dataset.saluto = r.completo;\n"
        "      stato = segno;\n"
        "      wa.addEventListener('click', () => { segnaMandato(codice, r.completo); aggiornaSegni(); });\n"
        "      copia.addEventListener('click', () => {\n"
        "        const fatto = () => {\n"
        "          copia.textContent = 'Copiato'; setTimeout(() => { copia.textContent = 'Copia il messaggio'; }, 1800);\n"
        "          segno.dataset.copiato = '1';\n"
        "          statoRiga(segno);\n"
        "        };\n"
        "        copiaTesto(messaggio).then(fatto, () => { copia.textContent = 'Copia non riuscita'; });\n"
        "      });\n"
        "      az.append(wa, copia);\n",
        "segno dopo WhatsApp e dopo la copia")
t = rep(t,
        "    li.append(az);\n    lista.append(li);\n  });\n}\n",
        "    li.append(az);\n    if (stato) { li.append(stato); statoRiga(stato); }\n    lista.append(li);\n  });\n  aggiornaRiferisci();\n}\n",
        "segno sotto ogni invitato e riquadro aggiornato")

# ---------------------------------------------------------------- avvio del generatore
t = rep(t,
        "  $('#gCrea').addEventListener('click', creaLink);\n}\n",
        "  $('#gCrea').addEventListener('click', creaLink);\n"
        "  preparaRiferisci();\n"
        "  if ($('#gNomi').value.trim()) creaLink(); else aggiornaRiferisci();   // con i nomi salvati, i link (e i segni) compaiono da soli\n"
        "}\n",
        "avvio del riquadro")

for parola in ("Manda l’elenco a Ivan", "ij-gen-mandati", "Inviti mandati da ", "Da incollare nella Lista degli invitati"):
    assert parola in t, parola
for dritta in ("Manda l'elenco", "Copia l'elenco", "l'elenco completo", "l'hai mandato"):
    assert dritta not in t, dritta   # nei testi solo apostrofi tipografici
scrivi(os.path.join(RADICE, "src", "invito_template_v16.html"), t)
print("scritto src/invito_template_v16.html")
