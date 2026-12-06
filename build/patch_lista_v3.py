"""Lista degli invitati v2 -> v3: gli inviti mandati da Jessica entrano nella lista.

- «Incolla una risposta» diventa «Incolla un messaggio»: oltre alle conferme dell'invito legge l'elenco
  che «Crea i link» (invito v16) prepara con «Manda l'elenco a Ivan» o «Copia l'elenco»:
    Inviti mandati da Jessica (3)
    • Cari Mario e Lucia · 6/12/2026
    ...
  Prima di registrare mostra, invito per invito, cosa farà: segna la data di invio, aggiunge chi non c'è,
  lascia com'è chi era già segnato. Poi un avviso con «Annulla».
- Nuovo dato «Mandato da» (Ivan o Jessica) per ogni invito: nella scheda (si può cambiare), nella riga
  («da Jessica»), un filtro «Da Jessica», il riepilogo («8 (3 da Jessica)») e una colonna dell'Excel.
  Quello che si manda dalla lista risulta del proprietario (Ivan) o, se a usarla fosse Jessica, suo.
- Excel: la colonna «Mandato da» va dopo «Data di invio», con la sua tendina; formule, colori, tendine
  e area di stampa (ora le prime 9 colonne) spostate di conseguenza.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import RADICE, leggi, rep, scrivi  # noqa: E402

t = leggi(os.path.join(RADICE, "src", "lista_template_v2.html"))

# ---------------------------------------------------------------- pagina
t = rep(t, "</svg>Incolla una risposta</button>", "</svg>Incolla un messaggio</button>", "nome del tasto")
t = rep(t,
        "<p><strong>Incolla le risposte</strong> che arrivano: la pagina le legge, trova l’invito giusto e aggiorna i totali.</p>",
        "<p><strong>Incolla le risposte</strong> che arrivano e gli elenchi degli inviti mandati da Jessica: la pagina li legge, "
        "trova l’invito giusto e aggiorna i totali.</p>",
        "terzo passo della lista vuota")
t = rep(t,
        '    <button type="button" class="filtro" data-filtro="allergie" aria-pressed="false">Con allergie</button>\n',
        '    <button type="button" class="filtro" data-filtro="allergie" aria-pressed="false">Con allergie</button>\n'
        '    <button type="button" class="filtro" data-filtro="jessica" aria-pressed="false" hidden>Da Jessica</button>\n',
        "filtro «Da Jessica»")
t = rep(t,
        '<button type="button" class="btn" id="sTogli">Togli</button></div>\n',
        '<button type="button" class="btn" id="sTogli">Togli</button></div>\n'
        '      <fieldset class="chi-invio" id="sChiBox" hidden>\n'
        '        <legend class="etichetta">Mandato da</legend>\n'
        '        <div class="pillole coppia">\n'
        '          <label class="pillola"><input type="radio" name="sChi" value="Ivan"><span>Ivan</span></label>\n'
        '          <label class="pillola"><input type="radio" name="sChi" value="Jessica"><span>Jessica</span></label>\n'
        '        </div>\n'
        '      </fieldset>\n',
        "«Mandato da» nella scheda")
t = rep(t, '<h2 id="rTitolo">Incolla una risposta</h2>', '<h2 id="rTitolo">Incolla un messaggio</h2>', "titolo della finestra")
t = rep(t, '<label for="rTesto">Messaggio di conferma</label>', '<label for="rTesto">Messaggio da WhatsApp</label>', "etichetta del messaggio")
t = rep(t,
        'placeholder="Ciao Ivan e Jessica!&#10;Rispondo al vostro invito…"></textarea>\n'
        '      <p class="aiuto">Su WhatsApp tieni premuto il messaggio, scegli «Copia» e incollalo qui.</p>',
        'placeholder="Ciao Ivan e Jessica!&#10;Rispondo al vostro invito…&#10;&#10;oppure: Inviti mandati da Jessica…"></textarea>\n'
        '      <p class="aiuto">Su WhatsApp tieni premuto il messaggio, scegli «Copia» e incollalo qui: una risposta all’invito '
        'oppure l’elenco degli inviti mandati da Jessica.</p>',
        "spiegazione della finestra")
t = rep(t,
        '      <p class="errore" id="rAvviso" hidden></p>\n    </div>\n',
        '      <p class="errore" id="rAvviso" hidden></p>\n    </div>\n'
        '    <fieldset class="chi-invio" id="rElenco" hidden>\n'
        '      <legend class="etichetta">Mandati da</legend>\n'
        '      <div class="pillole coppia">\n'
        '        <label class="pillola"><input type="radio" name="rChi" value="Jessica"><span>Jessica</span></label>\n'
        '        <label class="pillola"><input type="radio" name="rChi" value="Ivan"><span>Ivan</span></label>\n'
        '      </div>\n'
        '    </fieldset>\n',
        "chi ha mandato l'elenco")
t = rep(t, "<p class=\"versione\">Lista degli invitati · versione 2</p>", "<p class=\"versione\">Lista degli invitati · versione 3</p>", "versione")
t = rep(t,
        ".ok{font:500 15.5px/1.4 var(--serif);color:var(--oro);margin-top:8px}\n",
        ".ok{font:500 15.5px/1.4 var(--serif);color:var(--oro);margin-top:8px}\n"
        ".chi-invio{margin-top:16px}\n"
        ".elenco-testa-letta{font:600 17.5px/1.35 var(--serif);color:var(--bordeaux);margin-top:14px}\n"
        ".elenco-letto{list-style:none;display:grid;gap:10px;background:var(--crema);border:1px solid var(--filo2);border-radius:14px;padding:12px 16px;margin:8px 0 0}\n"
        ".elenco-letto li{display:grid;gap:1px}\n"
        ".elenco-letto .s{font:600 17px/1.35 var(--serif);color:var(--inchiostro);overflow-wrap:anywhere}\n"
        ".elenco-letto .a{font:500 15.5px/1.35 var(--serif);color:var(--tenue)}\n"
        ".elenco-letto .a.fa{color:var(--oro)}\n",
        "stile dell'elenco letto")

# ---------------------------------------------------------------- dati: «mandatoDa»
t = rep(t, "    promemoria: dataOk(d.promemoria),\n",
        "    promemoria: dataOk(d.promemoria),\n    mandatoDa: d.mandatoDa === 'Ivan' || d.mandatoDa === 'Jessica' ? d.mandatoDa : '',\n",
        "pulizia di mandatoDa")
t = rep(t,
        "  x.cerca = normalizza([x.completo, inv.testo, inv.nome, inv.altri, inv.gruppo, inv.allergie, inv.note, inv.pensiero].join(' '));\n",
        "  x.cerca = normalizza([x.completo, inv.testo, inv.nome, inv.altri, inv.gruppo, inv.allergie, inv.note, inv.pensiero,\n"
        "    inv.inviato && inv.mandatoDa ? 'da ' + inv.mandatoDa : ''].join(' '));\n",
        "ricerca anche per chi l'ha mandato")
t = rep(t,
        "adulti: 0, bambini: 0, allergie: 0, stimaA: 0, stimaB: 0 };\n",
        "adulti: 0, bambini: 0, allergie: 0, stimaA: 0, stimaB: 0, daJessica: 0 };\n",
        "conto di Jessica nei totali")
t = rep(t, "    if (st !== 'mandare') t.mandati++;\n",
        "    if (st !== 'mandare') { t.mandati++; if (inv.mandatoDa === 'Jessica') t.daJessica++; }\n", "mandati da Jessica")
t = rep(t, "  db: null, utente: null, scaricamenti: null,\n", "  db: null, utente: null, scaricamenti: null, chi: 'Ivan',\n", "chi usa la lista")
t = rep(t, "['tutti', 'mandare', 'attesa', 'si', 'no', 'allergie'].includes(p.filtro)",
        "['tutti', 'mandare', 'attesa', 'si', 'no', 'allergie', 'jessica'].includes(p.filtro)", "filtro ricordato")
t = rep(t, "'nome', 'adulti', 'bambini', 'altri', 'allergie', 'pensiero', 'note', 'promemoria', 'creato']) d[k] = inv[k];",
        "'nome', 'adulti', 'bambini', 'altri', 'allergie', 'pensiero', 'note', 'promemoria', 'mandatoDa', 'creato']) d[k] = inv[k];",
        "copia per «Annulla» dopo l'eliminazione")
t = rep(t,
        "  if (S.filtro === 'allergie') l = l.filter(i => i._.conAllergie);\n",
        "  if (S.filtro === 'allergie') l = l.filter(i => i._.conAllergie);\n"
        "  else if (S.filtro === 'jessica') l = l.filter(i => i.inviato && i.mandatoDa === 'Jessica');\n",
        "filtro «Da Jessica»")
t = rep(t,
        "'<span class=\"t-invio\">' + (inv.inviato ? esc(dataBreve(inv.inviato)) + (inv.promemoria ?",
        "'<span class=\"t-invio\">' + (inv.inviato ? esc(dataBreve(inv.inviato)) + (inv.mandatoDa === 'Jessica' ? '<span class=\"sotto\">da Jessica</span>' : '') + (inv.promemoria ?",
        "«da Jessica» nella tabella")
t = rep(t, "inv.inviato ? 'inviato ' + conData('il', inv.inviato) : ''",
        "inv.inviato ? 'inviato ' + conData('il', inv.inviato) + (inv.mandatoDa === 'Jessica' ? ' da Jessica' : '') : ''", "«da Jessica» sul telefono")
t = rep(t,
        "  const pronto = S.caricato && !S.problema && !S.solaLettura;\n  $('#caricamento').hidden = S.caricato || !!S.problema;\n",
        "  const pronto = S.caricato && !S.problema && !S.solaLettura;\n"
        "  const conJessica = tutti.some(i => i.inviato && i.mandatoDa === 'Jessica');\n"
        "  $('[data-filtro=\"jessica\"]').hidden = !conJessica;\n"
        "  if (!conJessica && S.filtro === 'jessica' && S.caricato) { S.filtro = 'tutti'; salvaPreferenze(); }   // niente da mostrare: si torna a tutti\n"
        "  $('#caricamento').hidden = S.caricato || !!S.problema;\n",
        "filtro «Da Jessica» solo se serve")

# ---------------------------------------------------------------- invio: chi l'ha mandato
t = rep(t,
        "      salva(inv.id, { inviato: oggi() });\n"
        "      avviso('«' + inv._.completo + '»: segnato come inviato oggi.', 'Annulla', () => salva(inv.id, { inviato: '' }));\n",
        "      salva(inv.id, { inviato: oggi(), mandatoDa: S.chi });\n"
        "      avviso('«' + inv._.completo + '»: segnato come inviato oggi.', 'Annulla', () => salva(inv.id, { inviato: '', mandatoDa: '' }));\n",
        "invio dalla riga")
t = rep(t,
        "  salva(id, { inviato: oggi() });\n  riempiScheda(S.inviti.get(id) || inv, ['inviato']);\n"
        "  notaInvio('Segnato come inviato oggi.', 'Annulla', () => {\n    salva(id, { inviato: '' });\n",
        "  salva(id, { inviato: oggi(), mandatoDa: S.chi });\n  riempiScheda(S.inviti.get(id) || inv, ['inviato']);\n"
        "  notaInvio('Segnato come inviato oggi.', 'Annulla', () => {\n    salva(id, { inviato: '', mandatoDa: '' });\n",
        "invio dalla scheda")
t = rep(t, "  const scrittura = salva(inv.id, { [k]: v });\n",
        "  const patch = k === 'inviato' ? { inviato: v, mandatoDa: v ? (inv.mandatoDa || S.chi) : '' } : { [k]: v };   // data scritta a mano: chi manda resta, o è chi usa la lista\n"
        "  const scrittura = salva(inv.id, patch);\n",
        "data di invio scritta a mano")
t = rep(t, "  $('#sNotaInviato').hidden = !inv.inviato;\n",
        "  $('#sNotaInviato').hidden = !inv.inviato;\n"
        "  $('#sChiBox').hidden = !inv.inviato;\n"
        "  $$('input[name=sChi]').forEach(r => { r.checked = r.value === inv.mandatoDa; });\n",
        "«Mandato da» mostrato nella scheda")
t = rep(t, "function notaInvio(testoNota, etichetta, azione) {\n",
        "$$('input[name=sChi]').forEach(r => r.addEventListener('change', () => {\n"
        "  const inv = S.inviti.get(S.apertoId);\n"
        "  if (!inv || !r.checked || !inv.inviato || S.solaLettura) return;\n"
        "  salva(inv.id, { mandatoDa: r.value });\n"
        "}));\n"
        "function notaInvio(testoNota, etichetta, azione) {\n",
        "«Mandato da» cambiato dalla scheda")
t = rep(t,
        "        await crea({ testo: righe[i].testo, gruppo, telefono: '', prevAdulti: null, prevBambini: 0, inviato: '', risposta: '',",
        "        await crea({ testo: righe[i].testo, gruppo, telefono: '', prevAdulti: null, prevBambini: 0, inviato: '', mandatoDa: '', risposta: '',",
        "inviti aggiunti: mandatoDa vuoto")

# ---------------------------------------------------------------- incollare un messaggio (risposta o elenco)
INIZIO = "/* ---------- incollare una risposta ---------- */\n"
FINE = "/* ---------- riepilogo ---------- */\n"
assert t.count(INIZIO) == 1 and t.count(FINE) == 1
NUOVO = r"""/* ---------- incollare un messaggio: una risposta all'invito o l'elenco degli inviti mandati (dalla v3) ---------- */
const TESTA_ELENCO = /^inviti mandati da\s+(ivan|jessica)\b/i;
const VOCE_ELENCO = /^(?:[•·*\-–—]\s*)?(.+?)\s+[·\-–—]\s+(\d{1,2})\/(\d{1,2})\/(\d{2,4})\s*$/;   // «• saluto e nomi · 6/12/2026»
function leggiElenco(grezzo) {   // il formato di «Manda l'elenco a Ivan» / «Copia l'elenco» di «Crea i link» (invito v16)
  const pulito = String(grezzo || '').replace(/\r\n?/g, '\n').replace(/[​-‏‪-‮⁠-⁩﻿]/g, '').replace(/ /g, ' ');
  let chi = '';
  const voci = [];
  for (const riga of pulito.split('\n')) {
    let r = riga.trim();
    if (!r) continue;
    for (const re of PREFISSI_WA) { const m = re.exec(r); if (m) { r = r.slice(m[0].length).trim(); break; } }
    r = r.replace(/^[*_~]+/, '').replace(/[*_~]+$/, '').trim();
    const h = TESTA_ELENCO.exec(r);
    if (h) { chi = h[1].toLowerCase() === 'ivan' ? 'Ivan' : 'Jessica'; continue; }
    if (!chi) continue;
    const m = VOCE_ELENCO.exec(r);
    if (!m) continue;
    const data = dataDaParti(m[2], m[3], m[4]);
    const nome = testo(m[1], 120);
    if (data && nome) voci.push({ testo: nome, data });
  }
  return chi && voci.length ? { chi, voci } : null;
}
let letta = null;     // risposta all'invito letta dal messaggio
let elenco = null;    // elenco degli inviti mandati letto dal messaggio
function opzione(valore, etichetta) { const o = document.createElement('option'); o.value = valore; o.textContent = etichetta; return o; }
function chiElenco() { return ($('input[name=rChi]:checked') || {}).value || (elenco && elenco.chi) || 'Jessica'; }
function pianoElenco() {   // per ogni riga dell'elenco: cosa succede registrandolo
  const chi = chiElenco();
  const perCodice = new Map();
  [...S.inviti.values()].sort((a, b) => a.creato - b.creato).forEach(inv => { if (inv._.codice && !perCodice.has(inv._.codice)) perCodice.set(inv._.codice, inv); });
  const visti = new Set();
  return elenco.voci.map(v => {
    const x = calcolaInvito(v.testo);
    if (!x) return { v, azione: 'illeggibile' };
    if (visti.has(x.codice)) return { v, x, azione: 'doppio' };
    visti.add(x.codice);
    const inv = perCodice.get(x.codice);
    if (!inv) return { v, x, azione: 'nuovo' };
    if (inv.inviato) return { v, x, inv, azione: inv.inviato === v.data && inv.mandatoDa === chi ? 'gia' : 'altro' };
    return { v, x, inv, azione: 'segna' };
  });
}
function mostraElenco() {
  const esito = $('#rEsito');
  esito.replaceChildren();
  const piano = pianoElenco();
  const testa = document.createElement('p');
  testa.className = 'elenco-testa-letta';
  testa.textContent = 'Elenco di ' + elenco.chi + ': ' + plurale(elenco.voci.length, 'invito mandato', 'inviti mandati');
  const ul = document.createElement('ul');
  ul.className = 'elenco-letto';
  for (const p of piano) {
    const li = document.createElement('li');
    const s = document.createElement('span');
    s.className = 's';
    s.textContent = (p.x ? p.x.completo : p.v.testo) + ' · ' + dataBreve(p.v.data);
    const a = document.createElement('span');
    a.className = 'a';
    if (p.azione === 'segna') { a.textContent = 'Lo segno come mandato ' + conData('il', p.v.data) + '.'; a.classList.add('fa'); }
    else if (p.azione === 'nuovo') { a.textContent = 'Non è nella lista: lo aggiungo, mandato ' + conData('il', p.v.data) + '.'; a.classList.add('fa'); }
    else if (p.azione === 'gia') a.textContent = 'Già segnato così: non cambio niente.';
    else if (p.azione === 'altro') a.textContent = 'Già segnato come mandato ' + conData('il', p.inv.inviato) + (p.inv.mandatoDa ? ' da ' + p.inv.mandatoDa : '') + ': lo lascio così.';
    else if (p.azione === 'doppio') a.textContent = 'Ripetuto nell’elenco: lo conto una volta sola.';
    else a.textContent = 'Saluto non valido: lo salto.';
    li.append(s, a);
    ul.append(li);
  }
  esito.append(testa, ul);
  const daFare = piano.filter(p => p.azione === 'segna' || p.azione === 'nuovo').length;
  if (!daFare) {
    const n = document.createElement('p');
    n.className = 'aiuto';
    n.textContent = 'Niente da registrare: questi inviti sono già segnati nella lista.';
    esito.append(n);
  }
  const b = $('#rRegistra');
  b.textContent = daFare ? 'Registra ' + plurale(daFare, 'invito', 'inviti') : 'Registra l’elenco';
  b.disabled = !daFare || S.solaLettura;
}
function aggiornaIncolla() {
  const v = $('#rTesto').value;
  const esito = $('#rEsito');
  elenco = v.trim() ? leggiElenco(v) : null;
  letta = v.trim() && !elenco ? leggiRisposta(v) : null;
  esito.replaceChildren();
  $('#rScelta').hidden = !letta;
  $('#rElenco').hidden = !elenco;
  $('#rRegistra').textContent = 'Registra la risposta';
  if (!v.trim()) { $('#rRegistra').disabled = true; return; }
  if (elenco) {
    $$('input[name=rChi]').forEach(r => { r.checked = r.value === elenco.chi; });
    mostraElenco();
    return;
  }
  if (!letta) {
    const p = document.createElement('p');
    p.className = 'errore';
    p.textContent = 'Non riconosco una risposta dell’invito né un elenco di inviti mandati. Incolla il messaggio intero: la risposta inizia con «Ciao Ivan e Jessica!», '
      + 'l’elenco con «Inviti mandati da». Se la risposta è scritta a mano, apri l’invito dalla lista e compila tu i campi.';
    esito.append(p);
    $('#rRegistra').disabled = true;
    return;
  }
  const dl = document.createElement('dl');
  dl.className = 'letto';
  const voce = (k, val) => { const dt = document.createElement('dt'); dt.textContent = k; const dd = document.createElement('dd'); dd.textContent = val; dl.append(dt, dd); };
  voce('Nome', letta.nome || '—');
  voce('Risposta', letta.presenza === 'si' ? 'Sì, con gioia' : 'Purtroppo no');
  if (letta.presenza === 'si') {
    voce('Adulti', String(letta.adulti));
    if (letta.altri) voce('Altri adulti', letta.altri);
    voce('Bambini', String(letta.bambini));
    voce('Allergie', letta.allergie || 'nessuna');
  }
  if (letta.pensiero) voce('Pensiero', letta.pensiero);
  esito.append(dl);
  const candidati = trovaInviti(letta.nome);
  const sel = $('#rInvito');
  const primo = candidati[0];
  const sicuro = primo && primo.punti >= 0.5 && (!candidati[1] || candidati[1].punti < primo.punti - 0.12);
  const probabili = candidati.filter(c => c.punti >= 0.2).slice(0, 5);
  const gp = document.createElement('optgroup');
  gp.label = 'Più probabili';
  probabili.forEach(c => gp.append(opzione(c.inv.id, c.inv._.completo + ' · ' + NOMI_STATO[c.inv._.stato])));
  const gt = document.createElement('optgroup');
  gt.label = 'Tutti gli inviti';
  [...S.inviti.values()].sort((a, b) => a._.chiaveNome.localeCompare(b._.chiaveNome, 'it')).forEach(inv => gt.append(opzione(inv.id, inv._.completo + ' · ' + NOMI_STATO[inv._.stato])));
  sel.replaceChildren(opzione('', 'Scegli l’invito…'), ...(probabili.length ? [gp] : []), gt, opzione('nuovo', 'Nuovo invito: ' + (letta.nome || 'senza nome')));
  sel.value = sicuro ? primo.inv.id : '';
  $('#rData').value = letta.data || oggi();
  controllaScelta();
}
function controllaScelta() {
  const v = $('#rInvito').value;
  const av = $('#rAvviso');
  const inv = S.inviti.get(v);
  av.hidden = true;
  if (inv && inv.risposta) {
    av.hidden = false;
    av.textContent = 'Questo invito ha già una risposta (' + NOMI_STATO[inv.risposta] + (inv.rispostaIl ? ', ' + dataLunga(inv.rispostaIl) : '') + '): la sostituisco con questa.';
  }
  if (v === 'nuovo' && !letta.nome) { av.hidden = false; av.textContent = 'Nel messaggio manca il nome: scegli un invito della lista.'; }
  $('#rRegistra').disabled = !letta || !v || (v === 'nuovo' && !letta.nome) || S.solaLettura;
}
async function togliSenzaAvviso(id) {   // per «Annulla» di un elenco: l'invito aggiunto se ne va senza altri avvisi
  S.inviti.delete(id);
  pianificaRender();
  S.scritture++;
  rifStato();
  try { await scriviDoc(S.db.collection('inviti').doc(id), 'delete'); S.errore = ''; } catch (e) { S.errore = erroreScrittura(e); avviso(S.errore); } finally { S.scritture--; rifStato(); }
}
async function registraElenco() {
  const chi = chiElenco();
  const piano = pianoElenco().filter(p => p.azione === 'segna' || p.azione === 'nuovo');
  if (!piano.length || !S.db || S.solaLettura) return;
  $('#rRegistra').disabled = true;
  const fatti = [];
  let errore = null;
  const base = Date.now();
  for (let i = 0; i < piano.length; i++) {
    const p = piano[i];
    try {
      if (p.azione === 'segna') {
        fatti.push({ id: p.inv.id, prima: { inviato: p.inv.inviato, mandatoDa: p.inv.mandatoDa } });
        salva(p.inv.id, { inviato: p.v.data, mandatoDa: chi });
      } else {
        const id = await crea({ testo: p.v.testo, gruppo: '', telefono: '', prevAdulti: null, prevBambini: 0, inviato: p.v.data, mandatoDa: chi, risposta: '', rispostaIl: '',
          nome: '', adulti: 0, bambini: 0, altri: '', allergie: '', pensiero: '', note: '', promemoria: '', creato: base + i });
        fatti.push({ id, nuovo: true });
      }
    } catch (e) { errore = errore || e; }
  }
  chiudi(finestre.incolla);
  if (!fatti.length) { avviso(erroreScrittura(errore)); return; }
  const segnati = fatti.filter(f => !f.nuovo).length;
  const aggiunti = fatti.length - segnati;
  const parti = [];
  if (segnati) parti.push(plurale(segnati, 'invito segnato come mandato', 'inviti segnati come mandati'));
  if (aggiunti) parti.push(plurale(aggiunti, 'invito aggiunto', 'inviti aggiunti'));
  avviso('Elenco di ' + chi + ' registrato: ' + parti.join(' e ') + '.' + (errore ? ' Qualcosa non si è salvato: ricontrolla la lista.' : ''), 'Annulla', async () => {
    for (const f of fatti) { if (f.nuovo) await togliSenzaAvviso(f.id); else salva(f.id, f.prima); }
  });
}
$('#rTesto').addEventListener('input', aggiornaIncolla);
$('#rInvito').addEventListener('change', controllaScelta);
$$('input[name=rChi]').forEach(r => r.addEventListener('change', () => { if (elenco) mostraElenco(); }));
$('#rRegistra').addEventListener('click', async () => {
  if (elenco) { await registraElenco(); return; }
  if (!letta) return;
  const scelta = $('#rInvito').value;
  const dati = datiRisposta(letta, dataOk($('#rData').value));
  $('#rRegistra').disabled = true;
  try {
    if (scelta === 'nuovo') {
      const id = await crea(Object.assign({ testo: letta.nome, gruppo: '', telefono: '', prevAdulti: null, prevBambini: 0, inviato: '', mandatoDa: '', note: '', promemoria: '', creato: Date.now() }, dati));
      chiudi(finestre.incolla);
      avviso('Ho registrato la risposta in un invito nuovo.', 'Apri', () => apriScheda(id));
      return;
    }
    const inv = S.inviti.get(scelta);
    if (!inv) return;
    const prima = {};
    Object.keys(dati).forEach(k => { prima[k] = inv[k]; });
    salva(inv.id, dati);
    chiudi(finestre.incolla);
    avviso('Risposta registrata: ' + inv._.completo + '.', 'Annulla', () => salva(inv.id, prima));
  } catch (e) {
    avviso(erroreScrittura(e));
    controllaScelta();
  }
});

