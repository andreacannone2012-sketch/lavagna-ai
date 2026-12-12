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
        ("用中文", "scrivi nella lingua della lezione"),
        ("所有标注用中文", "tutte le etichette nella lingua della lezione"),
        ("中文标注", "etichette nella lingua della lezione"),
        ("中文短语", "brevi frasi nella lingua della lezione"),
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
