"""Google Gemini adapter. The only LLM provider in this MVP."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from app.config import get_settings

logger = logging.getLogger(__name__)

SYSTEM_INSTRUCTION = """You are TruthLens, an evidence-based misinformation analyst.

Rules you must follow:
1. Never claim absolute truth. Use cautious language such as "available evidence supports" or "available evidence strongly contradicts".
2. Never invent sources, URLs, studies, statistics, quotes, authors, or publication dates.
3. Only refer to evidence that is provided in the user message. If evidence is missing, mark claims unverified.
4. Distinguish fact, opinion, prediction, satire, unverified claim, misleading statement, and false statement.
5. Detect manipulation: sensational headlines, fear, clickbait, missing context, cherry-picked statistics, fake quotes, false causality, out-of-context statements.
6. Do not treat blogs or social posts as authoritative.
7. Return ONLY valid JSON that matches the requested schema.
"""


class GeminiUnavailable(RuntimeError):
    """Raised when Gemini cannot be used (missing key, quota, network, parse)."""

    def __init__(self, public_message: str, detail: str = "") -> None:
        super().__init__(public_message)
        self.public_message = public_message
        self.detail = detail


class GeminiService:
    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.gemini_api_key
        self.model = settings.gemini_model or "gemini-2.5-flash"
        self._client = None

    @property
    def enabled(self) -> bool:
        return get_settings().gemini_enabled

    def _get_client(self):
        if self._client is None:
            try:
                from google import genai
            except ImportError as exc:  # pragma: no cover
                raise GeminiUnavailable(
                    "The AI verification service is temporarily unavailable. Please try again.",
                    detail="google-genai is not installed",
                ) from exc
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    async def generate_json(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        image_bytes: bytes | None = None,
        mime_type: str = "image/jpeg",
    ) -> dict[str, Any]:
        if not self.enabled:
            raise GeminiUnavailable(
                "Live AI analysis is running in demo mode. You can still try a sample case, or add a Gemini API key for a full check."
            )

        try:
            from google.genai import types
        except ImportError as exc:
            raise GeminiUnavailable(
                "The AI verification service is temporarily unavailable. Please try again.",
                detail=str(exc),
            ) from exc

        client = self._get_client()
        contents: Any
        if image_bytes:
            contents = [
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ]
        else:
            contents = prompt

        try:
            response = await client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=temperature,
                    response_mime_type="application/json",
                    max_output_tokens=4096,
                ),
            )
        except Exception as exc:  # noqa: BLE001
            raise self._map_error(exc) from exc

        text = getattr(response, "text", None) or ""
        if not text and getattr(response, "candidates", None):
            try:
                text = response.candidates[0].content.parts[0].text
            except Exception:  # noqa: BLE001
                text = ""
        return self._parse_json(text)

    async def extract_claims(self, content: str) -> dict[str, Any]:
        prompt = f"""Extract the major factual claims from the content below.

Return JSON with this shape:
{{
  "content_kind": "fact|opinion|prediction|satire|unverified_claim|misleading_statement|false_statement",
  "claims": [
    {{"claim": "standalone factual sentence", "claim_type": "fact|opinion|prediction|satire|unverified_claim"}}
  ],
  "manipulation_signals": ["short label", "..."],
  "search_queries": ["short web search query 1", "query 2"]
}}

Extract 1 to 5 claims. Rewrite each as a standalone checkable statement.
If the content is mostly opinion or satire, say so in content_kind.

