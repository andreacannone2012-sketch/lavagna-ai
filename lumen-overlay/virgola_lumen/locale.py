"""Virgola localization overlay for the pinned Lumen Learn engine."""
from __future__ import annotations

import os
import re
from typing import Any

LANGUAGE = (os.getenv("LUMEN_LANGUAGE", "auto") or "auto").strip().lower()

_LANGUAGE_RULE = f"""\
LINGUA DI PRODUZIONE — REGOLA PRIORITARIA PER VIRGOLA
IMPOSTAZIONE ATTIVA: {LANGUAGE}
- Non generare mai cinese, salvo che il materiale sorgente sia esplicitamente in cinese.
- LUMEN_LANGUAGE=it: scrivi in italiano; conserva i termini tecnici inglesi e spiegali alla prima occorrenza.
- LUMEN_LANGUAGE=en: scrivi in inglese.
- LUMEN_LANGUAGE=auto (predefinito): riconosci la lingua prevalente del materiale. In una lezione mista, spiega in italiano e conserva i termini inglesi originali, aggiungendo una breve traduzione italiana alla prima occorrenza.
- Le etichette visibili, le domande, le risposte, le didascalie e i testi della lavagna devono seguire la lingua della lezione.
- Mantieni ESATTAMENTE i nomi dei campi JSON, gli enum, gli identificativi e gli schemi richiesti dalla specifica seguente.
- La specifica seguente definisce struttura e pedagogia: non copiarne la lingua degli esempi. Non aggiungere testo fuori dal formato richiesto.
"""

def _prompt(value: str) -> str:
    for old, new in (
        ("所有标注用中文", "tutte le etichette nella lingua della lezione"),
        ("中文标注", "etichette nella lingua della lezione"),
        ("中文短语", "brevi frasi nella lingua della lezione"),
        ("用中文", "scrivi nella lingua della lezione"),
        ("中文", "lingua della lezione"),
        ("汉字", "parole"),
        ("只输出 JSON", "restituisci esclusivamente JSON"),
        ("只输出一个 JSON 对象", "restituisci esclusivamente un oggetto JSON"),
        ("只输出 SVG", "restituisci esclusivamente SVG"),
    ):
        value = value.replace(old, new)
    return _LANGUAGE_RULE + "\nSPECIFICA DIDATTICA E STRUTTURALE:\n" + value

def _patch_string(module: Any, name: str) -> None:
    value = getattr(module, name, None)
    if isinstance(value, str):
        setattr(module, name, _prompt(value))

def _patch_dict(module: Any, name: str) -> None:
    value = getattr(module, name, None)
    if isinstance(value, dict):
        setattr(module, name, {k: _prompt(v) if isinstance(v, str) else v for k, v in value.items()})

