"""Fetch and lightly extract readable text from a public URL."""

from __future__ import annotations

import re
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

MAX_TEXT_CHARS = 8000
BLOCKED_SCHEMES = {"file", "ftp", "javascript", "data"}
PRIVATE_HOST_HINTS = (
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "::1",
    "169.254.",
    "10.",
    "192.168.",
)


class UrlFetchError(ValueError):
    pass


def _is_safe_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise UrlFetchError("Only http and https URLs are supported.")
    host = (parsed.hostname or "").lower()
    if not host or host.endswith(".local"):
        raise UrlFetchError("That URL cannot be fetched.")
    if host in {"localhost", "127.0.0.1", "0.0.0.0", "::1"}:
        raise UrlFetchError("Local addresses cannot be fetched.")
    if host.startswith(("10.", "192.168.", "169.254.")):
        raise UrlFetchError("Private network addresses cannot be fetched.")
    # 172.16.0.0 – 172.31.255.255
    if host.startswith("172."):
        try:
            second = int(host.split(".")[1])
            if 16 <= second <= 31:
                raise UrlFetchError("Private network addresses cannot be fetched.")
        except (IndexError, ValueError):
            pass


def _clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_TEXT_CHARS]


def extract_readable(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "svg", "iframe", "form"]):
        tag.decompose()

    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        title = og["content"].strip()

    description = ""
    md = soup.find("meta", attrs={"name": "description"}) or soup.find(
        "meta", property="og:description"
    )
    if md and md.get("content"):
        description = md["content"].strip()

    site_name = ""
    og_site = soup.find("meta", property="og:site_name")
    if og_site and og_site.get("content"):
        site_name = og_site["content"].strip()

    author = ""
    author_meta = soup.find("meta", attrs={"name": "author"})
    if author_meta and author_meta.get("content"):
        author = author_meta["content"].strip()

    published = ""
    time_tag = soup.find("meta", property="article:published_time") or soup.find("time")
    if time_tag:
        published = (time_tag.get("content") or time_tag.get("datetime") or time_tag.get_text() or "").strip()

    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    paragraphs = [p for p in paragraphs if len(p) > 40]
    body = " ".join(paragraphs[:25])
    if not body:
        body = soup.get_text(" ", strip=True)

    text = _clean_text(" ".join(part for part in (title, description, body) if part))
    return {
        "url": url,
        "title": title[:400],
        "site_name": site_name,
        "author": author,
        "published_at": published[:64],
        "text": text,
    }


async def fetch_url(url: str) -> dict:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    _is_safe_url(url)

    headers = {
        "User-Agent": "TruthLens/1.0 (+https://truthlens.local; verification bot)",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=12.0) as client:
            response = await client.get(url, headers=headers)
    except httpx.TimeoutException as exc:
        raise UrlFetchError("The website took too long to respond.") from exc
    except httpx.RequestError as exc:
        raise UrlFetchError("We could not reach that website.") from exc

    if response.status_code >= 400:
        raise UrlFetchError(f"The website returned an error ({response.status_code}).")

    content_type = response.headers.get("content-type", "")
    if "html" not in content_type and "text" not in content_type and content_type:
        raise UrlFetchError("That URL does not look like a readable web page.")

    return extract_readable(response.text, str(response.url))
