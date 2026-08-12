from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.session import get_db
from app.schemas.analysis import (
    AnalysisListItem,
    AnalysisResponse,
    AnalyzeRequest,
    AnalyzeUrlRequest,
)
from app.services.demo_data import list_demos
from app.services.fact_checker import AnalysisError, FactCheckService
from app.services.source_credibility import extract_domain, score_source

router = APIRouter(prefix="/api")
svc = FactCheckService()


def _session_id(x_session_id: str | None = Header(default=None)) -> str:
    value = (x_session_id or "").strip()
    if not value or len(value) > 64:
        return "anonymous"
    return value


@router.get("/health")
async def health():
    settings = get_settings()
    return {
        "ok": True,
        "service": "truthlens",
        "gemini": settings.gemini_enabled,
        "model": settings.gemini_model if settings.gemini_enabled else None,
        "demo_mode": (not settings.gemini_enabled) or settings.demo_mode == "always",
    }


@router.get("/demos")
async def demos():
    return {"items": list_demos()}


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    payload: AnalyzeRequest,
    db: Session = Depends(get_db),
    session_id: str = Depends(_session_id),
):
    try:
        if payload.demo_id:
            return await svc.analyze_text(
                db, text="", session_id=session_id, demo_id=payload.demo_id
            )
        if payload.url and not payload.text:
            return await svc.analyze_url(db, url=payload.url, session_id=session_id)
        if payload.url and payload.text:
            return await svc.analyze_text(
                db,
                text=payload.text,
                session_id=session_id,
                url=payload.url,
                page_context=payload.page_context,
                input_type="extension" if payload.extension else "text",
            )
        if payload.text:
            # Treat a lone URL pasted into the text box as a URL analysis
            stripped = payload.text.strip()
            if stripped.startswith(("http://", "https://")) and " " not in stripped and "\n" not in stripped:
                return await svc.analyze_url(db, url=stripped, session_id=session_id)
            return await svc.analyze_text(
                db,
                text=payload.text,
                session_id=session_id,
                page_context=payload.page_context,
                input_type="extension" if payload.extension else "text",
            )
        raise AnalysisError("Paste a claim, enter a URL, or choose a demo analysis.")
    except AnalysisError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.post("/analyze/url", response_model=AnalysisResponse)
async def analyze_url(
    payload: AnalyzeUrlRequest,
    db: Session = Depends(get_db),
    session_id: str = Depends(_session_id),
):
    try:
        return await svc.analyze_url(db, url=payload.url, session_id=session_id)
    except AnalysisError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.post("/analyze/image", response_model=AnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
    caption: str | None = Form(default=None),
    db: Session = Depends(get_db),
    session_id: str = Depends(_session_id),
):
    data = await file.read()
    try:
        return await svc.analyze_image(
            db,
            image_bytes=data,
            filename=file.filename or "screenshot",
            content_type=file.content_type or "application/octet-stream",
            session_id=session_id,
            caption=caption,
        )
    except AnalysisError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: str, db: Session = Depends(get_db)):
    result = svc.get_analysis(db, analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="We could not find that analysis.")
    return result


@router.get("/history", response_model=list[AnalysisListItem])
async def history(
    db: Session = Depends(get_db),
    session_id: str = Depends(_session_id),
):
    return svc.list_history(db, session_id)


@router.get("/sources/{analysis_id}")
async def sources(analysis_id: str, db: Session = Depends(get_db)):
    result = svc.get_analysis(db, analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="We could not find that analysis.")
    collected = []
    for claim in result.claims:
        collected.extend(claim.supporting_sources)
        collected.extend(claim.contradicting_sources)
    return {
        "analysis_id": analysis_id,
        "source_reliability": result.source_reliability,
        "sources": collected,
    }


@router.get("/credibility")
async def credibility(url: str):
    if not url:
        raise HTTPException(status_code=400, detail="Provide a URL to score.")
    data = score_source(url)
    data["input_domain"] = extract_domain(url)
    return data


@router.get("/learn")
async def learn():
    return {
        "modules": [
            {
                "id": "clickbait",
                "title": "Clickbait",
                "hook": "Curiosity first, facts later.",
                "summary": "Headlines that withhold the point, use ALL CAPS, or promise a secret are designed to travel — not to inform.",
                "tells": ["You won’t believe…", "Share before they take this down", "What they don’t want you to know"],
                "check": "Read past the headline. If the article never delivers the promised revelation, it was bait.",
            },
            {
                "id": "fake-stats",
                "title": "Fake statistics",
                "hook": "A number is not evidence.",
                "summary": "Invented percentages, missing sample sizes, and charts without axes are common in viral posts.",
                "tells": ["97% of doctors… with no study", "Graph with no source", "“Studies show” and no citation"],
                "check": "Find the original dataset or paper. If you cannot, do not repeat the number.",
            },
            {
                "id": "manipulated-images",
                "title": "Manipulated images",
                "hook": "Seeing is no longer believing.",
                "summary": "Crops, clones, and composite photos can place a real person in a fake scene.",
                "tells": ["Mismatched shadows", "Repeating patterns", "A photo “from today” that is years old"],
                "check": "Reverse-image search the picture. Look for the earliest publication.",
            },
            {
                "id": "deepfakes",
                "title": "Deepfakes",
                "hook": "A familiar face can say anything now.",
                "summary": "Synthetic video and audio can imitate a public figure with increasing fluency.",
                "tells": ["Odd blinking or teeth", "Audio slightly out of sync", "Posted only on unverified channels"],
                "check": "Wait for the person’s official channel or an established newsroom to confirm.",
            },
            {
                "id": "headlines",
                "title": "Misleading headlines",
                "hook": "The study said “associated.” The headline said “cures.”",
                "summary": "Even real articles sometimes oversell a finding in the title.",
                "tells": ["Cures / proves / stunning", "A hedge buried in paragraph 12", "Correlation sold as cause"],
                "check": "Read the abstract or the official release, not only the headline.",
            },
            {
                "id": "quotes",
                "title": "Out-of-context quotes",
                "hook": "The words are real. The meaning is not.",
                "summary": "A clipped sentence can reverse the speaker’s point.",
                "tells": ["Ellipses in a viral card", "No date or audience", "Quote cards with no link"],
                "check": "Find the full speech, interview, or paper and read the surrounding lines.",
            },
            {
                "id": "fake-experts",
                "title": "Fake experts",
                "hook": "A white coat is not a credential.",
                "summary": "Misinformation often borrows the look of authority: lab coats, seals, “institute” names.",
                "tells": ["Unnamed “top doctors”", "Institutes that exist only as a Facebook page", "Wrong specialty for the claim"],
                "check": "Search the person and the institution independently. Look for a real affiliation.",
            },
            {
                "id": "confirmation-bias",
                "title": "Confirmation bias",
                "hook": "We share what we already believe.",
                "summary": "The most effective misinformation agrees with the reader. That feeling of recognition is not evidence.",
                "tells": ["You felt sure before you clicked", "You only checked sources you like", "Comments say “I knew it”"],
                "check": "Actively look for a high-quality source that would change your mind if it were true.",
            },
        ]
    }
