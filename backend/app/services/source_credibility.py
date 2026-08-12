"""Domain reputation and source credibility scoring.

This is a curated, conservative list. Unknown domains are treated as
unverified — never as authoritative evidence.
"""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class DomainProfile:
    name: str
    category: str
    score: int
    notes: str


# High-trust original / institutional sources
TRUSTED_DOMAINS: dict[str, DomainProfile] = {
    "who.int": DomainProfile("World Health Organization", "intergovernmental", 95, "Primary global health authority."),
    "cdc.gov": DomainProfile("U.S. CDC", "government", 94, "U.S. public health agency."),
    "nih.gov": DomainProfile("U.S. NIH", "government", 94, "U.S. medical research agency."),
    "cancer.gov": DomainProfile("National Cancer Institute", "government", 93, "U.S. cancer research institute."),
    "nasa.gov": DomainProfile("NASA", "government", 94, "U.S. space and earth science agency."),
    "noaa.gov": DomainProfile("NOAA", "government", 93, "U.S. climate and weather agency."),
    "epa.gov": DomainProfile("U.S. EPA", "government", 90, "U.S. environmental regulator."),
    "fda.gov": DomainProfile("U.S. FDA", "government", 92, "U.S. food and drug regulator."),
    "europa.eu": DomainProfile("European Union", "intergovernmental", 90, "Official EU institutions."),
    "ecdc.europa.eu": DomainProfile("ECDC", "intergovernmental", 92, "EU public health agency."),
    "un.org": DomainProfile("United Nations", "intergovernmental", 90, "Intergovernmental organization."),
    "ipcc.ch": DomainProfile("IPCC", "scientific", 95, "UN climate science body."),
    "nature.com": DomainProfile("Nature", "scientific", 93, "Peer-reviewed scientific publisher."),
    "science.org": DomainProfile("Science / AAAS", "scientific", 93, "Peer-reviewed scientific publisher."),
    "thelancet.com": DomainProfile("The Lancet", "scientific", 93, "Peer-reviewed medical journal."),
    "nejm.org": DomainProfile("NEJM", "scientific", 93, "Peer-reviewed medical journal."),
    "bmj.com": DomainProfile("The BMJ", "scientific", 92, "Peer-reviewed medical journal."),
    "pubmed.ncbi.nlm.nih.gov": DomainProfile("PubMed", "scientific", 92, "Index of biomedical literature."),
    "ncbi.nlm.nih.gov": DomainProfile("NCBI", "scientific", 92, "U.S. biomedical information."),
    "cochrane.org": DomainProfile("Cochrane", "scientific", 94, "Systematic evidence reviews."),
    "reuters.com": DomainProfile("Reuters", "news", 88, "Established wire service with corrections policy."),
    "apnews.com": DomainProfile("Associated Press", "news", 88, "Established cooperative news agency."),
    "bbc.com": DomainProfile("BBC", "news", 86, "Public-service broadcaster."),
    "bbc.co.uk": DomainProfile("BBC", "news", 86, "Public-service broadcaster."),
    "npr.org": DomainProfile("NPR", "news", 84, "U.S. public radio news."),
    "pbs.org": DomainProfile("PBS", "news", 84, "U.S. public broadcasting."),
    "theguardian.com": DomainProfile("The Guardian", "news", 80, "Established newspaper with corrections."),
    "nytimes.com": DomainProfile("The New York Times", "news", 82, "Established newspaper with corrections."),
    "washingtonpost.com": DomainProfile("The Washington Post", "news", 81, "Established newspaper."),
    "economist.com": DomainProfile("The Economist", "news", 82, "Established news magazine."),
    "factcheck.org": DomainProfile("FactCheck.org", "fact_check", 88, "Annenberg Public Policy Center."),
    "snopes.com": DomainProfile("Snopes", "fact_check", 80, "Independent fact-checking site."),
    "politifact.com": DomainProfile("PolitiFact", "fact_check", 82, "Poynter fact-checking project."),
    "fullfact.org": DomainProfile("Full Fact", "fact_check", 84, "UK independent fact checker."),
    "afp.com": DomainProfile("AFP", "news", 86, "Agence France-Presse."),
    "factcheck.afp.com": DomainProfile("AFP Fact Check", "fact_check", 86, "AFP fact-checking unit."),
    "wikipedia.org": DomainProfile("Wikipedia", "encyclopedia", 72, "Useful starting point; not a primary source."),
    "en.wikipedia.org": DomainProfile("Wikipedia", "encyclopedia", 72, "Useful starting point; not a primary source."),
    "ourworldindata.org": DomainProfile("Our World in Data", "research", 88, "Oxford-based research publication."),
    "harvard.edu": DomainProfile("Harvard University", "university", 90, "Research university."),
    "ox.ac.uk": DomainProfile("University of Oxford", "university", 90, "Research university."),
    "cam.ac.uk": DomainProfile("University of Cambridge", "university", 90, "Research university."),
    "mit.edu": DomainProfile("MIT", "university", 90, "Research university."),
    "stanford.edu": DomainProfile("Stanford University", "university", 90, "Research university."),
    "edu": DomainProfile("Academic institution", "university", 78, "Generally .edu domains vary; treat as secondary."),
}

