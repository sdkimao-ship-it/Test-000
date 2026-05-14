import unittest

from real_estate_news_summary.fetcher import google_news_rss_url, html_to_text, parse_rss


RSS = """
<rss version="2.0">
  <channel>
    <item>
      <title>서울 아파트 뉴스</title>
      <link>https://example.com/a</link>
      <description>&lt;b&gt;전세&lt;/b&gt; 가격 관련 기사입니다.</description>
      <pubDate>Thu, 14 May 2026 09:00:00 GMT</pubDate>
      <source>테스트신문</source>
    </item>
  </channel>
</rss>
""".encode("utf-8")


class FetcherTest(unittest.TestCase):
    def test_html_to_text(self):
        self.assertEqual(html_to_text("&lt;b&gt;전세&lt;/b&gt; 가격"), "전세 가격")

    def test_parse_rss(self):
        items = parse_rss(RSS)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "서울 아파트 뉴스")
        self.assertEqual(items[0].description, "전세 가격 관련 기사입니다.")
        self.assertEqual(items[0].source, "테스트신문")
        self.assertIsNotNone(items[0].published_at)

    def test_google_news_rss_url_encodes_query(self):
        url = google_news_rss_url("서울 아파트")

        self.assertIn("news.google.com/rss/search", url)
        self.assertIn("%EC%84%9C%EC%9A%B8", url)


if __name__ == "__main__":
    unittest.main()
