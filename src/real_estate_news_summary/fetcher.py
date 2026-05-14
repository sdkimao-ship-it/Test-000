"""RSS fetching utilities for real estate news."""

from __future__ import annotations

from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from typing import Iterable
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from .summarizer import NewsItem

DEFAULT_QUERIES = (
    "부동산 시장",
    "아파트 매매 전세 금리",
    "주택 공급 청약 재건축",
)


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text:
            self.parts.append(text)

    def text(self) -> str:
        return " ".join(self.parts)


def html_to_text(value: str | None) -> str:
    """Convert a small HTML fragment from an RSS feed into plain text."""
    if not value:
        return ""
    parser = _TextExtractor()
    parser.feed(unescape(value))
    return " ".join(parser.text().split())


def google_news_rss_url(query: str, *, language: str = "ko", region: str = "KR") -> str:
    """Build a Google News RSS URL for a keyword query."""
    encoded_query = quote_plus(query)
    return (
        "https://news.google.com/rss/search?"
        f"q={encoded_query}&hl={language}&gl={region}&ceid={region}:{language}"
    )


def default_feed_urls(queries: Iterable[str] = DEFAULT_QUERIES) -> list[str]:
    """Return default RSS feed URLs focused on Korean real estate news."""
    return [google_news_rss_url(query) for query in queries]


def fetch_feed(url: str, *, timeout: float = 10.0) -> bytes:
    """Download an RSS feed URL."""
    request = Request(
        url,
        headers={
            "User-Agent": "real-estate-news-summary/0.1 (+https://example.local)",
            "Accept": "application/rss+xml, application/xml;q=0.9, text/xml;q=0.8",
        },
    )
    with urlopen(request, timeout=timeout) as response:  # noqa: S310 - user-supplied RSS is intended.
        return response.read()


def parse_rss(data: bytes | str, *, source_url: str = "") -> list[NewsItem]:
    """Parse RSS or Atom data into de-duplicated news items."""
    root = ET.fromstring(data)
    entries = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    items: list[NewsItem] = []
    seen: set[str] = set()

    for entry in entries:
        title = _child_text(entry, "title")
        link = _child_text(entry, "link") or entry.attrib.get("href", "")
        if not link:
            atom_link = entry.find("{http://www.w3.org/2005/Atom}link")
            link = atom_link.attrib.get("href", "") if atom_link is not None else ""
        description = html_to_text(
            _child_text(entry, "description")
            or _child_text(entry, "summary")
            or _child_text(entry, "content")
        )
        published_text = _child_text(entry, "pubDate") or _child_text(entry, "published") or _child_text(entry, "updated")
        published_at = None
        if published_text:
            try:
                published_at = parsedate_to_datetime(published_text)
            except (TypeError, ValueError, IndexError):
                published_at = None
        source = html_to_text(_child_text(entry, "source")) or source_url
        item = NewsItem(
            title=html_to_text(title),
            link=link.strip(),
            source=source.strip(),
            published_at=published_at,
            description=description,
        )
        key = item.link or item.title
        if item.title and key not in seen:
            seen.add(key)
            items.append(item)
    return items


def _child_text(entry: ET.Element, tag_name: str) -> str:
    for child in list(entry):
        if child.tag.rsplit("}", 1)[-1] == tag_name:
            return child.text or ""
    return ""


def fetch_news(urls: Iterable[str], *, timeout: float = 10.0) -> list[NewsItem]:
    """Fetch and parse many RSS feeds, returning de-duplicated items."""
    all_items: list[NewsItem] = []
    seen: set[str] = set()
    for url in urls:
        for item in parse_rss(fetch_feed(url, timeout=timeout), source_url=url):
            key = item.link or item.title
            if key not in seen:
                seen.add(key)
                all_items.append(item)
    return all_items
