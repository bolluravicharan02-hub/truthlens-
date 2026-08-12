"""Lightweight claim splitting used when Gemini is unavailable."""

from __future__ import annotations

import re


CLICKBAIT_PATTERNS = (
    r"you won't believe",
    r"doctors hate",
    r"what they don't want",
    r"share before",
    r"taken down",
    r"leaked report",
    r"they don't want you to know",
    r"miracle cure",
    r"completely prevents",
    r"cures? cancer",
)

FEAR_WORDS = {
    "stunned",
    "shocking",
    "urgent",
    "hidden",
    "cover-up",
    "coverup",
    "banned",
    "secret",
    "explosive",
}


def split_claims(text: str, limit: int = 5) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    claims: list[str] = []
    for part in parts:
        sentence = part.strip(" \"'")
        if len(sentence) < 20:
            continue
        if _looks_like_claim(sentence):
            claims.append(sentence[:400])
        if len(claims) >= limit:
            break
    if not claims and cleaned:
        claims.append(cleaned[:400])
    return claims


def _looks_like_claim(sentence: str) -> bool:
    lower = sentence.lower()
    if any(w in lower for w in (" i think", "i feel", "in my opinion", "imo")):
        return False
    return bool(re.search(r"\b(is|are|was|were|will|can|cannot|prevents?|causes?|shows?|proves?|found|discovered)\b", lower))


def detect_manipulation(text: str) -> list[str]:
    lower = (text or "").lower()
    signals: list[str] = []
    if re.search(r"[A-Z]{5,}", text or "") and sum(1 for c in text if c.isupper()) > 20:
        signals.append("Heavy use of capital letters")
    for pat in CLICKBAIT_PATTERNS:
        if re.search(pat, lower):
            signals.append("Clickbait or urgency phrasing")
            break
    if any(w in lower for w in FEAR_WORDS):
        signals.append("Fear-based or sensational language")
    if "!" in (text or "") and (text or "").count("!") >= 2:
        signals.append("Exclamatory / hype punctuation")
    if re.search(r"\b(all|completely|never|always|guaranteed|100%)\b", lower):
        signals.append("Absolute wording that overstates evidence")
    # de-dupe preserving order
    seen = set()
    unique = []
    for s in signals:
        if s not in seen:
            unique.append(s)
            seen.add(s)
    return unique
