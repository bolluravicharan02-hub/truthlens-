"""Realistic sample analyses used for demo mode and seeded history."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone


DISCLAIMER = (
    "AI analysis can be wrong. Always verify important information using "
    "primary and authoritative sources. TruthLens does not claim absolute truth."
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


DEMO_CASES: dict[str, dict] = {
    "reliable-activity": {
        "id": "demo-reliable-activity",
        "demo_id": "reliable-activity",
        "input_type": "text",
        "input_preview": (
            "Regular physical activity reduces the risk of cardiovascular disease "
            "and can improve mental health, according to public health agencies."
        ),
        "source_url": None,
        "source_title": None,
        "overall_verdict": "likely_reliable",
        "confidence": 91,
        "risk_level": "low",
        "summary": (
            "The statement matches long-standing guidance from the World Health "
            "Organization and the U.S. Centers for Disease Control and Prevention. "
            "It is a well-supported public-health fact, not an exaggerated headline."
        ),
        "content_type": "fact",
        "recommendation": "safe_to_share",
        "recommendation_text": (
            "Evidence from major public-health agencies strongly supports this information. "
            "It is still wise to cite the original WHO or CDC pages when you share it."
        ),
        "manipulation_signals": [],
        "explanations": [
            "The claim is specific and matches wording used by WHO and CDC, rather than promising a miracle outcome.",
            "Cardiovascular-disease risk reduction from physical activity is supported by decades of observational and interventional research.",
            "The statement does not invent a study, statistic, or secret government finding.",
            "No fear-based or clickbait language was detected.",
        ],
        "source_reliability": {
            "name": "Public-health consensus (WHO / CDC)",
            "domain": "who.int",
            "reputation": "intergovernmental",
            "transparency": "high",
            "citations": "typically cited",
            "author_information": "usually available",
            "publication_date": "available",
            "originality": "often primary",
            "reliability_score": 94,
            "notes": "Guidance pages from WHO and CDC are primary public-health sources.",
        },
        "claims": [
            {
                "claim": "Regular physical activity reduces the risk of cardiovascular disease.",
                "verdict": "supported",
                "confidence": 94,
                "claim_type": "fact",
                "explanation": (
                    "WHO and CDC both state that insufficient physical activity increases "
                    "the risk of heart disease and stroke, and that regular activity lowers that risk."
                ),
                "supporting_sources": [
                    {
                        "title": "Physical activity — key facts",
                        "publisher": "World Health Organization",
                        "url": "https://www.who.int/news-room/fact-sheets/detail/physical-activity",
                        "published_at": "2024",
                        "summary": "WHO reports that regular physical activity helps prevent and manage cardiovascular disease, among other conditions.",
                        "credibility_score": 95,
                        "stance": "supporting",
                    },
                    {
                        "title": "Benefits of Physical Activity",
                        "publisher": "U.S. CDC",
                        "url": "https://www.cdc.gov/physical-activity-basics/benefits/index.html",
                        "published_at": "2024",
                        "summary": "CDC lists lower risk of cardiovascular disease among the established benefits of regular activity.",
                        "credibility_score": 94,
                        "stance": "supporting",
                    },
                ],
                "contradicting_sources": [],
            },
            {
                "claim": "Regular physical activity can improve mental health.",
                "verdict": "supported",
                "confidence": 88,
                "claim_type": "fact",
                "explanation": (
                    "Public-health agencies describe reduced symptoms of anxiety and depression "
                    "and better overall mental health as associated benefits of activity. "
                    "It is not a guaranteed cure for any specific mental illness."
                ),
                "supporting_sources": [
                    {
                        "title": "Physical activity — key facts",
                        "publisher": "World Health Organization",
                        "url": "https://www.who.int/news-room/fact-sheets/detail/physical-activity",
                        "published_at": "2024",
                        "summary": "WHO notes benefits for mental health, including reduced symptoms of depression and anxiety.",
                        "credibility_score": 95,
                        "stance": "supporting",
                    }
                ],
                "contradicting_sources": [],
            },
        ],
    },
    "misleading-coffee": {
        "id": "demo-misleading-coffee",
        "demo_id": "misleading-coffee",
        "input_type": "text",
        "input_preview": (
            "BREAKING: Scientists have discovered that drinking coffee COMPLETELY "
            "PREVENTS cancer. Doctors are stunned. Share before this gets taken down!"
        ),
        "source_url": None,
        "source_title": "Viral health headline (demo)",
        "overall_verdict": "potentially_misleading",
        "confidence": 87,
        "risk_level": "medium",
        "summary": (
            "Some observational studies have found associations between coffee and lower risk "
            "of certain cancers, but no credible health agency says coffee completely prevents cancer. "
            "The headline exaggerates mixed evidence and uses classic clickbait tactics."
        ),
        "content_type": "misleading_statement",
        "recommendation": "do_not_share",
        "recommendation_text": (
            "Reliable evidence contradicts the stronger claim. Sharing this headline would "
            "spread an exaggeration of what studies actually found."
        ),
        "manipulation_signals": [
            "Sensational / ALL-CAPS wording",
            "Absolute medical claim (“completely prevents”)",
            "Urgency and “share before it is taken down” framing",
            "Appeal to anonymous “scientists” and “doctors” without naming a study",
            "Missing context about study type and cancer types",
        ],
        "explanations": [
            "The word “completely prevents” is an absolute that medical evidence almost never supports.",
            "The National Cancer Institute states that coffee has been studied for many cancers, with mixed results — not a universal preventive.",
            "IARC/WHO classified coffee as not classifiable as to its carcinogenicity (Group 3) after previously studying it — that is not the same as “prevents cancer.”",
            "No named paper, journal, sample size, or cancer type is provided, which is a red flag for health clickbait.",
            "Emotional urgency (“share before this gets taken down”) is a common manipulation pattern, not a scientific communication style.",
        ],
        "source_reliability": {
            "name": "Unauthenticated viral headline",
            "domain": "",
            "reputation": "unknown",
            "transparency": "low",
            "citations": "none provided",
            "author_information": "unknown",
            "publication_date": "unknown",
            "originality": "unknown",
            "reliability_score": 22,
            "notes": "No identifiable publisher, author, or primary study was supplied with the claim.",
        },
        "claims": [
            {
                "claim": "Drinking coffee completely prevents cancer.",
                "verdict": "misleading",
                "confidence": 93,
                "claim_type": "misleading_statement",
                "explanation": (
                    "Available evidence does not support a universal preventive effect. "
                    "At most, some studies report lower risk for specific cancers; others find no effect. "
                    "“Completely prevents” is not a conclusion any major cancer agency endorses."
                ),
                "supporting_sources": [
                    {
                        "title": "Coffee and Cancer Risk (overview of mixed associations)",
                        "publisher": "National Cancer Institute",
                        "url": "https://www.cancer.gov/about-cancer/causes-prevention/risk/diet/coffee-fact-sheet",
                        "published_at": "2023",
                        "summary": "NCI reviews research on coffee and cancer. Findings vary by cancer type; coffee is not described as a cancer preventative.",
                        "credibility_score": 93,
                        "stance": "context",
                    }
                ],
                "contradicting_sources": [
                    {
                        "title": "Coffee drinking and cancer — IARC evaluation",
                        "publisher": "World Health Organization / IARC",
                        "url": "https://www.iarc.who.int/wp-content/uploads/2018/07/pr244_E.pdf",
                        "published_at": "2016",
                        "summary": "IARC concluded coffee is not classifiable as to its carcinogenicity to humans (Group 3). That is not evidence that coffee prevents cancer.",
                        "credibility_score": 95,
                        "stance": "contradicting",
                    },
                    {
                        "title": "Coffee and Cancer",
                        "publisher": "American Cancer Society",
                        "url": "https://www.cancer.org/cancer/risk-prevention/diet-physical-activity/coffee-and-cancer.html",
                        "published_at": "2023",
                        "summary": "ACS notes possible lower risk for some cancers and no clear increase for others — far from complete prevention.",
                        "credibility_score": 90,
                        "stance": "contradicting",
                    },
                ],
            },
            {
                "claim": "Scientists have just discovered this, and doctors are stunned.",
                "verdict": "unverified",
                "confidence": 78,
                "claim_type": "unverified_claim",
                "explanation": (
                    "No study, researcher, institution, or publication date is identified. "
                    "Anonymous-authority phrasing is a common marker of health misinformation."
                ),
                "supporting_sources": [],
                "contradicting_sources": [],
            },
        ],
    },
    "false-5g": {
        "id": "demo-false-5g",
        "demo_id": "false-5g",
        "input_type": "url",
        "input_preview": "Leaked report: 5G cell towers spread COVID-19 by weakening the immune system. Governments are hiding the truth.",
        "source_url": "https://example-unverified.invalid/5g-covid-leak",
        "source_title": "Leaked report: 5G towers spread COVID-19",
        "overall_verdict": "likely_false",
        "confidence": 96,
        "risk_level": "high",
        "summary": (
            "This claim has been repeatedly examined by health agencies and independent fact-checkers. "
            "COVID-19 is caused by the SARS-CoV-2 virus. There is no credible evidence that 5G radio waves "
            "spread the virus or that governments are concealing such a mechanism."
        ),
        "content_type": "false_statement",
        "recommendation": "do_not_share",
        "recommendation_text": (
            "Reliable evidence contradicts the major claims. Sharing this would spread a claim "
            "that public-health authorities have already rejected."
        ),
        "manipulation_signals": [
            "Conspiracy framing (“leaked”, “governments are hiding”)",
            "False causality (radio waves → viral disease)",
            "Fear-based language",
            "Unverifiable “leak” with no document, author, or archive",
        ],
        "explanations": [
            "Viruses spread through people — respiratory droplets, aerosols, and contact — not through radio spectrum used by mobile networks.",
            "WHO has stated that 5G mobile networks do not spread COVID-19.",
            "The “leaked report” is not attached, named, or archived, which is typical of fabricated authority.",
            "The same rumor circulated widely in 2020 and was debunked by multiple established news and health organizations.",
        ],
        "source_reliability": {
            "name": "Unverified example domain",
            "domain": "example-unverified.invalid",
            "reputation": "unknown",
            "transparency": "low",
            "citations": "none provided",
            "author_information": "unknown",
            "publication_date": "unknown",
            "originality": "unknown",
            "reliability_score": 12,
            "notes": "The domain is not a recognized news, scientific, or government publisher.",
        },
        "claims": [
            {
                "claim": "5G cell towers spread COVID-19.",
                "verdict": "false",
                "confidence": 97,
                "claim_type": "false_statement",
                "explanation": (
                    "COVID-19 is caused by SARS-CoV-2. Radio-frequency signals used by 5G do not carry the virus. "
                    "WHO and other health agencies have rejected this claim."
                ),
                "supporting_sources": [],
                "contradicting_sources": [
                    {
                        "title": "Coronavirus disease (COVID-19): 5G mobile networks and health",
                        "publisher": "World Health Organization",
                        "url": "https://www.who.int/news-room/questions-and-answers/item/5g-mobile-networks-and-health",
                        "published_at": "2020",
                        "summary": "WHO states that 5G mobile networks do not spread COVID-19 and viruses cannot travel on radio waves.",
                        "credibility_score": 95,
                        "stance": "contradicting",
                    },
                    {
                        "title": "5G mobile networks do not spread COVID-19",
                        "publisher": "Reuters Fact Check",
                        "url": "https://www.reuters.com/article/uk-factcheck-5g-coronavirus-idUSKBN215189",
                        "published_at": "2020",
                        "summary": "Reuters reviewed the claim and found no evidence that 5G technology spreads the coronavirus.",
                        "credibility_score": 88,
                        "stance": "contradicting",
                    },
                ],
            },
            {
                "claim": "5G weakens the immune system so that people catch COVID-19.",
                "verdict": "false",
                "confidence": 92,
                "claim_type": "false_statement",
                "explanation": (
                    "There is no established biomedical mechanism or authoritative review supporting "
                    "the idea that 5G exposure causes COVID-19 via immune suppression. "
                    "This is a speculative causal chain presented as fact."
                ),
                "supporting_sources": [],
                "contradicting_sources": [
                    {
                        "title": "Radiation: 5G mobile networks and health",
                        "publisher": "World Health Organization",
                        "url": "https://www.who.int/news-room/questions-and-answers/item/radiation-5g-mobile-networks-and-health",
                        "published_at": "2021",
                        "summary": "WHO reviews 5G and health concerns; it does not support claims that 5G causes viral disease or collapses immunity.",
                        "credibility_score": 95,
                        "stance": "contradicting",
                    }
                ],
            },
        ],
    },
}


DEMO_SUMMARIES = [
    {
        "id": "reliable-activity",
        "title": "Reliable public-health claim",
        "teaser": "Exercise and heart-disease risk — what agencies actually say.",
        "verdict": "likely_reliable",
        "input_preview": DEMO_CASES["reliable-activity"]["input_preview"],
    },
    {
        "id": "misleading-coffee",
        "title": "Misleading health headline",
        "teaser": "“Coffee completely prevents cancer” — a classic exaggeration.",
        "verdict": "potentially_misleading",
        "input_preview": DEMO_CASES["misleading-coffee"]["input_preview"],
    },
    {
        "id": "false-5g",
        "title": "False conspiracy claim",
        "teaser": "The 5G–COVID rumor, checked against WHO and Reuters.",
        "verdict": "likely_false",
        "input_preview": DEMO_CASES["false-5g"]["input_preview"],
    },
]


KEYWORD_ROUTES: list[tuple[tuple[str, ...], str]] = [
    (("5g", "covid"), "false-5g"),
    (("5g", "coronavirus"), "false-5g"),
    (("cell tower", "covid"), "false-5g"),
    (("coffee", "cancer"), "misleading-coffee"),
    (("coffee", "prevents"), "misleading-coffee"),
    (("physical activity", "cardiovascular"), "reliable-activity"),
    (("physical activity", "heart"), "reliable-activity"),
    (("exercise", "heart disease"), "reliable-activity"),
]


def get_demo_case(demo_id: str) -> dict | None:
    case = DEMO_CASES.get(demo_id)
    if not case:
        return None
    payload = deepcopy(case)
    payload["created_at"] = _now()
    payload["demo"] = True
    payload["status"] = "completed"
    payload["disclaimer"] = DISCLAIMER
    return payload


def match_demo_by_text(text: str) -> dict | None:
    blob = (text or "").lower()
    if not blob.strip():
        return None
    for keys, demo_id in KEYWORD_ROUTES:
        if all(k in blob for k in keys):
            return get_demo_case(demo_id)
    return None


def list_demos() -> list[dict]:
    return deepcopy(DEMO_SUMMARIES)