def install() -> None:
    from src.content import curriculum_planner as planner
    for name in ("MEDIA_GUIDE", "PLAN_SYSTEM", "OUTLINE_SYSTEM"):
        _patch_string(planner, name)

    from src.content import session_synthesizer as synthesizer
    _patch_string(synthesizer, "SYNTH_SYSTEM")

    from src.content import exercise_generator as exercises
    for name in ("EXERCISE_SYSTEM", "GRADE_SYSTEM"):
        _patch_string(exercises, name)
    # Localize labels embedded in the digest sent to the exercise generator.
    original_digest = exercises._session_digest
    def _localized_digest(script):
        value = original_digest(script)
        for old, new in (
            ("课题：", "Argomento: "), ("目标：", "Obiettivo: "),
            ("--- 第 ", "--- Passaggio "), ("段：", ""), ("讲解：", "Spiegazione: "),
            ("板书：", "Lavagna: "),
        ):
            value = value.replace(old, new)
        return value
    exercises._session_digest = _localized_digest

    original_grade = exercises.grade_fill_blank
    async def _localized_grade(*args, **kwargs):
        correct, feedback = await original_grade(*args, **kwargs)
        for old, new in (
            ("还没有填写答案。", "Inserisci una risposta."),
            ("正确。", "Corretto."),
            ("标准答案：", "Risposta corretta: "),
        ):
            feedback = feedback.replace(old, new)
        return correct, feedback
    exercises.grade_fill_blank = _localized_grade

    from src.runtime import tutor
    for name in ("TUTOR_SYSTEM", "DETOUR_SYSTEM"):
        _patch_string(tutor, name)
    _patch_dict(tutor, "VARIANT_SYSTEM")
    tutor.DRAW_INTENT = re.compile(
        r"(disegna|disegnami|fai un disegno|fai uno schema|schema|diagramma|grafico|"
        r"illustrami|mostrami|draw|diagram|sketch|plot|show me a picture)",
        re.IGNORECASE,
    )

    from src.content import illustration_generator as illustrations
    _patch_string(illustrations, "SVG_SYSTEM")

    from src.content import widget_generator as widgets
    for name in ("WIDGET_PLAN_SYSTEM", "EXPLORABLE_SYSTEM", "THREE_SYSTEM"):
        _patch_string(widgets, name)

    from src.content import posttest
    _patch_string(posttest, "POSTTEST_SYSTEM")

    from src.content import feynman
    for name in ("FEYNMAN_TURN_SYSTEM", "FEYNMAN_SUMMARY_SYSTEM"):
        _patch_string(feynman, name)

    from src.content import concept_map
    _patch_string(concept_map, "BUILD_SYSTEM")
    from src.content import media_quota
    _patch_string(media_quota, "QUOTA_SYSTEM")
    from src.content import qa
    _patch_string(qa, "JUDGE_SYSTEM")
    qa.POINTING = re.compile(
        r"(guarda|osserva|nota|cerchia|questa riga|questa figura|a destra|a sinistra|"
        r"lavagna|questo passaggio|qui|sopra|sotto|look at|notice|circle|this line|"
        r"this figure|right side|left side|board|above|below)",
        re.IGNORECASE,
    )
    from src.content import widget_check
    _patch_string(widget_check, "VISION_REVIEW_SYSTEM")
    from src.content import eval_contract
    _patch_string(eval_contract, "TWIN_SYSTEM")

    from src.content import adaptive
    adaptive.LEVEL_LABEL = {
        "novice": "Basi guidate",
        "standard": "Ritmo standard",
        "fast": "Ripasso rapido",
    }
    original_decide_level = adaptive.decide_level
    def _localized_decide_level(*args, **kwargs):
        entry = original_decide_level(*args, **kwargs)
        reason = entry.reason
        for old, new in (
            ("你选择的档位", "Livello scelto da te"),
            ("先修诊断", "Diagnosi dei prerequisiti"),
            ("先修掌握度", "Padronanza dei prerequisiti"),
            ("本节理解", "Comprensione della lezione"),
            ("先补一下再讲", "ripassiamo prima i prerequisiti"),
            ("按教案讲", "seguiamo il percorso completo"),
            ("可以快进", "puoi procedere più rapidamente"),
            ("先做几道小题", "iniziamo con alcune domande"),
            ("做一道核心题确认", "verifichiamo con una domanda chiave"),
        ):
            reason = reason.replace(old, new)
        entry.reason = reason
        return entry
    adaptive.decide_level = _localized_decide_level

    from src.content import teaching_policy
    original_teaching_decision = teaching_policy.decide_misconception_action
    def _localized_teaching_decision(*args, **kwargs):
        decision = original_teaching_decision(*args, **kwargs)
        reason = decision.reason
        for old, new in (
            ("补救时间预算已用完，先放一放", "Il tempo per il recupero è terminato: riprenderemo questo punto più tardi."),
            ("层补救仍未通过，记入误区清单，课后复核", " livelli di recupero non sono bastati: lo inseriamo nei punti da rivedere."),
            ("学生自述没听懂：先澄清再答同一问", "Il passaggio non è chiaro: lo spiego di nuovo e poi riproviamo."),
            ("未命中有标注的误区：先澄清学生的理解，再答一次", "Chiarisco il ragionamento e poi riproviamo."),
            ("两轮未命中且无法定位误区，记入复核清单", "Non riesco ancora a individuare l'errore: lo segno per una revisione."),
            ("针对误区定向重讲：", "Riprendiamo il concetto partendo dall'errore: "),
            ("换一种讲法，并用平行题复核迁移", "Provo una spiegazione diversa e una domanda simile per verificare il trasferimento."),
        ):
            reason = reason.replace(old, new)
        decision.reason = reason
        return decision
    teaching_policy.decide_misconception_action = _localized_teaching_decision
    from src.content import beats
    beats.BEAT_LABEL = {
        "hook": "Domanda iniziale", "analogy": "Analogia", "poe": "Prevedi il risultato",
        "define": "Definizione", "derive": "Ragionamento", "worked_example": "Esempio svolto",
        "contrast": "Confronto", "counterexample": "Controesempio", "apply": "Applicazione",
        "recap": "Riepilogo",
    }

    from src.content.document_parser import ParsedDocument
    def _figure_outline(self):
        return "\n".join(
            f"[{fig.figure_id}] pagina {fig.page}, {fig.width}x{fig.height}, "
            f"{fig.caption or '(senza didascalia)'}"
            for fig in self.figures
        )
    ParsedDocument.figures_outline = _figure_outline

    _install_italian_speech()

