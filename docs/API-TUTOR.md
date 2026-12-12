# API tutor — contratto condiviso Android / Lavagna AI

Questo documento descrive il protocollo HTTP usato da Virgola per la sezione Lezioni. Le API esistenti restano disponibili: l'aggiornamento è retrocompatibile con i client che inviano solo `q`, `ctx`, `append`, `modo` e `image`.

## Endpoint

### `POST /api/lesson-stream` — principale

Richiesta JSON:

| Campo | Tipo | Significato |
|---|---|---|
| `q` | string | Domanda o richiesta corrente |
| `ctx` | string | Titolo/argomento già affrontato |
| `append` | boolean | La risposta continua una lezione esistente |
| `modo` | string | `ARGOMENTO`, `COMPITI` oppure `ESAME` |
| `history` | array | Cronologia recente opzionale: `[{ "role": "user"|"assistant", "text": "..." }]` |
| `image` | string | Data URL base64 JPEG, PNG o WebP opzionale |

I campi `history` e `modo` sono opzionali. Un client precedente continua quindi a funzionare. La cronologia viene limitata agli ultimi 12 messaggi e a 1.600 caratteri per messaggio; la domanda e il contesto hanno limiti separati.

Risposta NDJSON, un oggetto JSON per riga:

- `{"title":"..."}` — titolo della spiegazione, quando disponibile.
- `{"step":{"say":"...","draw":[...]}}` — un passo completo, inviato appena estratto dal flusso del modello.
- `{"done":{"title":"...","followups":["..."]}}` — completamento e suggerimenti.
- `{"error":"..."}` — errore applicativo.

Il formato e i nomi degli eventi non cambiano rispetto al client attuale. Ogni blocco `draw` mantiene i tipi già compresi dal modello Android: `title`, `text`, `small`, `box`, `hl`, `def`, `ex`, `map`, `list`.

### `POST /api/lesson` — risposta JSON completa

Usa gli stessi campi della richiesta streaming e restituisce `title`, `steps` e `followups`. Rimane disponibile per i client precedenti.

### `POST /api/quiz`

Riceve `titolo` e `testo`; restituisce `questions`. Il formato non cambia.

### `GET /api/health` e `GET /api/logs`

Mantengono il comportamento esistente.

## Modalità didattiche

- **ARGOMENTO:** spiegazione progressiva, termini definiti, esempi e collegamenti.
- **COMPITI:** guida graduale e ragionamento; non anticipa automaticamente la soluzione, ma la fornisce se richiesta.
- **ESAME:** ripasso strutturato, differenze, errori tipici e verifiche.

La modalità viene applicata anche alle continuazioni. Un valore sconosciuto ricade in ARGOMENTO.

## Materiali e limiti attuali

L'endpoint accetta una singola immagine come Data URL. Non esiste ancora un endpoint di upload/indicizzazione per PDF, PPTX o DOCX: non inviare documenti come se fossero già supportati. La libreria dei materiali, l'estrazione con riferimenti a pagina/slide e il recupero dei passaggi pertinenti sono una fase backend successiva.

## Sicurezza e compatibilità

- Le chiavi dei provider restano variabili d'ambiente del container; non inserirle nel repository.
- Le richieste immagine devono essere Data URL base64 di JPEG, PNG o WebP e sono soggette a un limite dimensionale.
- La validazione normalizza e limita i campi testuali prima di costruire il prompt.
- Il protocollo non introduce persistenza server-side delle conversazioni: il client resta responsabile dell'archivio della lezione e può inviare la cronologia necessaria a una continuazione.
