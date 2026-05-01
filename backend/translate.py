"""
Translation layer for the Vedic Astrology App.

Uses deep-translator's GoogleTranslator (free, no API key) to translate
the user-facing prose into the requested language. Translations are cached
in-memory so the same text is never translated twice.

Performance: a thread pool runs many translation calls in parallel so a
full chart can be translated in seconds rather than minutes.
"""

from __future__ import annotations
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Set

from deep_translator import GoogleTranslator


# Language code -> (display name, Google Translate code)
LANGUAGES = {
    "en":     ("English",   "en"),
    "ml":     ("Malayalam", "ml"),
    "ta":     ("Tamil",     "ta"),
    "kn":     ("Kannada",   "kn"),
    "te":     ("Telugu",    "te"),
    "hi":     ("Hindi",     "hi"),
    "mr":     ("Marathi",   "mr"),
    "gu":     ("Gujarati",  "gu"),
    "fr":     ("French",    "fr"),
    "es":     ("Spanish",   "es"),
    "ar":     ("Arabic",    "ar"),
    "zh-CN":  ("Mandarin",  "zh-CN"),
    "de":     ("German",    "de"),
}

# in-memory translation cache: (text, lang) -> translated_text
_cache: Dict[tuple, str] = {}


def _translate_one(text: str, lang: str) -> str:
    if not text or not text.strip() or lang == "en":
        return text
    key = (text, lang)
    if key in _cache:
        return _cache[key]
    try:
        result = GoogleTranslator(source="en", target=lang).translate(text)
        if not result:
            result = text
    except Exception:
        result = text
    _cache[key] = result
    return result


def _translate_batch(strings: Set[str], lang: str, max_workers: int = 16) -> None:
    """Translate many distinct strings in parallel and populate the cache.
    Skips strings already in cache."""
    if lang == "en":
        return
    pending = [s for s in strings if s and s.strip() and (s, lang) not in _cache]
    if not pending:
        return

    def _do(s):
        try:
            r = GoogleTranslator(source="en", target=lang).translate(s)
            return s, (r or s)
        except Exception:
            return s, s

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        for src, tgt in ex.map(_do, pending):
            _cache[(src, lang)] = tgt


# ---- Recursive walk ------------------------------------------------------

# Keys whose values must NEVER be translated (proper nouns, codes, numbers,
# IDs that other code or the UI cross-references).
_SKIP_KEYS = {
    "name", "date", "time", "place", "latitude", "longitude", "timezone",
    "tz_offset_hours", "value_degrees", "longitude", "degree_in_sign",
    "sign_index", "house", "lagna_sign_index", "pada", "nakshatra_pada",
    "retrograde", "code", "lord", "start", "end", "years", "ayanamsa",
    "dignity",
    # Astrology proper-nouns (translating breaks cross-references)
    "sign", "planet_name", "nakshatra", "nakshatra_lord", "lagna_sign",
    "varga_name", "language",
}

_TRANSLATABLE_KEYS = {"title", "subtitle", "paragraph", "chart"}


def _collect_strings(obj: Any, into: Set[str]) -> None:
    """Walk the payload and gather every string that should be translated."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in _SKIP_KEYS:
                continue
            if k in _TRANSLATABLE_KEYS and isinstance(v, str):
                into.add(v)
            elif k == "paragraphs" and isinstance(v, list):
                for s in v:
                    if isinstance(s, str):
                        into.add(s)
                    else:
                        _collect_strings(s, into)
            elif k == "predictions" and isinstance(v, list):
                for s in v:
                    if isinstance(s, str):
                        into.add(s)
            else:
                _collect_strings(v, into)
    elif isinstance(obj, list):
        for x in obj:
            _collect_strings(x, into)


def _apply_translations(obj: Any, lang: str) -> Any:
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in _SKIP_KEYS:
                out[k] = v
            elif k in _TRANSLATABLE_KEYS and isinstance(v, str):
                out[k] = _cache.get((v, lang), v)
            elif k == "paragraphs" and isinstance(v, list):
                out[k] = [
                    _cache.get((p, lang), p) if isinstance(p, str)
                    else _apply_translations(p, lang)
                    for p in v
                ]
            elif k == "predictions" and isinstance(v, list):
                out[k] = [
                    _cache.get((p, lang), p) if isinstance(p, str) else p
                    for p in v
                ]
            else:
                out[k] = _apply_translations(v, lang)
        return out
    if isinstance(obj, list):
        return [_apply_translations(x, lang) for x in obj]
    return obj


def translate_payload(obj: Any, lang: str) -> Any:
    """Translate every user-facing string in the API response (parallel + cached)."""
    if lang == "en" or lang not in LANGUAGES:
        return obj

    strings: Set[str] = set()
    _collect_strings(obj, strings)
    _translate_batch(strings, lang)
    return _apply_translations(obj, lang)