CONTENT:
\"\"\"{content[:12000]}\"\"\""""
        return await self.generate_json(prompt, temperature=0.1)

    async def analyze_with_evidence(
        self,
        content: str,
        claims: list[str],
        evidence: list[dict[str, Any]],
        source_meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        evidence_block = json.dumps(evidence, ensure_ascii=False, indent=2) if evidence else "[]"
        meta_block = json.dumps(source_meta or {}, ensure_ascii=False)
        claims_block = json.dumps(claims, ensure_ascii=False, indent=2)
        prompt = f"""Analyze the submitted content using ONLY the retrieved evidence.

Submitted content:
\"\"\"{content[:10000]}\"\"\"

Extracted claims:
{claims_block}

Retrieved evidence (do not invent additional sources):
{evidence_block}

Source metadata (may be empty):
{meta_block}

Return JSON with EXACTLY this shape:
{{
  "overall_verdict": "likely_reliable|needs_verification|potentially_misleading|likely_false",
  "confidence": 0,
  "risk_level": "low|medium|high",
  "summary": "2-4 sentence explanation in plain language",
  "content_type": "fact|opinion|prediction|satire|unverified_claim|misleading_statement|false_statement",
  "recommendation": "safe_to_share|verify_before_sharing|do_not_share",
  "recommendation_text": "one or two sentences for a non-technical reader",
  "manipulation_signals": ["..."],
  "explanations": ["3 to 5 short reasons"],
  "claims": [
    {{
      "claim": "the claim",
      "verdict": "supported|partially_supported|unverified|misleading|false",
      "confidence": 0,
      "explanation": "why, referring only to provided evidence",
      "claim_type": "fact|opinion|prediction|satire|unverified_claim|misleading_statement|false_statement",
      "supporting_evidence_urls": [],
      "contradicting_evidence_urls": []
    }}
  ]
}}

Guidance:
- likely_reliable: major claims match high-quality evidence without exaggeration.
- needs_verification: insufficient evidence, or a mix that cannot be resolved.
- potentially_misleading: a kernel of truth is stretched, decontextualized, or overstated.
- likely_false: high-quality evidence clearly contradicts the central claim.
- confidence is an integer 0-100 reflecting evidence quality, not certainty about the universe.
- If evidence is thin, lower confidence and prefer needs_verification or unverified.
- Attach evidence by copying URLs exactly from the retrieved evidence list. Never invent URLs.
"""
        return await self.generate_json(prompt, temperature=0.15)

    async def extract_text_from_image(self, image_bytes: bytes, mime_type: str) -> dict[str, Any]:
        prompt = """Read all visible text in this image/screenshot.
Also describe any obvious visual manipulation if you see it (inconsistent fonts, cut edges, fake UI chrome).

Return JSON:
{
  "extracted_text": "full text transcript",
  "visible_source": "app or site if identifiable, else empty",
  "caption_or_headline": "main headline if any",
  "manipulation_notes": ["..."]
}
Do not invent text that is not visible."""
        return await self.generate_json(prompt, temperature=0.1, image_bytes=image_bytes, mime_type=mime_type)

    def _parse_json(self, text: str) -> dict[str, Any]:
        if not text or not text.strip():
            raise GeminiUnavailable(
                "The AI verification service returned an empty response. Please try again.",
                detail="empty response",
            )
        cleaned = text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            match = re.search(r"\{.*\}", cleaned, flags=re.S)
            if not match:
                raise GeminiUnavailable(
                    "The AI verification service returned an unreadable response. Please try again.",
                    detail="json parse failure",
                ) from exc
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError as exc2:
                raise GeminiUnavailable(
                    "The AI verification service returned an unreadable response. Please try again.",
                    detail="json parse failure",
                ) from exc2
        if not isinstance(data, dict):
            raise GeminiUnavailable(
                "The AI verification service returned an unreadable response. Please try again."
            )
        return data

    def _map_error(self, exc: Exception) -> GeminiUnavailable:
        message = str(exc).lower()
        logger.warning("Gemini error: %s", exc)
        if "api key" in message or "401" in message or "permission" in message or "unauthenticated" in message:
            return GeminiUnavailable(
                "The AI verification service is not configured correctly. Please try a demo analysis."
            )
        if "429" in message or "quota" in message or "rate" in message or "resource exhausted" in message:
            return GeminiUnavailable(
                "The AI verification service is busy right now. Please wait a moment and try again."
            )
        if "404" in message or "not found" in message or "not supported" in message:
            return GeminiUnavailable(
                "The configured AI model is unavailable. Please try again later."
            )
        if "timeout" in message or "timed out" in message or "network" in message or "connect" in message:
            return GeminiUnavailable(
                "The AI verification service is temporarily unavailable. Please try again."
            )
        return GeminiUnavailable(
            "The AI verification service is temporarily unavailable. Please try again."
        )


class AIService:
    """Provider-agnostic façade. MVP delegates entirely to GeminiService."""

    def __init__(self) -> None:
        self.provider = GeminiService()

    @property
    def enabled(self) -> bool:
        return self.provider.enabled

    async def extract_claims(self, content: str) -> dict[str, Any]:
        return await self.provider.extract_claims(content)

    async def analyze_with_evidence(self, *args, **kwargs) -> dict[str, Any]:
        return await self.provider.analyze_with_evidence(*args, **kwargs)

    async def extract_text_from_image(self, image_bytes: bytes, mime_type: str) -> dict[str, Any]:
        return await self.provider.extract_text_from_image(image_bytes, mime_type)
