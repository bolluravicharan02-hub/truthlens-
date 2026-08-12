export type Verdict =
  | "likely_reliable"
  | "needs_verification"
  | "potentially_misleading"
  | "likely_false";

export type ClaimVerdict =
  | "supported"
  | "partially_supported"
  | "unverified"
  | "misleading"
  | "false";

export type RiskLevel = "low" | "medium" | "high";

export type Recommendation =
  | "safe_to_share"
  | "verify_before_sharing"
  | "do_not_share";

export interface EvidenceItem {
  title: string;
  publisher: string;
  url: string;
  published_at?: string | null;
  summary: string;
  credibility_score: number;
  stance: "supporting" | "contradicting" | "context";
}

export interface ClaimResult {
  claim: string;
  verdict: ClaimVerdict;
  confidence: number;
  explanation: string;
  claim_type: string;
  supporting_sources: EvidenceItem[];
  contradicting_sources: EvidenceItem[];
}

export interface SourceReliability {
  name: string;
  domain: string;
  reputation: string;
  transparency: string;
  citations: string;
  author_information: string;
  publication_date: string;
  originality: string;
  reliability_score: number;
  notes: string;
}

export interface Analysis {
  id: string;
  overall_verdict: Verdict;
  confidence: number;
  risk_level: RiskLevel;
  summary: string;
  claims: ClaimResult[];
  recommendation: Recommendation;
  recommendation_text: string;
  content_type: string;
  manipulation_signals: string[];
  explanations: string[];
  source_reliability?: SourceReliability | null;
  input_type: string;
  input_preview: string;
  source_url?: string | null;
  source_title?: string | null;
  created_at: string;
  demo: boolean;
  status: string;
  disclaimer: string;
}

export interface HistoryItem {
  id: string;
  date: string;
  claim: string;
  verdict: string;
  confidence: number;
  source: string;
  status: string;
  input_type: string;
  demo: boolean;
}

export interface DemoSummary {
  id: string;
  title: string;
  teaser: string;
  verdict: Verdict;
  input_preview: string;
}

export interface LearnModule {
  id: string;
  title: string;
  hook: string;
  summary: string;
  tells: string[];
  check: string;
}

export interface HealthStatus {
  ok: boolean;
  service: string;
  gemini: boolean;
  model: string | null;
  demo_mode: boolean;
}
