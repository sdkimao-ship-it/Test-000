"""Lightweight extractive summarization for real estate news."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime
import re


@dataclass(frozen=True)
class NewsItem:
    """One news entry collected from an RSS feed."""

    title: str
    link: str
    source: str = ""
    published_at: datetime | None = None
    description: str = ""


@dataclass(frozen=True)
class Summary:
    """Summarized output for a group of news items."""

    headline: str
    key_points: list[str]
    top_keywords: list[str]
    items: list[NewsItem]


REAL_ESTATE_KEYWORDS = {
    "부동산",
    "아파트",
    "주택",
    "매매",
    "전세",
    "월세",
    "분양",
    "청약",
    "재건축",
    "재개발",
    "대출",
    "금리",
    "공급",
    "집값",
    "실거래",
    "전월세",
    "임대차",
    "real",
    "estate",
    "housing",
    "mortgage",
    "rent",
}

STOPWORDS = {
    "그리고",
    "그러나",
    "대한",
    "관련",
    "이번",
    "오늘",
    "지난",
    "있는",
    "없는",
    "한다",
    "했다",
    "the",
    "and",
    "for",
    "with",
    "from",
    "that",
    "this",
    "real",
    "estate",
}

TOKEN_RE = re.compile(r"[가-힣A-Za-z0-9]{2,}")
SENTENCE_RE = re.compile(r"(?<=[.!?。！？])\s+|[\n\r]+")


def summarize_items(items: list[NewsItem], *, max_items: int = 10, max_points: int = 5) -> Summary:
    """Create an extractive Korean-friendly summary from RSS news items."""
    ranked_items = sorted(items, key=_item_sort_key, reverse=True)[:max_items]
    if not ranked_items:
        return Summary(
            headline="요약할 부동산 뉴스가 없습니다.",
            key_points=[],
            top_keywords=[],
            items=[],
        )

    corpus = " ".join(_item_text(item) for item in ranked_items)
    frequencies = _keyword_frequencies(corpus)
    top_keywords = [word for word, _ in frequencies.most_common(8)]

    candidates: list[tuple[float, str]] = []
    for item in ranked_items:
        sentence = _best_sentence(item, frequencies)
        if sentence:
            candidates.append((_score_text(sentence, frequencies), sentence))
    key_points = _deduplicate_sentences(
        [sentence for _, sentence in sorted(candidates, reverse=True)],
        limit=max_points,
    )

    headline = _build_headline(top_keywords, ranked_items)
    return Summary(headline=headline, key_points=key_points, top_keywords=top_keywords, items=ranked_items)


def _item_text(item: NewsItem) -> str:
    return f"{item.title}. {item.description}".strip()


def _item_sort_key(item: NewsItem) -> tuple[int, float]:
    timestamp = item.published_at.timestamp() if item.published_at else 0.0
    relevance = sum(1 for token in _tokens(_item_text(item)) if token in REAL_ESTATE_KEYWORDS)
    return relevance, timestamp


def _tokens(text: str) -> list[str]:
    return [match.group(0).lower() for match in TOKEN_RE.finditer(text)]


def _keyword_frequencies(text: str) -> Counter[str]:
    counter: Counter[str] = Counter()
    for token in _tokens(text):
        if token not in STOPWORDS and len(token) >= 2:
            counter[token] += 2 if token in REAL_ESTATE_KEYWORDS else 1
    return counter


def _sentences(text: str) -> list[str]:
    chunks = []
    for chunk in SENTENCE_RE.split(text):
        cleaned = " ".join(chunk.strip(" -–—\t").split())
        if cleaned:
            chunks.append(cleaned)
    return chunks or ([" ".join(text.split())] if text.strip() else [])


def _best_sentence(item: NewsItem, frequencies: Counter[str]) -> str:
    text = _item_text(item)
    sentences = _sentences(text)
    if not sentences:
        return ""
    best = max(sentences, key=lambda sentence: _score_text(sentence, frequencies))
    source_suffix = f" ({item.source})" if item.source else ""
    return f"{best}{source_suffix}"


def _score_text(text: str, frequencies: Counter[str]) -> float:
    tokens = _tokens(text)
    if not tokens:
        return 0.0
    score = sum(frequencies.get(token, 0) for token in tokens) / len(tokens)
    if any(token in REAL_ESTATE_KEYWORDS for token in tokens):
        score += 1.5
    return score


def _deduplicate_sentences(sentences: list[str], *, limit: int) -> list[str]:
    selected: list[str] = []
    seen_tokens: list[set[str]] = []
    for sentence in sentences:
        tokens = set(_tokens(sentence))
        if not tokens:
            continue
        duplicate = any(len(tokens & seen) / max(len(tokens | seen), 1) > 0.65 for seen in seen_tokens)
        if duplicate:
            continue
        selected.append(sentence)
        seen_tokens.append(tokens)
        if len(selected) >= limit:
            break
    return selected


def _build_headline(keywords: list[str], items: list[NewsItem]) -> str:
    if not keywords:
        return f"부동산 뉴스 {len(items)}건을 요약했습니다."
    keyword_text = ", ".join(keywords[:3])
    return f"부동산 뉴스 {len(items)}건의 핵심 키워드는 {keyword_text}입니다."


def format_summary(summary: Summary) -> str:
    """Render a summary as Markdown text."""
    lines = [f"# {summary.headline}", ""]
    if summary.top_keywords:
        lines.extend(["## 주요 키워드", ", ".join(summary.top_keywords), ""])
    if summary.key_points:
        lines.append("## 핵심 요약")
        lines.extend(f"- {point}" for point in summary.key_points)
        lines.append("")
    if summary.items:
        lines.append("## 참고 기사")
        for index, item in enumerate(summary.items, start=1):
            date = item.published_at.strftime("%Y-%m-%d %H:%M") if item.published_at else "날짜 없음"
            source = f" / {item.source}" if item.source else ""
            lines.append(f"{index}. [{item.title}]({item.link}) - {date}{source}")
    return "\n".join(lines).rstrip() + "\n"
