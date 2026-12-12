'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const {
  LIMITS, buildLessonPrompt, normalizeHistory, normalizeMode, validateLessonRequest,
} = require('../lesson-protocol');

test('normalizza le tre modalità e usa un default sicuro', () => {
  assert.equal(normalizeMode('compiti'), 'COMPITI');
  assert.equal(normalizeMode('ESAME'), 'ESAME');
  assert.equal(normalizeMode('valore-sconosciuto'), 'ARGOMENTO');
});

test('limita e filtra la cronologia mantenendo i ruoli supportati', () => {
  const history = normalizeHistory([
    { role: 'system', text: 'non deve entrare' },
    { role: 'user', text: '  domanda  ' },
    { role: 'assistant', text: 'risposta' },
  ]);
  assert.deepEqual(history, [
    { role: 'Studente', content: 'domanda' },
    { role: 'Tutor', content: 'risposta' },
  ]);
  assert.equal(normalizeHistory(Array.from({ length: 20 }, (_, i) => ({ role: 'user', text: String(i) }))).length, LIMITS.historyMessages);
});

test('costruisce un prompt contestuale senza perdere la richiesta corrente', () => {
  const prompt = buildLessonPrompt({
    q: 'Fammi un altro esempio',
    ctx: 'Le equazioni di primo grado',
    modo: 'COMPITI',
    append: true,
    history: [{ role: 'assistant', text: 'Abbiamo isolato la x.' }],
  });
  assert.match(prompt, /Modalità COMPITI/);
  assert.match(prompt, /Le equazioni di primo grado/);
  assert.match(prompt, /Abbiamo isolato la x/);
  assert.match(prompt, /Fammi un altro esempio/);
  assert.match(prompt, /CONTINUAZIONE/);
});

test('valida domanda e formato immagine', () => {
  assert.equal(validateLessonRequest({ q: '  Ciao  ', modo: 'ESAME' }).q, 'Ciao');
  assert.throws(() => validateLessonRequest({ q: '   ' }), /Inserisci una domanda/);\n  assert.throws(() => validateLessonRequest({ q: '', image: 'data:text/plain;base64,abc' }), /Formato immagine/);
  assert.equal(validateLessonRequest({ q: 'x'.repeat(LIMITS.question + 1) }).q.length, LIMITS.question);
});
