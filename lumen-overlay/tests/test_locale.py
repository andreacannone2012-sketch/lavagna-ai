from virgola_lumen.locale import LANGUAGE, _LANGUAGE_RULE, _is_italian, _prompt


def test_language_detection_handles_italian_and_english():
    assert _is_italian("La funzione cresce perché il valore cambia con la variabile.")
    assert not _is_italian("The function grows because the value changes with the variable.")


def test_localized_prompt_overrides_chinese_language_instruction():
    prompt = _prompt("用中文输出 JSON，只输出 JSON。")
    assert "Non generare mai cinese" in prompt
    assert "scrivi nella lingua della lezione" in prompt
    assert "restituisci esclusivamente JSON" in prompt


def test_active_language_setting_is_injected_into_prompt():
    assert f"IMPOSTAZIONE ATTIVA: {LANGUAGE}" in _LANGUAGE_RULE
