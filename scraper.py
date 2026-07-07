"""
Fetches recent news articles about a company.

Uses Google News' public RSS search feed, which is the most reliable
"free scraping" approach: it's a public, documented feed (no login,
no fragile HTML parsing of Google's search results page, and it
aggregates thousands of outlets automatically). Raw HTML scraping of
google.com/search is against Google's Terms of Service and breaks
constantly, so we deliberately avoid it.
"""

import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime


USER_AGENT = "Mozilla/5.0 (compatible; StockNewsMonitor/1.0)"


def _fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()


def fetch_google_news_rss(keyword: str, max_articles: int = 15) -> list:
    """Fetch recent articles mentioning `keyword` from Google News RSS."""
    query = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"

    try:
        raw = _fetch(url)
    except Exception as e:
        print(f"[scraper] Failed to fetch Google News RSS: {e}")
        return []

    articles = []
    try:
        root = ET.fromstring(raw)
        for item in root.findall(".//item")[:max_articles]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            source_el = item.find("source")
            source = source_el.text.strip() if source_el is not None and source_el.text else "Unknown"
            description = (item.findtext("description") or "").strip()

            articles.append(
                {
                    "title": title,
                    "url": link,
                    "published": pub_date,
                    "source": source,
                    "snippet": description,
                }
            )
    except ET.ParseError as e:
        print(f"[scraper] Failed to parse RSS feed: {e}")

    return articles


def fetch_all(keyword: str, max_articles: int = 15) -> list:
    """Entry point: gather articles from all configured sources.
    Currently: Google News RSS. Add more free RSS sources here later,
    e.g. Yahoo Finance RSS, Reuters RSS, MoneyControl RSS, etc.
    """
    articles = fetch_google_news_rss(keyword, max_articles)

    # Dedup within this batch by URL
    seen_urls = set()
    unique = []
    for art in articles:
        if art["url"] not in seen_urls:
            seen_urls.add(art["url"])
            unique.append(art)

    return unique


if __name__ == "__main__":
    results = fetch_all("Tesla", 5)
    for r in results:
        print(r["published"], "-", r["title"], "-", r["source"])
