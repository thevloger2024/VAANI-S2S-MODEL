"""Hindi/Devanagari and Hinglish text normalization, entity detection, and spoken expansion."""
from __future__ import annotations

import re
import unicodedata

_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]")
_MULTI_SPACE_RE = re.compile(r"[ \t\r\f\v]+")
_MULTI_NL_RE = re.compile(r"\n{3,}")

_CURRENCY_RE = re.compile(r"(?:₹|Rs\.?|INR)\s*([0-9][0-9,]*(?:\.[0-9]+)?)")
_PERCENT_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*%")
_TIME_RE = re.compile(r"\b([01]?[0-9]|2[0-3]):([0-5][0-9])\b")
_DATE_RE = re.compile(r"\b([0-3]?[0-9])[/-]([01]?[0-9])[/-]([12][0-9]{3})\b")
_URL_RE = re.compile(r"https?://\S+")
_NUMBER_RE = re.compile(r"\b[0-9][0-9,]*(?:\.[0-9]+)?\b")
_OTP_PHONE_RE = re.compile(r"\b\d{4,12}\b")
_ACRONYM_RE = re.compile(r"\b[A-Z][A-Z0-9]{1,5}\b")

_HINDI_DIGITS_TRANS = str.maketrans("०१२३४५६७८९", "0123456789")

_HI_MONTHS = {
    1: "जनवरी",
    2: "फ़रवरी",
    3: "मार्च",
    4: "अप्रैल",
    5: "मई",
    6: "जून",
    7: "जुलाई",
    8: "अगस्त",
    9: "सितंबर",
    10: "अक्टूबर",
    11: "नवंबर",
    12: "दिसंबर",
}


def normalize_spoken_text(text: str) -> str:
    """Clean whitespace/zero-width chars while preserving Hindi matras, danda, and digits."""
    if not isinstance(text, str):
        raise ValueError("text must be a string.")
    cleaned = unicodedata.normalize("NFC", text)
    cleaned = _ZERO_WIDTH_RE.sub("", cleaned)
    lines = [_MULTI_SPACE_RE.sub(" ", line).strip() for line in cleaned.splitlines()]
    joined = "\n".join(lines)
    joined = _MULTI_NL_RE.sub("\n\n", joined).strip()
    return joined


def normalize_devanagari_digits(text: str) -> str:
    return text.translate(_HINDI_DIGITS_TRANS)


def extract_critical_entities(text: str) -> list[str]:
    """Detect high-impact spans (currency, dates, times, phones/OTPs, URLs, decimals)."""
    normalized = normalize_devanagari_digits(text)
    entities: list[str] = []
    for pattern in (_URL_RE, _CURRENCY_RE, _DATE_RE, _TIME_RE, _PERCENT_RE, _OTP_PHONE_RE):
        for match in pattern.finditer(normalized):
            span = match.group(0).strip()
            if span and span not in entities:
                entities.append(span)
    return entities


def expand_for_speech(
    text: str,
    *,
    language: str = "hi",
    pronunciation_overrides: dict[str, str] | None = None,
) -> str:
    """Expand symbols/acronyms into safer speakable form without altering numeric meaning."""
    spoken = normalize_spoken_text(text)
    spoken = normalize_devanagari_digits(spoken)

    if language == "hi":
        def _currency_sub(match: re.Match[str]) -> str:
            amount = match.group(1).replace(",", "")
            return f"{amount} रुपये"

        def _percent_sub(match: re.Match[str]) -> str:
            return f"{match.group(1)} प्रतिशत"

        def _date_sub(match: re.Match[str]) -> str:
            day = int(match.group(1))
            month = int(match.group(2))
            year = match.group(3)
            month_name = _HI_MONTHS.get(month)
            if month_name and 1 <= day <= 31:
                return f"{day} {month_name} {year}"
            return match.group(0)

        spoken = _CURRENCY_RE.sub(_currency_sub, spoken)
        spoken = _PERCENT_RE.sub(_percent_sub, spoken)
        spoken = _DATE_RE.sub(_date_sub, spoken)
    else:
        spoken = _CURRENCY_RE.sub(lambda m: f"{m.group(1).replace(',', '')} rupees", spoken)
        spoken = _PERCENT_RE.sub(lambda m: f"{m.group(1)} percent", spoken)

    if pronunciation_overrides:
        for token, replacement in pronunciation_overrides.items():
            pattern = re.compile(rf"\b{re.escape(token)}\b")
            spoken = pattern.sub(replacement, spoken)

    return _MULTI_SPACE_RE.sub(" ", spoken).strip()


def contains_high_impact_entity(text: str) -> bool:
    return bool(extract_critical_entities(text))
