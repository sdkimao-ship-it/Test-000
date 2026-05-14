"""Command-line interface for real estate news summaries."""

from __future__ import annotations

import argparse
import sys

from .fetcher import default_feed_urls, fetch_news
from .summarizer import format_summary, summarize_items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="RSS에서 부동산 뉴스를 수집해 한국어 Markdown 요약을 출력합니다.",
    )
    parser.add_argument(
        "--query",
        action="append",
        help="검색할 뉴스 키워드입니다. 여러 번 지정할 수 있습니다. 기본값은 한국 부동산 관련 키워드입니다.",
    )
    parser.add_argument(
        "--feed-url",
        action="append",
        help="직접 사용할 RSS URL입니다. 지정하면 --query 기본 피드를 대신 사용합니다.",
    )
    parser.add_argument("--limit", type=int, default=10, help="요약에 사용할 최대 기사 수입니다. 기본값: 10")
    parser.add_argument("--points", type=int, default=5, help="핵심 요약 문장 수입니다. 기본값: 5")
    parser.add_argument("--timeout", type=float, default=10.0, help="피드 요청 제한 시간(초)입니다. 기본값: 10")
    parser.add_argument("--output", help="결과를 저장할 Markdown 파일 경로입니다. 생략하면 표준 출력으로 표시합니다.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.feed_url:
        urls = args.feed_url
    elif args.query:
        urls = default_feed_urls(args.query)
    else:
        urls = default_feed_urls()

    try:
        items = fetch_news(urls, timeout=args.timeout)
    except Exception as exc:  # noqa: BLE001 - CLI should show a concise user-facing error.
        print(f"뉴스를 가져오지 못했습니다: {exc}", file=sys.stderr)
        return 1

    summary = summarize_items(items, max_items=max(args.limit, 1), max_points=max(args.points, 1))
    rendered = format_summary(summary)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(rendered)
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
