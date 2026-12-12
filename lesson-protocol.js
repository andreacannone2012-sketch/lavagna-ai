'use strict';

const LIMITS = Object.freeze({
  question: 4000,
  context: 8000,
  historyMessages: 12,
  historyMessage: 1600,
  imageChars: 7_500_000,
});

const MODES = Object.freeze({
  ARGOMENTO: `Modalità ARGOMENTO: comportati come un insegnante paziente. Parti dalle conoscenze necessarie, spiega un concetto alla volta, definisci i termini, usa esempi concreti e collega i concetti. Non dare per scontato ciò che lo studente non ha ancora visto.`,
  COMPITI: `Modalità COMPITI: aiuta lo studente a ragionare senza sostituirti a lui. Per un esercizio, individua prima cosa viene chiesto e quali dati servono; proponi un indizio o il primo passaggio, poi accompagna gradualmente. Non nascondere la soluzione quando lo studente la chiede esplicitamente, ma spiega ogni passaggio.`,
  ESAME: `Modalità ESAME: organizza il ripasso in modo rigoroso. Evidenzia definizioni, collegamenti, differenze, errori tipici e possibili domande. Alterna spiegazione e brevi verifiche di comprensione; non inventare programmi o richieste d'esame specifiche.`,
});

function cleanText(value, max) {
  return String(value ?? '').replace(/\u0000/g, '').trim().slice(0, max);
}

function normalizeMode(value) {
  const key = cleanText(value, 40).toUpperCase();
  return Object.prototype.hasOwnProperty.call(MODES, key) ? key : 'ARGOMENTO';
}

function normalizeHistory(value) {
  if (!Array.isArray(value)) return [];
  return value.slice(-LIMITS.historyMessages).flatMap((item) => {
    if (!item || typeof item !== 'object') return [];
    const role = item.role === 'assistant' ? 'Tutor' : item.role === 'user' ? 'Studente' : '';
    const content = cleanText(item.text, LIMITS.historyMessage);
    return role && content ? [{ role, content }] : [];
  });
}

function buildLessonPrompt(body = {}) {
  const q = cleanText(body.q, LIMITS.question);
  const ctx = cleanText(body.ctx, LIMITS.context);
  const mode = normalizeMode(body.modo);
  const history = normalizeHistory(body.history);
  const append = body.append === true;
  const image = typeof body.image === 'string' && body.image.length > 0;

  const sections = [
    'ISTRUZIONI DELLA MODALITÀ DIDATTICA\n' + MODES[mode],
    ctx ? 'ARGOMENTO E CONTENUTO GIÀ SPIEGATO\n' + ctx : '',
    history.length
      ? 'CONVERSAZIONE RECENTE (mantieni continuità, non ripetere ciò che è già chiaro):\n' +
        history.map((m) => m.role + ': ' + m.content).join('\n')
      : '',
    append
      ? 'CONTINUAZIONE: aggiungi 2-4 passi nuovi alla lavagna. Non includere blocchi title o map e non ripetere la spiegazione già presente. Rispondi alla nuova richiesta tenendo conto della conversazione.'
      : 'NUOVA SPIEGAZIONE: costruisci una spiegazione completa e progressiva adatta alla domanda.',
    image ? 'IMMAGINE ALLEGATA: osserva l’immagine e riferisciti ai dettagli effettivamente visibili. Se non è leggibile, dichiaralo e chiedi una foto migliore; non inventare dati.' : '',
    'RICHIESTA ATTUALE\n' + (q || (image ? 'Aiutami a capire e risolvere ciò che si vede nella foto.' : 'Spiega l’argomento.')),
  ].filter(Boolean);

  return sections.join('\n\n');
}

function validateLessonRequest(body = {}) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    throw new Error('Il corpo della richiesta deve essere un oggetto JSON');
  }
  const question = cleanText(body.q, LIMITS.question);
  if (!question && !body.image) {
    throw new Error('Inserisci una domanda o allega un’immagine');
  }
  if (body.image != null) {
    if (typeof body.image !== 'string' || !/^data:image\/(jpeg|png|webp);base64,/i.test(body.image)) {
      throw new Error('Formato immagine non valido: usa JPEG, PNG o WebP');
    }
    if (body.image.length > LIMITS.imageChars) throw new Error('Immagine troppo grande');
  }
  return {
    ...body,
    q: question,
    ctx: cleanText(body.ctx, LIMITS.context),
    modo: normalizeMode(body.modo),
    history: normalizeHistory(body.history),
    append: body.append === true,
  };
}

module.exports = { LIMITS, MODES, buildLessonPrompt, normalizeHistory, normalizeMode, validateLessonRequest };
