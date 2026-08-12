"""Retrieve real evidence. Never invent URLs, studies, or citations."""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import quote_plus

import httpx

from app.services.source_credibility import score_source

logger = logging.getLogger(__name__)

WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
DDG = "https://api.duckduckgo.com/"


class EvidenceService:
    def __init__(self) -> None:
        self._timeout = 10.0

    async def gather(self, claims: list[str], extra_query: str | None = None) -> list[dict[str, Any]]:
        queries = list(dict.fromkeys([c for c in claims if c][:4]))
        if extra_query:
            queries.insert(0, extra_query[:180])

        evidence: list[dict[str, Any]] = []
        seen_urls: set[str] = set()

        for query in queries[:5]:
            for item in await self._wikipedia(query):
                if item["url"] in seen_urls:
                    continue
                seen_urls.add(item["url"])
                evidence.append(item)
            for item in await self._duckduckgo(query):
                if not item.get("url") or item["url"] in seen_urls:
                    continue
                seen_urls.add(item["url"])
                evidence.append(item)

        return evidence[:12]

    async def _wikipedia(self, query: str) -> list[dict[str, Any]]:
        params = {
            "action": "opensearch",
            "search": query[:180],
            "limit": 3,
            "namespace": 0,
            "format": "json",
        }
        try:
            async with httpx.AsyncClient(timeout=self._timeout, headers={"User-Agent": "TruthLens/1.0"}) as client:
                resp = await client.get(WIKI_API, params=params)
                resp.raise_for_status()
                data = resp.json()
        except Exception as exc:  # noqa: BLE001
            logger.info("Wikipedia search failed: %s", exc)
            return []

        titles = data[1] if isinstance(data, list) and len(data) > 1 else []
        urls = data[3] if isinstance(data, list) and len(data) > 3 else []
        results: list[dict[str, Any]] = []
        for title, url in list(zip(titles, urls))[:2]:
            summary = await self._wiki_summary(title)
            cred = score_source(url, title=title, has_author=False, has_date=True)
            results.append(
                {
                    "title": title,
                    "publisher": "Wikipedia",
                    "url": url,
                    "published_at": None,
                    "summary": summary or f"Wikipedia article matching “{query}”. Treat as a starting point, not a primary source.",
                    "credibility_score": cred["reliability_score"],
                    "stance": "context",
                    "query": query,
                }
            )
        return results

    async def _wiki_summary(self, title: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=self._timeout, headers={"User-Agent": "TruthLens/1.0"}) as client:
                resp = await client.get(WIKI_SUMMARY.format(title=quote_plus(title.replace(" ", "_"))))
                if resp.status_code != 200:
                    return ""
                extract = resp.json().get("extract") or ""
                return extract[:400]
        except Exception:  # noqa: BLE001
            return ""

    async def _duckduckgo(self, query: str) -> list[dict[str, Any]]:
        params = {"q": query[:180], "format": "json", "no_html": 1, "skip_disambig": 1}
        try:
            async with httpx.AsyncClient(timeout=self._timeout, headers={"User-Agent": "TruthLens/1.0"}) as client:
                resp = await client.get(DDG, params=params)
                resp.raise_for_status()
                data = resp.json()
        except Exception as exc:  # noqa: BLE001
            logger.info("DuckDuckGo search failed: %s", exc)
            return []

        items: list[dict[str, Any]] = []
        abstract = (data.get("AbstractText") or "").strip()
        abstract_url = data.get("AbstractURL") or ""
        abstract_source = data.get("AbstractSource") or ""
        if abstract and abstract_url:
            cred = score_source(abstract_url, title=abstract_source, has_date=False)
            items.append(
                {
                    "title": data.get("Heading") or abstract_source or "Reference",
                    "publisher": abstract_source or score_source(abstract_url)["name"],
                    "url": abstract_url,
                    "published_at": None,
                    "summary": abstract[:400],
                    "credibility_score": cred["reliability_score"],
                    "stance": "context",
                    "query": query,
                }
            )

        for topic in (data.get("RelatedTopics") or [])[:4]:
            if not isinstance(topic, dict) or "FirstURL" not in topic:
                continue
            text = topic.get("Text") or ""
            url = topic.get("FirstURL") or ""
            if not url:
                continue
            cred = score_source(url, title=text[:80])
            items.append(
                {
                    "title": text.split(" - ", 1)[0][:180] or url,
                    "publisher": cred["name"],
                    "url": url,
                    "published_at": None,
                    "summary": text[:400],
                    "credibility_score": cred["reliability_score"],
                    "stance": "context",
                    "query": query,
                }
            )
        return items