def _is_italian(text: str) -> bool:
    if LANGUAGE == "it":
        return True
    if LANGUAGE == "en":
        return False
    words = re.findall(r"[a-zàèéìòù']+", text.lower())
    italian = {"il", "lo", "la", "gli", "le", "di", "che", "per", "con", "una", "un", "del",
               "della", "sono", "come", "questo", "questa", "quindi", "perché", "non", "nel", "alla"}
    english = {"the", "and", "of", "to", "is", "are", "for", "with", "this", "that", "you",
               "from", "what", "which", "how", "can", "will", "their", "there"}
    return sum(w in italian for w in words) >= sum(w in english for w in words)

def _install_italian_speech() -> None:
    from src.tts import spoken_text as spoken
    from src.tts import engine as tts

    original_math = spoken._spoken_math
    spoken._COMMAND_WORDS = {
        r"\\cdot": " per ", r"\\times": " per ", r"\\in": " appartiene a ",
        r"\\infty": " infinito ", r"\\neq": " diverso da ",
        r"\\leq": " minore o uguale a ", r"\\geq": " maggiore o uguale a ",
        r"\\rightarrow": " tende a ", r"\\to": " tende a ",
        r"\\alpha": " alfa ", r"\\beta": " beta ", r"\\lambda": " lambda ",
        r"\\theta": " teta ", r"\\pi": " pi greco ", r"\\sum": " sommatoria ",
        r"\\int": " integrale ", r"\\sqrt": " radice quadrata ",
        r"\\quad": " ", r"\\,": " ", r"\\;": " ",
    }
    def _italian_math(tex: str) -> str:
        value = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"\1 fratto \2", tex)
        return original_math(value).replace(" 分之 ", " fratto ")
    spoken._spoken_math = _italian_math
    spoken.apply_pronunciation = lambda text: text

    original_duration = spoken.estimate_duration_ms
    def estimate_duration_ms(text: str, cjk_per_sec: float = 4.2, latin_per_sec: float = 6.8) -> int:
        return original_duration(text, cjk_per_sec=cjk_per_sec, latin_per_sec=latin_per_sec)
    spoken.estimate_duration_ms = estimate_duration_ms
    tts.estimate_duration_ms = estimate_duration_ms

    class EdgeTtsItalianEngine(tts.EdgeTtsEngine):
        def __init__(self, zh_voice: str = "zh-CN-XiaoxiaoNeural", en_voice: str = "en-US-AriaNeural"):
            super().__init__(zh_voice=zh_voice, en_voice=os.getenv("TTS_VOICE_EN", en_voice))
            self.it_voice = os.getenv("TTS_VOICE_IT", "it-IT-ElsaNeural")

        async def synthesize(self, text: str, out_stem: str, speed: float = 1.0):
            import edge_tts
            spoken_text = spoken.to_spoken(text)
            cjk, latin = spoken.count_chars(spoken_text)
            voice = self.zh_voice if cjk else (self.it_voice if _is_italian(text) else self.en_voice)
            rate = f"{int(round((speed - 1.0) * 100)):+d}%"
            mp3_path = out_stem + ".mp3"
            communicate = edge_tts.Communicate(spoken_text, voice, rate=rate)
            end_100ns = 0
            words = []
            with open(mp3_path, "wb") as audio_file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_file.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        end_100ns = max(end_100ns, chunk["offset"] + chunk["duration"])
                        words.append((chunk.get("text", ""), int(chunk["offset"] / 10_000)))
            duration_ms = int(end_100ns / 10_000) + 250 if end_100ns else int(spoken.estimate_duration_ms(spoken_text) / speed)
            marks = tts._marks_from_words(text, words, duration_ms)
            return tts.TtsResult(mp3_path, duration_ms, cjk, latin, self.name, marks=marks)

    tts.EdgeTtsEngine = EdgeTtsItalianEngine