LOW_TRUST_HINTS = (
    "blogspot.",
    "wordpress.com",
    "medium.com",
    "substack.com",
    "tumblr.com",
    "reddit.com",
    "x.com",
    "twitter.com",
    "facebook.com",
    "instagram.com",
    "tiktok.com",
    "youtube.com",
    "t.me",
    "telegram.",
    "4chan.org",
    "gab.com",
    "truthsocial.com",
)


def extract_domain(url: str) -> str:
    if not url:
        return ""
    raw = url if "://" in url else f"https://{url}"
    try:
        host = urlparse(raw).netloc.lower()
    except Exception:
        return ""
    if host.startswith("www."):
        host = host[4:]
    return host


def lookup_profile(domain: str) -> DomainProfile | None:
    if not domain:
        return None
    if domain in TRUSTED_DOMAINS:
        return TRUSTED_DOMAINS[domain]
    parts = domain.split(".")
    for i in range(len(parts) - 1):
        candidate = ".".join(parts[i:])
        if candidate in TRUSTED_DOMAINS:
            return TRUSTED_DOMAINS[candidate]
    if domain.endswith(".gov"):
        return DomainProfile("Government website", "government", 86, "Official government domain.")
    if domain.endswith(".edu"):
        return TRUSTED_DOMAINS["edu"]
    if domain.endswith(".int"):
        return DomainProfile("International organization", "intergovernmental", 84, "International treaty organization.")
    return None


def score_source(url: str, title: str = "", has_author: bool = False, has_date: bool = False) -> dict:
    domain = extract_domain(url)
    profile = lookup_profile(domain)
    score = 50
    reputation = "unknown"
    notes = "This source is not in our trusted-institution list. Treat it as unverified."

    if profile:
        score = profile.score
        reputation = profile.category
        notes = profile.notes
        name = profile.name
    else:
        name = domain or "Unknown source"
        if any(h in (domain or "") for h in LOW_TRUST_HINTS):
            score = 28
            reputation = "social_or_blog"
            notes = "Social media, blogs, and personal platforms are not treated as authoritative evidence."

    if has_author:
        score = min(100, score + 2)
    if has_date:
        score = min(100, score + 2)
    if title and any(w in title.lower() for w in ("shocking", "you won't believe", "doctors hate", "secret they")):
        score = max(10, score - 15)
        notes += " Headline language appears sensational."

    return {
        "name": name,
        "domain": domain,
        "reputation": reputation,
        "transparency": "high" if score >= 85 else "medium" if score >= 65 else "low",
        "citations": "typically cited" if score >= 85 else "varies",
        "author_information": "usually available" if has_author or score >= 80 else "unknown",
        "publication_date": "available" if has_date else "unknown",
        "originality": "often primary" if reputation in {"government", "scientific", "intergovernmental", "university"} else "often secondary",
        "reliability_score": int(score),
        "notes": notes,
    }


def is_authoritative(url: str) -> bool:
    profile = lookup_profile(extract_domain(url))
    return bool(profile and profile.score >= 80)
