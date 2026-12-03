# L'isola di Robinson Revived

*[Read in English](README.md)*

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/xsauroxplayer)

![La spiaggia, a schermo intero a 1920x1440](docs/screenshot.png)

**L'isola di Robinson** (Nikita, 2000), l'edizione italiana dell'avventura russa *New Robinson*, su Windows 10 e
11. Il gioco chiede a Windows uno schermo DirectDraw 640x480 a 16 bit, che Windows 10 e 11 non offrono più: si
chiudeva subito senza messaggi. Questo progetto gli dà un suo `ddraw.dll` che emula quello schermo e lo mostra
scalato sul monitor.

I file originali non vengono modificati. La correzione è una DLL accanto a loro, un piccolo launcher e un file di
impostazioni.

## Giocare

1. Scarica `IsolaDiRobinson-Revived.zip` dalla pagina [Releases](../../releases) ed estrailo.
2. Avvia `L'isola di Robinson\Robinson.exe`.

Non serve installare niente, montare immagini o avere il CD. Il gioco va a schermo intero in una finestra senza
bordi, scalato al monitor con le proporzioni 4:3 originali e i pixel netti; Alt+Invio passa a una finestra e
viceversa. I salvataggi vanno nella cartella `DATA` dentro la cartella del gioco: tienila in un posto dove si può
scrivere (non in Programmi).

## Cosa corregge

- **La modalità video.** Il nuovo `ddraw.dll` implementa il DirectDraw che usa il gioco (una superficie primaria
  640x480 a 16 bit, palette, clipper) e disegna l'immagine con Direct3D 11, scalata con un filtro bilineare nitido
  (GDI di riserva). Il mouse viene riportato sullo schermo 640x480 del gioco.
- **Filmati e audio fluidi.** Il gioco aggiorna lo schermo fino a mille volte al secondo: l'immagine viene mostrata
  da un thread a parte, una volta per refresh, così il gioco non aspetta mai il monitor.
- **Installazione e CD.** `Robinson.exe` scrive il `config.dat` del gioco con la cartella in cui si trova
  (l'installer ci scriveva il lettore CD) e avvia `Roby.exe`: il gioco legge tutto dalla sua cartella.
- **Finestra.** Alt+Invio passa dallo schermo intero a una finestra grande il multiplo intero di 640x480 più grande
  che ci sta; il posizionamento della finestra fatto dal gioco (un popup 640x480 nell'angolo dello schermo) viene
  ignorato.

## Impostazioni

`robinson.ini`, accanto al gioco:

| Sezione | Chiave | Valori (il primo è il default) | Effetto |
| --- | --- | --- | --- |
| `[display]` | `mode` | `fullscreen`, `window` | fullscreen è una finestra senza bordi che copre il monitor |
| `[display]` | `filter` | `sharp`, `smooth`, `nearest` | scalatura: pixel netti e uniformi, bilineare o semplice ripetizione dei pixel |
| `[display]` | `integer_scale` | `0`, `1` | scala solo per numeri interi (bordi neri) |
| `[display]` | `renderer` | `gpu`, `gdi` | Direct3D 11, oppure GDI se la scheda video dà problemi |
| `[mouse]` | `capture` | `1`, `0` | a schermo intero, tiene il cursore dentro l'immagine mentre il gioco è in primo piano |
| `[debug]` | `log` | `1`, `0`, `2` | `ddraw_log.txt`: 0 niente, 1 avvio e problemi, 2 tutto |

## Compilare

Servono Python 3, 7-Zip e Visual Studio 2022 con C++. L'immagine del disco non è in questo repository: metti
`Robinson.bin` (MODE2/2352, l'unica traccia del CD) nella cartella del repository, oppure passane il percorso.

```
powershell -ExecutionPolicy Bypass -File tools/make_dist.ps1 [-Bin Robinson.bin]
```

Esegue `build.bat` (la DLL e il launcher), `tools\build.py` (la cartella del gioco, letta direttamente
dall'immagine del CD: niente montaggio, niente installer), poi scrive `dist\L'isola di Robinson\` e
`dist\IsolaDiRobinson-Revived.zip`. `python tools/build.py` da solo crea la cartella di prova `game\`; i file già
presenti che non sono sul disco (salvataggi, impostazioni) vengono mantenuti.

| Percorso | Contenuto |
| --- | --- |
| `wrapper\src\` | i sorgenti di `ddraw.dll` (C): `ddraw.c` DirectDraw, palette, clipper; `surface.c` le superfici; `present.c` la finestra, la presentazione Direct3D 11 / GDI e gli hook di user32 per il mouse |
| `wrapper\robinson.ini` | le impostazioni di default |
| `launcher\` | `Robinson.exe`, scrive `config.dat` e avvia `Roby.exe` |
| `tools\` | `build.py`, `make_dist.ps1`, `run_test.ps1` (prove automatiche), `write_config.py`, script di export per `ghidra\` |
| `NOTES.md` | come funzionano il gioco e il port, e le analisi dietro ogni correzione (in inglese) |

## Prove

`tools\run_test.ps1` avvia il gioco, clicca e preme tasti ai secondi indicati (clic nelle coordinate 640x480 del
gioco), fa screenshot, lo chiude e stampa il log:

```
pwsh -File tools/run_test.ps1 -Seconds 40 -Clicks "6:330,77" -Keys "10:esc 20:altenter" -FrameShots 3 -Front
```

Non parte se `Roby.exe` è già in esecuzione. Variabili d'ambiente lette da `ddraw.dll`:

| Variabile | Effetto |
| --- | --- |
| `RBW_LOG_LEVEL=n` | livello di log, sostituisce `[debug] log`; 2 aggiunge le statistiche degli aggiornamenti dello schermo ogni 2 s |
| `RBW_LOG=percorso` | file di log al posto di `ddraw_log.txt` |
| `RBW_SHOTS=n` | salva l'immagine mostrata ogni n secondi in `shots\` (BMP a 32 bit) |

## Licenza

Il codice di questo repository è sotto [licenza MIT](LICENSE). L'isola di Robinson e i suoi dati appartengono ai
rispettivi titolari dei diritti.

## Supporto

Questo progetto è gratuito. Se ti è utile, puoi [offrirmi un caffè su Ko-fi](https://ko-fi.com/xsauroxplayer).
