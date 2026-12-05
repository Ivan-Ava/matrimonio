# Invito digitale di Ivan & Jessica, versione 15

Sabato 26 giugno 2027, ore 11, Parco Pandora (Segromigno in Monte, Capannori).
Il sito ufficiale, l'unico da mandare agli invitati, è **https://ivan-ava.github.io/matrimonio/**.
È pubblicato con GitHub Pages dal repository `Ivan-Ava/matrimonio`, ramo `main`.

## Dove sta cosa

| Cosa | Dove | A chi serve |
|---|---|---|
| L'invito (busta, invito, mappe, calendario, conferma) | il sito su GitHub | a tutti gli invitati |
| «Ivan & Jessica · Crea i link personali» | una pagina di Claude | solo a Ivan e Jessica, per creare e mandare i link con il nome |
| «Ivan & Jessica · Invito di matrimonio» | una pagina di Claude (il vecchio link) | a chi ha ancora il vecchio link: lo porta al sito, con il nome se c'era |
| Immagine per WhatsApp e PDF | `out/v15/consegna/` | da tenere sul telefono e mandare o stampare |
| «Ivan & Jessica · Lista degli invitati» | una pagina di Claude, privata | solo a Ivan e Jessica: inviti, risposte, totali, Excel (vedi sotto) |

Il sito contiene 4 file, quelli di `out/v15/sito/`:
- `index.html`: l'invito;
- `matrimonio-ivan-jessica.ics` e `matrimonio-ivan-jessica-comune.ics`: gli eventi per il calendario (parco e piano B);
- `anteprima-link.png`: l'immagine che WhatsApp mostra sotto il link. È un file del sito; non si manda a nessuno.

## Cartelle

- `src/`: i modelli delle pagine, uno per versione.
  - `invito_template_v1…v15.html`: l'invito; l'ultima è la v15.
  - `export_template_v1…v5.html`: immagine, anteprima e PDF.
  - `rimando_v1…v2.html`: la pagina di rimando.
- `build/`: gli script.
  - `patch_template_vN.py`: le modifiche di ogni versione rispetto alla precedente.
  - `build_*.py`: costruiscono le pagine e gli export.
  - `test_invito.py`: le prove automatiche.
  - `estrai_testi.py`: estrae tutti i testi per la rilettura.
  - `prepara_consegna.py`: prepara `sito/` e `consegna/`.
- `assets/`: caratteri (già incorporati in `fonts.css`), sigillo, rametti e arco di salici.
- `out/v15/`: tutto ciò che è stato costruito per la versione 15.
  - `sito/`: i 4 file da mettere su GitHub.
  - `consegna/`: lo zip del sito, l'immagine e il PDF.
  - `generatore/`: la pagina «Crea i link personali».
  - `rimando/`: la pagina del vecchio link di Claude.
  - `export/`: i file prodotti dal modello degli export.
- `prove/v15/`: l'esito delle 373 prove e le schermate.
- `prove/rilettura/testi_v15.txt`: ogni testo visibile, compresi i messaggi WhatsApp, il PDF e il calendario.

## Come si ricostruisce

Serve Python 3 con Playwright (Chromium), Pillow, segno e icalendar. Serve anche Node per controllare gli script.

```
cd build
U=https://ivan-ava.github.io/matrimonio/
python3 -I build_invito.py v15 --template ../src/invito_template_v15.html --url "$U" --og "${U}anteprima-link.png"
python3 -I build_invito.py v15 --template ../src/invito_template_v15.html --url "$U" --og "${U}anteprima-link.png" --generatore
python3 -I build_export.py v15 --template ../src/export_template_v5.html --url "$U"
python3 -I build_rimando.py v15 --url "$U" --template ../src/rimando_v2.html
python3 -I valida.py ../out/v15/invito_ivan_jessica_v15.html ../out/v15/generatore/crea_link_ivan_jessica_v15.html ../out/v15/rimando/index.html
python3 -I test_invito.py ../out/v15/invito_ivan_jessica_v15.html --template ../src/invito_template_v15.html \
  --generatore ../out/v15/generatore/crea_link_ivan_jessica_v15.html --rimando ../out/v15/rimando/index.html \
  --report ../prove/v15/test_v15.txt
python3 -I prepara_consegna.py v15
```

Gli script non sovrascrivono mai un file che esiste già. Una modifica nuova diventa `patch_template_v16.py` e si costruisce come `v16`.

