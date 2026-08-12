from typing import List, Literal, Optional

from pydantic import BaseModel, Field, HttpUrl, field_validator


Verdict = Literal[
    "likely_reliable",
    "needs_verification",
    "potentially_misleading",
    "likely_false",
]

ClaimVerdict = Literal[
    "supported",
    "partially_supported",
    "unverified",
    "misleading",
    "false",
]

RiskLevel = Literal["low", "medium", "high"]

Recommendation = Literal[
    "safe_to_share",
    "verify_before_sharing",
    "do_not_share",
]

ContentKind = Literal[
    "fact",
    "opinion",
    "prediction",
    "satire",
    "unverified_claim",
    "misleading_statement",
    "false_statement",
]


class EvidenceItem(BaseModel):
    title: str
    publisher: str
    url: str = ""
    published_at: Optional[str] = None
    summary: str = ""
    credibility_score: float = 70
    stance: Literal["supporting", "contradicting", "context"] = "context"


class ClaimResult(BaseModel):
    claim: str
    verdict: ClaimVerdict = "unverified"
    confidence: int = Field(ge=0, le=100, default=50)
    explanation: str = ""
    claim_type: ContentKind = "unverified_claim"
    supporting_sources: List[EvidenceItem] = Field(default_factory=list)
    contradicting_sources: List[EvidenceItem] = Field(default_factory=list)


class SourceReliability(BaseModel):
    name: str = "Unknown source"
    domain: str = ""
    reputation: str = "unknown"
    transparency: str = "unknown"
    citations: str = "unknown"
    author_information: str = "unknown"
    publication_date: str = "unknown"
    originality: str = "unknown"
    reliability_score: int = Field(ge=0, le=100, default=50)
    notes: str = ""


class AnalyzeRequest(BaseModel):
    text: Optional[str] = Field(default=None, max_length=20000)
    url: Optional[str] = Field(default=None, max_length=2000)
    demo_id: Optional[str] = None
    page_context: Optional[str] = Field(default=None, max_length=8000)
    extension: bool = False

    @field_validator("text")
    @classmethod
    def strip_text(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        cleaned = v.strip()
        return cleaned or None


class AnalyzeUrlRequest(BaseModel):
    url: str = Field(..., max_length=2000)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        value = v.strip()
        if not value.startswith(("http://", "https://")):
            value = "https://" + value
        # Basic sanity
        if "." not in value.split("://", 1)[-1]:
            raise ValueError("Invalid URL")
        return value


class AnalyzeImageRequest(BaseModel):
    caption: Optional[str] = None


class AnalysisResponse(BaseModel):
    id: str
    overall_verdict: Verdict
    confidence: int
    risk_level: RiskLevel
    summary: str
    claims: List[ClaimResult]
    recommendation: Recommendation
    recommendation_text: str
    content_type: ContentKind = "unverified_claim"
    manipulation_signals: List[str] = Field(default_factory=list)
    explanations: List[str] = Field(default_factory=list)
    source_reliability: Optional[SourceReliability] = None
    input_type: str = "text"
    input_preview: str = ""
    source_url: Optional[str] = None
    source_title: Optional[str] = None
    created_at: str
    demo: bool = False
    status: str = "completed"
    disclaimer: str = (
        "AI analysis can be wrong. Always verify important information using "
        "primary and authoritative sources. TruthLens does not claim absolute truth."
    )


class AnalysisListItem(BaseModel):
    id: str
    date: str
    claim: str
    verdict: str
    confidence: int
    source: str
    status: str
    input_type: str
    demo: bool = False