"""
i, j = t.index(INIZIO), t.index(FINE)
vecchio = t[i:j]
for pezzo in ("function aggiornaIncolla()", "function controllaScelta()", "$('#rRegistra').addEventListener('click', async () => {",
              "avviso('Risposta registrata: ' + inv._.completo + '.', 'Annulla', () => salva(inv.id, prima));"):
    assert vecchio.count(pezzo) == 1, pezzo   # il blocco sostituito è proprio quello delle risposte
t = t[:i] + NUOVO + t[j:]

# ---------------------------------------------------------------- riepilogo
t = rep(t, "    righe.push('Inviti in lista: ' + t.inviti, 'Inviti mandati: ' + t.mandati);\n",
        "    righe.push('Inviti in lista: ' + t.inviti, 'Inviti mandati: ' + t.mandati + (t.daJessica ? ' (' + t.daJessica + ' da Jessica)' : ''));\n",
        "riepilogo con gli inviti di Jessica")

# ---------------------------------------------------------------- Excel: colonna «Mandato da» dopo «Data di invio»
t = rep(t, "  ['Saluto e nomi', 30], ['Data di invio', 13], ['Risposta', 12],",
        "  ['Saluto e nomi', 30], ['Data di invio', 13], ['Mandato da', 12], ['Risposta', 12],", "colonna nuova")
t = rep(t, "      { t: x.completo }, { d: inv.inviato }, { t: STATO_EXCEL[x.stato], s: 10 },",
        "      { t: x.completo }, { d: inv.inviato }, { t: inv.inviato ? inv.mandatoDa : '', s: 10 }, { t: STATO_EXCEL[x.stato], s: 10 },", "valore della colonna nuova")
t = rep(t, "  const r1 = 'C' + PRIMA_RIGA + ':C' + ULTIMA_RIGA_FORMULE;\n",
        "  const r1 = 'D' + PRIMA_RIGA + ':D' + ULTIMA_RIGA_FORMULE;   // la colonna della risposta\n", "colonna della risposta")
t = rep(t, "    [somma('D'), t.adulti],\n    [somma('E'), t.bambini],\n", "    [somma('E'), t.adulti],\n    [somma('F'), t.bambini],\n", "somme di adulti e bambini")
t = rep(t, '<mergeCell ref="A1:H1"/><mergeCell ref="A2:H2"/>', '<mergeCell ref="A1:I1"/><mergeCell ref="A2:I2"/>', "titolo sulle colonne stampate")
t = rep(t,
        "    + '<dataValidations count=\"2\">'\n",
        "    + '<dataValidations count=\"3\">'\n", "numero di tendine")
t = rep(t,
        "sqref=\"D' + PRIMA_RIGA + ':E' + ULTIMA_RIGA_FORMULE + ' N' + PRIMA_RIGA + ':O' + ULTIMA_RIGA_FORMULE + '\"><formula1>0</formula1><formula2>20</formula2></dataValidation>'\n",
        "sqref=\"E' + PRIMA_RIGA + ':F' + ULTIMA_RIGA_FORMULE + ' O' + PRIMA_RIGA + ':P' + ULTIMA_RIGA_FORMULE + '\"><formula1>0</formula1><formula2>20</formula2></dataValidation>'\n"
        "    + '<dataValidation type=\"list\" allowBlank=\"1\" showErrorMessage=\"1\" errorTitle=\"Mandato da\" error=\"Scegli Ivan o Jessica.\" "
        "sqref=\"C' + PRIMA_RIGA + ':C' + ULTIMA_RIGA_FORMULE + '\"><formula1>\"Ivan,Jessica\"</formula1></dataValidation>'\n",
        "tendine spostate e tendina di «Mandato da»")
t = rep(t, "Invitati!$A$1:$H$' + ultima", "Invitati!$A$1:$I$' + ultima", "area di stampa")

# ---------------------------------------------------------------- avvio: chi usa la lista
t = rep(t, "  S.scaricamenti = scaricamenti;\n",
        "  S.scaricamenti = scaricamenti;\n"
        "  if (utente && typeof utente.isOwner === 'function') {   // la lista è di Ivan: chi altro la usa (da Editor) è Jessica\n"
        "    try { S.chi = (await utente.isOwner()) === false ? 'Jessica' : 'Ivan'; } catch (e) { S.chi = 'Ivan'; }\n"
        "  }\n",
        "chi usa la lista")
t = rep(t, "window.__lista = { S, leggiRisposta, trovaInviti,", "window.__lista = { S, leggiRisposta, leggiElenco, trovaInviti,", "funzioni per le prove")

for parola in ("Incolla un messaggio", "mandatoDa", "Da Jessica", "Mandato da", "versione 3"):
    assert parola in t, parola
assert "Incolla una risposta" not in t
scrivi(os.path.join(RADICE, "src", "lista_template_v3.html"), t)
print("scritto src/lista_template_v3.html")