## Come si riparte da un'altra chat

Questi file di lavoro stanno nel ramo `sorgenti` del repository `Ivan-Ava/matrimonio`.
Il ramo `main` contiene solo i 4 file del sito ed è l'unico che GitHub Pages pubblica.

```
git clone --depth 1 -b sorgenti https://github.com/Ivan-Ava/matrimonio invito
cd invito/build
```

Poi si scrive la patch della versione nuova partendo dall'ultimo modello in `src/` e si seguono i comandi qui sopra con il numero nuovo.
A lavoro provato:
- i 4 file di `out/<versione>/sito/` vanno nel ramo `main`;
- i file di lavoro nuovi vanno nel ramo `sorgenti` (gli zip no: si rifanno con `prepara_consegna.py`);
- si riscaricano i due rami, si confrontano i file e si apre il sito.

## Lista degli invitati

La pagina privata **«Ivan & Jessica · Lista degli invitati»** è su Claude:
https://claude.ai/artifact/85EpvDAz2VbhGPW3tFuS6X (slug `39477764-5ce4-4521-99ec-32a875aae8a4`).
Non va mai sul sito degli invitati: contiene allergie e telefoni.

- **I dati** stanno nell'archivio della pagina su Claude (capacità `db`), collezione `inviti`, un documento per invito:
  `testo` (saluto e nomi come in «Crea i link personali»), `gruppo`, `telefono`, `prevAdulti`/`prevBambini` (posti previsti),
  `inviato`, `risposta` (`si`/`no`/vuoto), `rispostaIl`, `nome`, `adulti`, `bambini`, `altri`, `allergie`, `pensiero`, `note`,
  `promemoria`, `creato`, `modificato`. Su GitHub c'è solo il codice: nessun dato.
- **Chi la vede:** regola dell'archivio `read`/`write` = `interact`. La aggiornano il proprietario e chi riceve la pagina
  con un permesso di modifica; chi ha solo la visione non vede niente.
- **Capacità dichiarate:** `db` (con la regola sopra), `user`, `downloads` (per l'Excel).
- **Link e messaggi** non sono riscritti: `build_lista.py` prende con `grab()` le funzioni dell'invito
  (`scomponi`, `leggiOspite`, `codiceOspite`, `riga` e i testi dei messaggi) dal modello dell'invito e controlla
  che siano identiche a quelle di «Crea i link personali» v15.
- **Le risposte** si leggono dal messaggio che l'invito prepara su WhatsApp (Nome, Presenza, Adulti, Altri adulti,
  Bambini, Allergie o intolleranze, pensiero), anche con le intestazioni di WhatsApp quando si copiano più messaggi.

File:
- `src/lista_template_v1.html`, `src/lista_template_v2.html`: i modelli (v2 = v1 senza `autofocus`, che nella cornice di Claude dava errori).
- `build/build_lista.py`: costruisce la pagina; `build/patch_lista_v2.py`: le modifiche della v2.
- `build/test_lista.py` con `build/mock_claude_lista.js` (un finto `window.claude`, con archivio in memoria): le prove.
- `out/lista/<versione>/lista_invitati_<versione>.html`: la pagina pubblicata su Claude.
- `prove/lista/<versione>/`: esito delle prove, tutti i testi da rileggere e alcune schermate.

```
cd build
python3 -I build_lista.py v2 --template ../src/lista_template_v2.html
python3 -I valida.py ../out/lista/v2/lista_invitati_v2.html
python3 -I test_lista.py ../out/lista/v2/lista_invitati_v2.html --invito ../out/v15/invito_ivan_jessica_v15.html \
  --generatore ../out/v15/generatore/crea_link_ivan_jessica_v15.html \
  --report ../prove/lista/v2/test_lista_v2.txt --testi ../prove/lista/v2/testi_lista_v2.txt
```

Una modifica nuova diventa `patch_lista_v3.py` (da `lista_template_v2.html` a `lista_template_v3.html`) e si costruisce come `v3`.
Poi si ripubblica la stessa pagina di Claude (stesso slug): i dati restano, perché stanno nell'archivio e non nel file.

## Se piove

Si costruisce l'invito con gli stessi comandi aggiungendo `--sede comune` (come nuova versione).
L'invito passa alla sala del Palazzo comunale di Capannori, Piazza Aldo Moro 1, e il calendario all'evento aggiornato (`matrimonio-ivan-jessica-comune.ics`).
