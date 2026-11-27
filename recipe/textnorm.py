"""Text normalisation and verbatim-quote verification (D14)."""

from __future__ import annotations

import re
import unicodedata

_WS = re.compile(r"\s+")
_QUOTES = str.maketrans({"„": '"', "“": '"', "”": '"', "’": "'", "‘": "'", " ": " "})


def normalise(text: str) -> str:
    """NFC, unify quote characters and non-breaking spaces, collapse whitespace."""
    text = unicodedata.normalize("NFC", text).translate(_QUOTES)
    return _WS.sub(" ", text).strip()


def quote_found(quote: str, source_text: str) -> bool:
    """True if the quote appears verbatim (after whitespace/quote normalisation) in the source."""
    q = normalise(quote)
    return bool(q) and q in normalise(source_text)


HASHTAG_RE = re.compile(r"#[\wčćšžđČĆŠŽĐ]+", re.UNICODE)


def hashtags(text: str) -> list[str]:
    return HASHTAG_RE.findall(text)
