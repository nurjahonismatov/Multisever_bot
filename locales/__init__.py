"""
Localization system for MultiSaver Bot.
"""

import json
from pathlib import Path
from typing import Dict

LOCALES_DIR = Path(__file__).parent
SUPPORTED_LANGUAGES = ("uz", "en", "ru")
DEFAULT_LANGUAGE = "en"

_cache: Dict[str, dict] = {}


def _load_locale(lang: str) -> dict:
    """Load a locale file into cache."""
    if lang not in SUPPORTED_LANGUAGES:
        lang = DEFAULT_LANGUAGE
    if lang in _cache:
        return _cache[lang]
    path = LOCALES_DIR / f"{lang}.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        _cache[lang] = data
        return data
    except Exception:
        if lang != DEFAULT_LANGUAGE:
            return _load_locale(DEFAULT_LANGUAGE)
        return {}


def get_text(key: str, lang: str = DEFAULT_LANGUAGE, **kwargs) -> str:
    """
    Get translated text by key.
    Supports simple {placeholder} formatting.
    """
    data = _load_locale(lang)
    text = data.get(key, _load_locale(DEFAULT_LANGUAGE).get(key, key))
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, ValueError):
            pass
    return text
