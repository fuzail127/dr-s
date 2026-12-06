"""English and Arabic text normalisation and term matching for the deterministic screens."""
import re

_DIACRITICS = re.compile("[ؐ-ًؚ-ٰٟـ]")  # tashkeel, superscript alef, tatweel
_ALEF = re.compile("[آأإٱ]")  # آ أ إ ٱ  ->  ا


def normalise(s: str) -> str:
    s = _DIACRITICS.sub("", s.casefold()).replace("’", "'")
    s = _ALEF.sub("ا", s)
    return (s.replace("ى", "ي")   # ى -> ي
             .replace("ة", "ه")   # ة -> ه
             .replace("ؤ", "و")   # ؤ -> و
             .replace("ئ", "ي"))  # ئ -> ي


def has_term(text_norm: str, term: str) -> bool:
    """English terms match at a word start ("swell" matches "swelling"). Arabic terms match
    anywhere, because Arabic attaches prefixes such as ال, و and ب to words."""
    if term.isascii():
        return re.search(r"\b" + re.escape(term), text_norm) is not None
    return term in text_norm


def match_pattern(text_norm: str, pattern: list[list[str]]) -> list[str] | None:
    """A pattern is a list of term groups; every group must match. Returns the matched terms."""
    matched = []
    for group in pattern:
        hit = next((t for t in group if has_term(text_norm, t)), None)
        if hit is None:
            return None
        matched.append(hit)
    return matched


def first_match(text: str, patterns: list[list[list[str]]]) -> list[str] | None:
    text_norm = normalise(text or "")
    for p in patterns:
        m = match_pattern(text_norm, p)
        if m:
            return m
    return None
