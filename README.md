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

## Se piove

Si costruisce l'invito con gli stessi comandi aggiungendo `--sede comune` (come nuova versione).
L'invito passa alla sala del Palazzo comunale di Capannori, Piazza Aldo Moro 1, e il calendario all'evento aggiornato (`matrimonio-ivan-jessica-comune.ics`).
