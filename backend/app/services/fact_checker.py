"""End-to-end misinformation analysis pipeline."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.analysis import Analysis, AnalysisClaim, AnalysisSource
from app.schemas.analysis import AnalysisResponse, ClaimResult, EvidenceItem, SourceReliability
from app.services.claim_extractor import detect_manipulation, split_claims
from app.services.demo_data import DISCLAIMER, get_demo_case, match_demo_by_text
from app.services.evidence_service import EvidenceService
from app.services.gemini_service import AIService, GeminiUnavailable
from app.services.source_credibility import extract_domain, score_source
from app.services.url_fetcher import UrlFetchError, fetch_url

logger = logging.getLogger(__name__)

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/gif": "gif",
}


class AnalysisError(ValueError):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


class FactCheckService:
    def __init__(self) -> None:
        self.ai = AIService()
        self.evidence = EvidenceService()

    async def analyze_text(
        self,
        db: Session,
        *,
        text: str,
        session_id: str,
        url: str | None = None,
        page_context: str | None = None,
        demo_id: str | None = None,
        input_type: str = "text",
        source_title: str | None = None,
        source_meta: dict | None = None,
    ) -> AnalysisResponse:
        text = (text or "").strip()
        if demo_id:
            demo = get_demo_case(demo_id)
            if not demo:
                raise AnalysisError("Unknown demo analysis.")
            return self._persist_payload(db, demo, session_id=session_id)

        if not text:
            raise AnalysisError("Please paste a claim, article, or URL to check.")
        if len(text) < 12:
            raise AnalysisError("That input is too short to analyze. Add a full claim or paragraph.")

        # Exact / keyword demo match is always available so judges can reproduce cases.
        demo = match_demo_by_text(text)
        settings = get_settings()
        if demo and not self.ai.enabled:
            return self._persist_payload(db, demo, session_id=session_id)

        combined = text
        if page_context:
            combined = f"{text}\n\nPage context:\n{page_context[:4000]}"

        try:
            payload = await self._live_pipeline(
                content=combined,
                input_type=input_type,
                source_url=url,
                source_title=source_title,
                source_meta=source_meta,
            )
        except GeminiUnavailable as exc:
            if demo:
                return self._persist_payload(db, demo, session_id=session_id)
            if settings.demo_mode != "never":
                # Heuristic fallback so the product still works without a key / on API failure
                payload = self._heuristic_pipeline(
                    content=combined,
                    input_type=input_type,
                    source_url=url,
                    source_title=source_title,
                    notice=exc.public_message,
                )
            else:
                raise AnalysisError(exc.public_message, status_code=503) from exc

        return self._persist_payload(db, payload, session_id=session_id)

    async def analyze_url(self, db: Session, *, url: str, session_id: str) -> AnalysisResponse:
        demo = match_demo_by_text(url)
        try:
            page = await fetch_url(url)
        except UrlFetchError as exc:
            if demo:
                return self._persist_payload(db, demo, session_id=session_id)
            raise AnalysisError(str(exc)) from exc

        body = page["text"]
        if len(body) < 40:
            raise AnalysisError("We could not extract enough readable text from that page.")

        meta = {
            "url": page["url"],
            "title": page["title"],
            "site_name": page["site_name"],
            "author": page["author"],
            "published_at": page["published_at"],
            "domain": extract_domain(page["url"]),
        }
        return await self.analyze_text(
            db,
            text=f"{page['title']}\n\n{body}" if page["title"] else body,
            session_id=session_id,
            url=page["url"],
            input_type="url",
            source_title=page["title"] or None,
            source_meta=meta,
        )

    async def analyze_image(
        self,
        db: Session,
        *,
        image_bytes: bytes,
        filename: str,
        content_type: str,
        session_id: str,
        caption: str | None = None,
    ) -> AnalysisResponse:
        if content_type not in ALLOWED_IMAGE_TYPES:
            raise AnalysisError("Please upload a JPG, PNG, WEBP, or GIF screenshot.")
        max_bytes = get_settings().max_upload_mb * 1024 * 1024
        if len(image_bytes) > max_bytes:
            raise AnalysisError(f"That file is too large. The limit is {get_settings().max_upload_mb} MB.")
        if len(image_bytes) < 100:
            raise AnalysisError("That file does not look like a valid image.")

        extracted = ""
        notes: list[str] = []
        if self.ai.enabled:
            try:
                vision = await self.ai.extract_text_from_image(image_bytes, content_type)
                extracted = (vision.get("extracted_text") or "").strip()
                notes = list(vision.get("manipulation_notes") or [])
                headline = vision.get("caption_or_headline") or ""
                if headline and headline not in extracted:
                    extracted = f"{headline}\n{extracted}".strip()
            except GeminiUnavailable:
                extracted = ""

        if not extracted:
            if caption and len(caption.strip()) >= 12:
                extracted = caption.strip()
            else:
                raise AnalysisError(
                    "We could not read text from that image. "
                    "Add a Gemini API key for screenshot analysis, or paste the text instead."
                )

        if notes:
            extracted = extracted + "\n\nVisible presentation notes: " + "; ".join(notes[:4])

        return await self.analyze_text(
            db,
            text=extracted,
            session_id=session_id,
            input_type="image",
            source_title=filename,
        )

    async def _live_pipeline(
        self,
        *,
        content: str,
        input_type: str,
        source_url: str | None,
        source_title: str | None,
        source_meta: dict | None,
    ) -> dict[str, Any]:
        extraction = await self.ai.extract_claims(content)
        raw_claims = extraction.get("claims") or []
        claim_texts = []
        for item in raw_claims:
            if isinstance(item, str) and item.strip():
                claim_texts.append(item.strip())
            elif isinstance(item, dict) and item.get("claim"):
                claim_texts.append(str(item["claim"]).strip())
        if not claim_texts:
            claim_texts = split_claims(content)

        queries = extraction.get("search_queries") or claim_texts
        evidence = await self.evidence.gather([str(q) for q in queries], extra_query=source_title)

        analysis = await self.ai.analyze_with_evidence(
            content=content,
            claims=claim_texts,
            evidence=evidence,
            source_meta=source_meta,
        )

        evidence_by_url = {e.get("url"): e for e in evidence if e.get("url")}
        claims_out: list[dict[str, Any]] = []
        for claim in analysis.get("claims") or []:
            if not isinstance(claim, dict):
                continue
            supporting = self._map_urls(claim.get("supporting_evidence_urls") or [], evidence_by_url, "supporting")
            contradicting = self._map_urls(
                claim.get("contradicting_evidence_urls") or [], evidence_by_url, "contradicting"
            )
            claims_out.append(
                {
                    "claim": claim.get("claim") or "",
                    "verdict": _safe_claim_verdict(claim.get("verdict")),
                    "confidence": _clamp_int(claim.get("confidence"), 50),
                    "explanation": claim.get("explanation") or "",
                    "claim_type": _safe_kind(claim.get("claim_type")),
                    "supporting_sources": supporting,
                    "contradicting_sources": contradicting,
                }
            )
        if not claims_out:
            claims_out = [
                {
                    "claim": c,
                    "verdict": "unverified",
                    "confidence": 45,
                    "explanation": "The model did not return a structured verdict for this claim.",
                    "claim_type": "unverified_claim",
                    "supporting_sources": [],
                    "contradicting_sources": [],
                }
                for c in claim_texts[:3]
            ]

        # Attach leftover evidence as context on the first claim so nothing retrieved is dropped silently
        used = {
            s["url"]
            for c in claims_out
            for s in (c["supporting_sources"] + c["contradicting_sources"])
            if s.get("url")
        }
        leftovers = [e for e in evidence if e.get("url") and e["url"] not in used]
        if leftovers and claims_out:
            for item in leftovers[:3]:
                claims_out[0]["supporting_sources"].append({**item, "stance": "context"})

        reliability = None
        if source_url:
            reliability = score_source(
                source_url,
                title=source_title or "",
                has_author=bool((source_meta or {}).get("author")),
                has_date=bool((source_meta or {}).get("published_at")),
            )
            if source_meta and source_meta.get("site_name"):
                reliability["name"] = source_meta["site_name"]

        signals = list(analysis.get("manipulation_signals") or extraction.get("manipulation_signals") or [])
        signals.extend(detect_manipulation(content))
        signals = _dedupe(signals)[:8]

        return {
            "id": str(uuid.uuid4()),
            "overall_verdict": _safe_verdict(analysis.get("overall_verdict")),
            "confidence": _clamp_int(analysis.get("confidence"), 60),
            "risk_level": _safe_risk(analysis.get("risk_level")),
            "summary": analysis.get("summary") or "We reviewed the submitted content and the available evidence.",
            "content_type": _safe_kind(analysis.get("content_type") or extraction.get("content_kind")),
            "recommendation": _safe_reco(analysis.get("recommendation")),
            "recommendation_text": analysis.get("recommendation_text")
            or "Verify important details with primary sources before sharing.",
            "manipulation_signals": signals,
            "explanations": list(analysis.get("explanations") or [])[:5],
            "source_reliability": reliability,
            "claims": claims_out,
            "input_type": input_type,
            "input_preview": content[:400],
            "source_url": source_url,
            "source_title": source_title,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "demo": False,
            "status": "completed",
            "disclaimer": DISCLAIMER,
        }

    def _heuristic_pipeline(
        self,
        *,
        content: str,
        input_type: str,
        source_url: str | None,
        source_title: str | None,
        notice: str,
    ) -> dict[str, Any]:
        claims = split_claims(content)
        signals = detect_manipulation(content)
        strong_false_hints = any(
            k in content.lower()
            for k in ("5g", "flat earth", "microchip in vaccine", "chemtrail")
        )
        if "completely prevents" in content.lower() or "miracle" in content.lower():
            verdict = "potentially_misleading"
            risk = "medium"
            reco = "do_not_share"
            conf = 72
        elif strong_false_hints and signals:
            verdict = "likely_false"
            risk = "high"
            reco = "do_not_share"
            conf = 70
        elif signals:
            verdict = "needs_verification"
            risk = "medium"
            reco = "verify_before_sharing"
            conf = 58
        else:
            verdict = "needs_verification"
            risk = "medium"
            reco = "verify_before_sharing"
            conf = 52

        reliability = None
        if source_url:
            reliability = score_source(source_url, title=source_title or "")

        claim_payloads = [
            {
                "claim": c,
                "verdict": "unverified",
                "confidence": conf,
                "explanation": (
                    "Live model analysis was unavailable, so this claim was not fully classified. "
                    "Treat it as unverified until you check a primary source."
                ),
                "claim_type": "unverified_claim",
                "supporting_sources": [],
                "contradicting_sources": [],
            }
            for c in claims[:4]
        ]

        return {
            "id": str(uuid.uuid4()),
            "overall_verdict": verdict,
            "confidence": conf,
            "risk_level": risk,
            "summary": (
                f"{notice} We still scanned the wording for manipulation patterns and split out "
                "checkable claims. Evidence retrieval without the model is limited, so treat this as a first pass."
            ),
            "content_type": "unverified_claim",
            "recommendation": reco,
            "recommendation_text": "Verify this with a primary source such as a government, university, or established news desk before sharing.",
            "manipulation_signals": signals,
            "explanations": [
                "A full Gemini analysis was not available for this request.",
                "Claims were extracted locally from sentence structure.",
                "No sources were invented. Search independently before sharing.",
            ]
            + ([f"Detected: {s}" for s in signals[:2]]),
            "source_reliability": reliability,
            "claims": claim_payloads,
            "input_type": input_type,
            "input_preview": content[:400],
            "source_url": source_url,
            "source_title": source_title,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "demo": False,
            "status": "completed",
            "disclaimer": DISCLAIMER,
        }

    def _map_urls(self, urls: list, catalog: dict[str, dict], stance: str) -> list[dict[str, Any]]:
        mapped = []
        for url in urls:
            if not isinstance(url, str) or url not in catalog:
                continue
            item = dict(catalog[url])
            item["stance"] = stance
            mapped.append(item)
        return mapped

    def _persist_payload(self, db: Session, payload: dict[str, Any], *, session_id: str) -> AnalysisResponse:
        # Always mint a new id so repeated demo runs do not collide.
        analysis_id = str(uuid.uuid4())
        created = payload.get("created_at") or datetime.now(timezone.utc).isoformat()
        row = Analysis(
            id=analysis_id,
            session_id=session_id or "anonymous",
            input_type=payload.get("input_type") or "text",
            input_text=payload.get("input_preview") or "",
            source_url=payload.get("source_url"),
            source_title=payload.get("source_title"),
            overall_verdict=payload.get("overall_verdict") or "needs_verification",
            confidence=int(payload.get("confidence") or 50),
            risk_level=payload.get("risk_level") or "medium",
            summary=payload.get("summary") or "",
            recommendation=payload.get("recommendation") or "verify_before_sharing",
            recommendation_text=payload.get("recommendation_text") or "",
            content_type=payload.get("content_type") or "unverified_claim",
            manipulation_signals=json.dumps(payload.get("manipulation_signals") or []),
            explanations=json.dumps(payload.get("explanations") or []),
            source_reliability=json.dumps(payload.get("source_reliability") or {}),
            status="completed",
            demo=1 if payload.get("demo") else 0,
        )
        db.add(row)
        db.flush()

        for claim in payload.get("claims") or []:
            claim_id = str(uuid.uuid4())
            crow = AnalysisClaim(
                id=claim_id,
                analysis_id=analysis_id,
                claim=claim.get("claim") or "",
                verdict=claim.get("verdict") or "unverified",
                confidence=int(claim.get("confidence") or 50),
                explanation=claim.get("explanation") or "",
                claim_type=claim.get("claim_type") or "unverified_claim",
            )
            db.add(crow)
            for src in claim.get("supporting_sources") or []:
                db.add(_source_row(analysis_id, claim_id, src, default_stance="supporting"))
            for src in claim.get("contradicting_sources") or []:
                db.add(_source_row(analysis_id, claim_id, src, default_stance="contradicting"))

        db.commit()
        db.refresh(row)
        return row_to_response(row)

    def get_analysis(self, db: Session, analysis_id: str) -> AnalysisResponse | None:
        row = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        if not row:
            # Allow fetching canned demos by id without persistence
            for case in ("reliable-activity", "misleading-coffee", "false-5g"):
                demo = get_demo_case(case)
                if demo and demo["id"] == analysis_id:
                    return AnalysisResponse(**_normalize_response(demo))
            return None
        return row_to_response(row)

    def list_history(self, db: Session, session_id: str, limit: int = 40) -> list[dict[str, Any]]:
        q = db.query(Analysis).order_by(Analysis.created_at.desc())
        if session_id:
            q = q.filter(Analysis.session_id == session_id)
        rows = q.limit(limit).all()
        items = []
        for row in rows:
            preview = (row.input_text or "").replace("\n", " ")
            items.append(
                {
                    "id": row.id,
                    "date": row.created_at.isoformat() if row.created_at else "",
                    "claim": preview[:160] or (row.source_title or "Untitled check"),
                    "verdict": row.overall_verdict,
                    "confidence": row.confidence,
                    "source": row.source_title or extract_domain(row.source_url or "") or row.input_type,
                    "status": row.status,
                    "input_type": row.input_type,
                    "demo": bool(row.demo),
                }
            )
        return items


def _source_row(analysis_id: str, claim_id: str, src: dict, default_stance: str) -> AnalysisSource:
    return AnalysisSource(
        analysis_id=analysis_id,
        claim_id=claim_id,
        stance=src.get("stance") or default_stance,
        title=src.get("title") or "",
        publisher=src.get("publisher") or "",
        url=src.get("url") or "",
        published_at=src.get("published_at"),
        summary=src.get("summary") or "",
        credibility_score=float(src.get("credibility_score") or 70),
    )


def row_to_response(row: Analysis) -> AnalysisResponse:
    reliability_raw = _load_json(row.source_reliability, {})
    reliability = SourceReliability(**reliability_raw) if reliability_raw else None
    claims: list[ClaimResult] = []
    for crow in row.claims:
        supporting = []
        contradicting = []
        for s in crow.sources:
            item = EvidenceItem(
                title=s.title,
                publisher=s.publisher,
                url=s.url,
                published_at=s.published_at,
                summary=s.summary,
                credibility_score=s.credibility_score,
                stance=s.stance if s.stance in {"supporting", "contradicting", "context"} else "context",
            )
            if s.stance == "contradicting":
                contradicting.append(item)
            else:
                supporting.append(item)
        claims.append(
            ClaimResult(
                claim=crow.claim,
                verdict=_safe_claim_verdict(crow.verdict),
                confidence=crow.confidence,
                explanation=crow.explanation,
                claim_type=_safe_kind(crow.claim_type),
                supporting_sources=supporting,
                contradicting_sources=contradicting,
            )
        )
    return AnalysisResponse(
        id=row.id,
        overall_verdict=_safe_verdict(row.overall_verdict),
        confidence=row.confidence,
        risk_level=_safe_risk(row.risk_level),
        summary=row.summary,
        claims=claims,
        recommendation=_safe_reco(row.recommendation),
        recommendation_text=row.recommendation_text,
        content_type=_safe_kind(row.content_type),
        manipulation_signals=_load_json(row.manipulation_signals, []),
        explanations=_load_json(row.explanations, []),
        source_reliability=reliability,
        input_type=row.input_type,
        input_preview=row.input_text[:400] if row.input_text else "",
        source_url=row.source_url,
        source_title=row.source_title,
        created_at=row.created_at.isoformat() if row.created_at else datetime.now(timezone.utc).isoformat(),
        demo=bool(row.demo),
        status=row.status,
        disclaimer=DISCLAIMER,
    )


def _normalize_response(payload: dict) -> dict:
    payload = dict(payload)
    payload.setdefault("disclaimer", DISCLAIMER)
    payload.setdefault("status", "completed")
    return payload


def _load_json(raw: str | None, default):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def _clamp_int(value: Any, default: int) -> int:
    try:
        return max(0, min(100, int(value)))
    except (TypeError, ValueError):
        return default


def _safe_verdict(value: Any) -> str:
    allowed = {"likely_reliable", "needs_verification", "potentially_misleading", "likely_false"}
    v = str(value or "").lower().replace(" ", "_")
    return v if v in allowed else "needs_verification"


def _safe_claim_verdict(value: Any) -> str:
    allowed = {"supported", "partially_supported", "unverified", "misleading", "false"}
    v = str(value or "").lower().replace(" ", "_")
    return v if v in allowed else "unverified"


def _safe_risk(value: Any) -> str:
    v = str(value or "").lower()
    return v if v in {"low", "medium", "high"} else "medium"


def _safe_reco(value: Any) -> str:
    mapping = {
        "safe_to_share": "safe_to_share",
        "safe to share": "safe_to_share",
        "verify_before_sharing": "verify_before_sharing",
        "verify before sharing": "verify_before_sharing",
        "do_not_share": "do_not_share",
        "do not share": "do_not_share",
        "do_not_share_without_additional_verification": "do_not_share",
    }
    v = str(value or "").lower()
    return mapping.get(v, "verify_before_sharing")


def _safe_kind(value: Any) -> str:
    allowed = {
        "fact",
        "opinion",
        "prediction",
        "satire",
        "unverified_claim",
        "misleading_statement",
        "false_statement",
    }
    v = str(value or "").lower().replace(" ", "_")
    return v if v in allowed else "unverified_claim"


def _dedupe(items: list[str]) -> list[str]:
    seen = set()
    out = []
    for item in items:
        key = item.strip()
        if key and key not in seen:
            out.append(key)
            seen.add(key)
    return out
