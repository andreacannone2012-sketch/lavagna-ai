# Lumen Learn come motore di Virgola

## Sorgente

- Upstream: https://github.com/fakechris/lumen-learn
- Commit fissato nel submodule: `575bca4fa535a1273909bb8664779b69f53a290d`
- Licenza upstream: MIT. Il file `lumen/LICENSE` resta parte del submodule e deve essere incluso nelle distribuzioni.
- Il repository privato companion `lumen-learn-class` non è incluso né necessario per compilare il server. Contiene però i corsi reali, i materiali e dati di valutazione dell'autore; non abbiamo accesso né diritti presunti su quei contenuti.

Il submodule è intenzionale: conserva la provenienza e rende visibile il commit esatto da cui deriva il motore. Per clonare il repository completo usare:

```bash
git clone --recurse-submodules https://github.com/andreacannone2012-sketch/lavagna-ai.git
git submodule update --init --recursive
```

## Avvio locale

```bash
docker compose -f docker-compose.lumen.yml build
docker compose -f docker-compose.lumen.yml up -d
```

Il servizio ascolta sulla porta NAS 8431 e conserva i dati nel volume Docker `lumen_data`:
- `/data/output`: documenti elaborati, corsi generati, audio, database SQLite, impostazioni;
- `/data/courses`: pacchetti di corsi aggiunti dall'utente.

Il TTS predefinito è `silent` per non rendere l'avvio dipendente da un servizio vocale esterno. Per abilitare Edge TTS, impostare `TTS_ENGINE=edge`; richiede accesso Internet in uscita. Il motore LLM può usare provider OpenAI-compatibili oppure un endpoint locale compatibile (es. Ollama/vLLM), configurato nelle impostazioni Lumen o tramite variabili d'ambiente.

## Sicurezza e rete

Lumen Learn upstream non implementa autenticazione utente completa: il cookie `lumen_learner` identifica lo studente ma non è un sistema di login. Il servizio va esposto solo su LAN privata/VPN e protetto da firewall/reverse proxy. Non configurare port forwarding pubblico. Le API di configurazione possono salvare una chiave LLM nel volume dati.

## Stato dell'adattamento

Il motore upstream è stato importato senza modificare il repository dell'autore. La sua logica didattica è il punto di partenza, non ancora una build pronta per gli studenti italiani.

Overlay iniziale già aggiunto in `lumen-overlay/virgola_lumen/locale.py`:
- applica una regola linguistica prioritaria ai prompt di pianificazione, sintesi, tutor, quiz, feedback e widget;
- riconosce le lezioni italiane e inglesi e mantiene i termini originali nelle lezioni miste;
- aggiunge una voce Edge TTS italiana (`it-IT-ElsaNeural`) e una inglese (`en-US-AriaNeural`), selezionate in base al testo;
- sostituisce le etichette dei livelli e dei beat e localizza la lettura delle formule.

Verifiche ancora obbligatorie prima dell'uso reale:
1. test end-to-end con lezioni italiane, inglesi e miste: il wrapper non sostituisce una revisione qualitativa dei prompt;
2. verificare font, matematica, Mermaid, widget e figure sulla lavagna Compose;
3. rendere stabile l'identità studente tra app e WebSocket e definire una strategia di autenticazione privata;
4. testare ingest PDF su libri reali preservando il renderer PDF nativo di Virgola;
5. verificare Edge TTS e la sincronizzazione dei sottotitoli. Il TTS resta `silent` per default; Edge richiede Internet in uscita.

Non utilizzare ancora questo container come servizio definitivo per Virgola: il profilo di lingua e il client Android end-to-end non sono completi.

## Cosa viene riutilizzato

- protocollo tipizzato e handshake ACK;
- runtime WebSocket Socratico;
- pipeline ingest → plan → build → compile;
- parsing PDF con sezioni, pagine e figure;
- quiz, diagnosi, modello di padronanza a quattro dimensioni;
- archivio corsi, SQLite, registrazione costi e run.

Lavagna AI Node resta nel repository per compatibilità e confronto durante la transizione. Non viene avviata né sostituita da questo compose file.
