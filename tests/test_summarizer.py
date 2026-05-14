from datetime import datetime, timezone
import unittest

from real_estate_news_summary.summarizer import NewsItem, format_summary, summarize_items


class SummarizerTest(unittest.TestCase):
    def test_summarizes_real_estate_items(self):
        items = [
            NewsItem(
                title="서울 아파트 전세 가격 상승세 지속",
                link="https://example.com/1",
                source="테스트뉴스",
                published_at=datetime(2026, 5, 14, tzinfo=timezone.utc),
                description="금리 인하 기대와 입주 물량 감소로 전세 수요가 늘었다.",
            ),
            NewsItem(
                title="재건축 규제 완화에 주택 공급 기대 확대",
                link="https://example.com/2",
                source="부동산일보",
                published_at=datetime(2026, 5, 13, tzinfo=timezone.utc),
                description="서울 주요 단지에서 재건축 사업 속도가 빨라지고 있다.",
            ),
        ]

        summary = summarize_items(items, max_items=2, max_points=2)

        self.assertIn("부동산 뉴스 2건", summary.headline)
        self.assertLessEqual(len(summary.key_points), 2)
        self.assertIn("전세", summary.top_keywords)
        self.assertEqual(len(summary.items), 2)

    def test_formats_markdown(self):
        summary = summarize_items(
            [NewsItem(title="아파트 매매 거래 증가", link="https://example.com", source="테스트")],
            max_items=1,
            max_points=1,
        )

        rendered = format_summary(summary)

        self.assertTrue(rendered.startswith("# "))
        self.assertIn("## 참고 기사", rendered)
        self.assertIn("[아파트 매매 거래 증가](https://example.com)", rendered)


if __name__ == "__main__":
    unittest.main()
