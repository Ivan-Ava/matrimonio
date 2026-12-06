/* Finto window.claude per provare la lista fuori da Claude: db (documenti in memoria, istantanee come quelle vere,
   comprese le scritture «in sospeso»), user e downloads. Solo per le prove: la pagina vera usa quello di Claude.
   Opzioni in window.__MOCK_OPZIONI, da impostare prima di questo file. */
(() => {
  const opz = Object.assign({
    senzaDb: false, senzaDownloads: false, puoScrivere: true, canNull: false, latenza: 15, ritardoPrimo: 40,
    maiRisponde: false, erroreScrittura: '', rifiutaDownload: '', iniziali: {}
  }, window.__MOCK_OPZIONI || {});
  const attesa = ms => new Promise(r => setTimeout(r, ms));
  const copia = o => JSON.parse(JSON.stringify(o));
  const congela = o => { const c = copia(o); Object.freeze(c); return c; };
  const dati = new Map(Object.entries(opz.iniziali || {}).map(([k, v]) => ['inviti/' + k, copia(v)]));
  const ascolti = new Set();
  const log = [];
  const salvati = [];
  let n = 0;
  const err = code => ({ code, message: code });
  function istantanea(coll, pendente) {
    const prof = coll.split('/').length + 1;
    const docs = [...dati.entries()]
      .filter(([p]) => p.startsWith(coll + '/') && p.split('/').length === prof)
      .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
      .map(([p, d]) => {
        const c = congela(d);
        return Object.freeze({ id: p.split('/').pop(), exists: true, data: () => c, metadata: { fromCache: false, hasPendingWrites: !!pendente } });
      });
    return Object.freeze({ docs, size: docs.length, empty: !docs.length, docChanges: () => [], metadata: { fromCache: false, hasPendingWrites: !!pendente } });
  }
  function notifica(pendente) { for (const a of ascolti) setTimeout(() => { if (ascolti.has(a)) a.next(istantanea(a.coll, pendente)); }, 0); }
  async function scrittura(tipo, path, d, fai) {
    log.push([tipo, path, d === undefined ? null : copia(d)]);
    if (!opz.puoScrivere) { await attesa(opz.latenza); throw err('invalid_argument'); }
    if (opz.erroreScrittura) { await attesa(opz.latenza); throw err(opz.erroreScrittura); }
    fai();
    notifica(true);
    await attesa(opz.latenza);
    notifica(false);
  }
  function rifDoc(path) {
    const parti = path.split('/');
    if (parti.length % 2 || parti.some(p => !p)) throw new TypeError('percorso di documento non valido: ' + path);
    return Object.freeze({
      id: parti[parti.length - 1],
      path,
      async get() { await attesa(opz.latenza); const d = dati.get(path); return { id: parti[parti.length - 1], exists: !!d, data: () => (d ? congela(d) : undefined), metadata: { fromCache: false, hasPendingWrites: false } }; },
      set(d) {
        if (!d || typeof d !== 'object' || Array.isArray(d)) return Promise.reject(err('invalid_argument'));
        return scrittura('set', path, d, () => dati.set(path, copia(d)));
      },
      update(d) {
        if (!dati.has(path)) { log.push(['update-mancante', path, copia(d)]); return attesa(opz.latenza).then(() => { throw err('invalid_argument'); }); }
        return scrittura('update', path, d, () => dati.set(path, Object.assign(copia(dati.get(path)), copia(d))));
      },
      delete() { return scrittura('delete', path, undefined, () => dati.delete(path)); },
      onSnapshot(next) { const t = setTimeout(() => { const d = dati.get(path); next({ id: parti[parti.length - 1], exists: !!d, data: () => d && congela(d), metadata: { fromCache: false, hasPendingWrites: false } }); }, opz.ritardoPrimo); return () => clearTimeout(t); },
      collection(sotto) { return rifColl(path + '/' + sotto); }
    });
  }
  function rifColl(path) {
    if (!(path.split('/').length % 2)) throw new TypeError('percorso di collezione non valido: ' + path);
    const q = {
      path,
      doc(id) { return rifDoc(path + '/' + (id || ('m' + (++n).toString(36) + Math.random().toString(36).slice(2, 10)))); },
      async add(d) { const r = q.doc(); await r.set(d); return r; },
      where() { return q; }, orderBy() { return q; }, limit() { return q; },
      async get() { await attesa(opz.latenza); return istantanea(path, false); },
      onSnapshot(next, errore) {
        const a = { coll: path, next, errore };
        ascolti.add(a);
        if (!opz.maiRisponde) setTimeout(() => { if (ascolti.has(a)) next(istantanea(path, false)); }, opz.ritardoPrimo);
        return () => ascolti.delete(a);
      }
    };
    return Object.freeze(q);
  }
  const db = Object.freeze({ doc: rifDoc, collection: rifColl });
  const user = Object.freeze({
    isOwner: async () => !opz.nonProprietario,
    canEdit: async () => !!opz.puoScrivere,
    can: async nome => (nome === 'data.write' ? (opz.canNull ? null : !!opz.puoScrivere) : null),
    id: async () => 'u_prova',
    me: async () => ({ id: 'u_prova', name: '', avatarUrl: 'data:,', color: '#888', email: null, isOwner: !opz.nonProprietario, canEdit: !!opz.puoScrivere })
  });
  const downloads = Object.freeze({
    async save({ filename, data }) {
      if (opz.rifiutaDownload) throw err(opz.rifiutaDownload);
      let byte;
      if (data instanceof Blob) byte = new Uint8Array(await data.arrayBuffer());
      else if (typeof data === 'string') byte = new TextEncoder().encode(data);
      else byte = new Uint8Array(data.buffer ? data.buffer : data);
      let bin = '';
      for (let i = 0; i < byte.length; i += 0x8000) bin += String.fromCharCode.apply(null, byte.subarray(i, i + 0x8000));
      salvati.push({ filename, base64: btoa(bin), dimensione: byte.length });
      return { status: 'saved' };
    }
  });
  window.claude = Object.freeze({
    use: async nome => {
      await attesa(30);
      if (nome === 'db') return opz.senzaDb ? null : db;
      if (nome === 'user') return user;
      if (nome === 'downloads') return opz.senzaDownloads ? null : downloads;
      return null;
    }
  });
  window.__MOCK = {
    opz, log, salvati,
    tutti() { const o = {}; for (const [k, v] of dati) if (k.startsWith('inviti/')) o[k.slice(7)] = copia(v); return o; },
    scriviRemoto(id, d) { dati.set('inviti/' + id, Object.assign(dati.has('inviti/' + id) ? copia(dati.get('inviti/' + id)) : {}, copia(d))); notifica(false); },
    eliminaRemoto(id) { dati.delete('inviti/' + id); notifica(false); }
  };
})();
