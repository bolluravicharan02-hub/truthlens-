import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return str(uuid.uuid4())


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    session_id: Mapped[str] = mapped_column(String(64), index=True, default="anonymous")
    input_type: Mapped[str] = mapped_column(String(32), default="text")
    input_text: Mapped[str] = mapped_column(Text, default="")
    source_url: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    source_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    image_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    overall_verdict: Mapped[str] = mapped_column(String(64), default="needs_verification")
    confidence: Mapped[int] = mapped_column(Integer, default=50)
    risk_level: Mapped[str] = mapped_column(String(32), default="medium")
    summary: Mapped[str] = mapped_column(Text, default="")
    recommendation: Mapped[str] = mapped_column(String(64), default="verify_before_sharing")
    recommendation_text: Mapped[str] = mapped_column(Text, default="")
    content_type: Mapped[str] = mapped_column(String(64), default="unverified_claim")
    manipulation_signals: Mapped[str] = mapped_column(Text, default="[]")
    explanations: Mapped[str] = mapped_column(Text, default="[]")
    source_reliability: Mapped[str] = mapped_column(Text, default="{}")
    status: Mapped[str] = mapped_column(String(32), default="completed")
    demo: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    claims: Mapped[list["AnalysisClaim"]] = relationship(
        "AnalysisClaim", back_populates="analysis", cascade="all, delete-orphan"
    )
    sources: Mapped[list["AnalysisSource"]] = relationship(
        "AnalysisSource", back_populates="analysis", cascade="all, delete-orphan"
    )


class AnalysisClaim(Base):
    __tablename__ = "analysis_claims"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    analysis_id: Mapped[str] = mapped_column(String(36), ForeignKey("analyses.id"), index=True)
    claim: Mapped[str] = mapped_column(Text)
    verdict: Mapped[str] = mapped_column(String(64), default="unverified")
    confidence: Mapped[int] = mapped_column(Integer, default=50)
    explanation: Mapped[str] = mapped_column(Text, default="")
    claim_type: Mapped[str] = mapped_column(String(64), default="unverified_claim")

    analysis: Mapped[Analysis] = relationship("Analysis", back_populates="claims")
    sources: Mapped[list["AnalysisSource"]] = relationship(
        "AnalysisSource", back_populates="claim", cascade="all, delete-orphan"
    )


class AnalysisSource(Base):
    __tablename__ = "analysis_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    analysis_id: Mapped[str] = mapped_column(String(36), ForeignKey("analyses.id"), index=True)
    claim_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("analysis_claims.id"), nullable=True)
    stance: Mapped[str] = mapped_column(String(32), default="context")  # supporting | contradicting | context
    title: Mapped[str] = mapped_column(String(500), default="")
    publisher: Mapped[str] = mapped_column(String(255), default="")
    url: Mapped[str] = mapped_column(String(2000), default="")
    published_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    summary: Mapped[str] = mapped_column(Text, default="")
    credibility_score: Mapped[float] = mapped_column(Float, default=70.0)

    analysis: Mapped[Analysis] = relationship("Analysis", back_populates="sources")
    claim: Mapped[AnalysisClaim | None] = relationship("AnalysisClaim", back_populates="sources")
