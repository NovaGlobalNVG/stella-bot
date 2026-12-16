# Stella — bot Telegram di NovaGlobal

Stella è la segretaria virtuale di NovaGlobal su Telegram: l'utente le
scrive o le manda un vocale ("manda 50 dollari a mamma") e lei prepara
il riepilogo con l'importo in NVG e il link per inviare dal sito, e
risponde anche con una nota vocale.

**Il bot non detiene fondi, non converte valuta e non esegue mai il
trasferimento.** L'invio avviene sempre dal wallet dell'utente sullo
strumento "Send NVG worldwide" del sito
(https://novaglobal-nvg.vercel.app). Il bot non chiede mai chiavi
private, seed phrase o password.

- Prezzo fisso: 1 NVG = 0,001 USDC (1 USDC = 1.000 NVG).
- Lingue v1: italiano, inglese, spagnolo (rilevate dal messaggio o
  dalla lingua Telegram dell'utente).
- Costo: zero. TTS con gTTS (gratuito), STT con Whisper in locale
  (gratuito, nessun audio inviato a servizi esterni).

## 1. Creare il bot con @BotFather (da fare nell'app Telegram)

Il token è una credenziale: **non incollarlo mai in chat** e non
mandarlo a nessuno. Va inserito solo nel file `.env` sul server (o
tramite il flusso sicuro che ti indicherà Stella).

1. Apri Telegram e cerca **@BotFather**, premi Start.
2. Manda `/newbot`.
3. BotFather chiede il nome visualizzato: scrivi `Stella • NovaGlobal`.
4. BotFather chiede lo username (deve finire con `bot`): prova
   `NovaGlobalStellaBot`. Se è già preso, prova `NovaGlobalNVG_Bot`
   oppure `StellaNVG_Bot`.
5. BotFather ti dà il **token** (una stringa lunga tipo
   `123456789:AAE...`). Copialo: serve nel passo 2.
6. Imposta la descrizione (facoltativo ma consigliato), sempre da
   @BotFather:
   - `/setdescription` → scegli il bot → incolla:
     `Sono Stella, la segretaria virtuale di NovaGlobal. Scrivimi o mandami un vocale: "manda 50 dollari a mamma" e ti preparo l'invio in NVG su Polygon. Non chiedo mai chiavi private, seed phrase o password.`
   - `/setabouttext` → `NovaGlobal (NVG) su Polygon: manda soldi da un paese all'altro in secondi, per pochi centesimi.`
   - `/setcommands` → incolla:
     ```
     start - Ricomincia
     help - Come si usa Stella
     annulla - Cancella l'invio in corso
     ```
   - `/setuserpic` → manda il logo NovaGlobal
     (il logo NovaGlobal).
7. Il bot è creato ma **spento**: parte solo quando lo avvii dal server
   (passo 3). Finché è spento, non risponde a nessuno.

## 2. Installazione (una sola volta)

```bash
cd stella-bot
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
# apri .env con un editor e incolla il token dopo TELEGRAM_BOT_TOKEN=
```

Al primo vocale ricevuto, il bot scarica il modello Whisper "base"
(~150 MB, una sola volta) e lo riusa sempre.

## 3. Avvio

```bash
./start.sh
```

Per tenerlo acceso in background su questa macchina:

```bash
nohup ./start.sh > stella.log 2>&1 &
```

Per farlo ripartire da solo dopo un riavvio della macchina, aggiungi
questa riga con `crontab -e`:

```
@reboot cd /percorso/della/cartella/stella-bot && ./start.sh >> stella.log 2>&1
```

In alternativa, un servizio systemd utente (file
`~/.config/systemd/user/stella.service`, poi
`systemctl --user enable --now stella`):

```ini
[Unit]
Description=Stella Telegram bot (NovaGlobal)
After=network-online.target

[Service]
WorkingDirectory=/percorso/della/cartella/stella-bot
ExecStart=/percorso/della/cartella/stella-bot/start.sh
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
```

## Come funziona

| Messaggio | Cosa fa Stella |
|---|---|
| `manda 50 dollari a mamma` | Riepilogo: 50.000 NVG a mamma + chiede indirizzo Polygon o telefono di mamma + nota vocale |
| `send 10 dollars to +39...` | Riepilogo: 10.000 NVG + dati da copiare nel sito + nota vocale |
| `manda 100 dollari a 0x...` | Riepilogo: 100.000 NVG + indirizzo e importo da copiare + nota vocale |
| `manda 20 euro a Mario` | Riepilogo: ~21.600 NVG (stima, cambio euro/dollaro approssimato 1,08) |
| Solo importo (`manda 10 dollari`) | Chiede a chi, e ricorda l'importo |
| Solo destinatario (`manda a Maria`) | Chiede quanto, e ricorda il nome |
| Vocale | Trascrive con Whisper e fa lo stesso percorso del testo |
| `/annulla` | Cancella l'invio in corso |

Se il destinatario è solo un nome, il bot chiede l'indirizzo Polygon
(0x...) o il numero di telefono: un nome da solo non basta per inviare.
Se il destinatario è un numero di telefono, il bot spiega che il sito
chiede l'indirizzo Polygon e va chiesto al destinatario.

Numeri scritti in lettere ("cinquanta dollari", "fifty dollars",
"cien dólares") sono capiti, perché Whisper li trascrive spesso così.

## Voce di Stella

- **TTS (risposte vocali):** gTTS, gratuito, senza chiave. Se nella
  cartella `PIPER_VOICES_DIR` c'è il modello Piper della lingua
  (`it_IT-riccardo-x_low.onnx`, `en_US-lessac-medium.onnx`,
  `es_ES-sharvard-medium.onnx`, scaricabili gratis da HuggingFace
  `rhasspy/piper-voices`), il bot usa Piper offline al posto di gTTS.
- **STT (vocali in entrata):** faster-whisper, modello `base` in
  locale. Variabile `WHISPER_MODEL` per cambiarlo (`tiny` più veloce
  ma meno preciso, `small` più preciso ma più lento).

## Test (senza token, senza Telegram)

```bash
.venv/bin/python test_parser.py          # 22 test: parsing, calcolo, lingue
.venv/bin/python test_voice_pipeline.py  # vocale -> testo -> parsing -> nota vocale
```

## Limiti noti (v1)

- Il sito non accetta parametri nell'URL, quindi il bot non può
  pre-compilare lo strumento di trasferimento: dà importo e indirizzo
  da copiare. (Miglioria futura: aggiungere `?to=&amount=` al sito.)
- Il destinatario per telefono non riceve nulla in automatico: serve il
  suo indirizzo Polygon. La ricezione senza wallet è un passo successivo
  e richiede partner e società registrata.
- Lingue v1: italiano, inglese, spagnolo. Le altre 37 lingue del sito
  dopo.
- La cronologia degli invii in corso è in memoria: se il bot si
  riavvia, l'utente ripete l'ultimo messaggio.
- Il bot risponde in privato. Per farlo rispondere in un gruppo serve
  aggiungerlo al gruppo e attivare la lettura dei messaggi (privacy mode
  off): non previsto in v1.

## File

- `stella_bot.py` — bot (long polling, python-telegram-bot)
- `parser.py` — lingua, importo, destinatario, calcolo NVG
- `texts.py` — testi del bot in it/en/es
- `voice.py` — TTS (gTTS/Piper) e STT (Whisper locale)
- `test_parser.py`, `test_voice_pipeline.py` — test locali
- `requirements.txt`, `.env.example`, `start.sh`
