"""
Stock News Monitor - main entry point.

Runs a loop that:
1. Fetches recent news about the configured company
2. Filters out articles we've already seen
3. Sends new articles to Claude for sentiment analysis
4. Sends an alert (Telegram/email) if the news is significant

Run once: python main.py --once
Run continuously: python main.py
"""

import argparse
import time
from datetime import datetime

import config
import scraper
import storage
import analyzer
import notifier


def run_once():
    print(f"\n[{datetime.now().isoformat()}] Checking news for '{config.COMPANY_KEYWORD}'...")

    storage.init_db(config.DB_PATH)

    all_articles = scraper.fetch_all(config.COMPANY_KEYWORD, config.MAX_ARTICLES_PER_RUN)
    print(f"[main] Fetched {len(all_articles)} articles total.")

    new_articles = storage.filter_new_articles(config.DB_PATH, all_articles)
    print(f"[main] {len(new_articles)} are new.")

    if not new_articles:
        return

    result = analyzer.analyze_articles(new_articles, config.COMPANY_KEYWORD)

    score = result.get("aggregate_score", 0.0)
    high_impact = result.get("has_high_impact", False)

    should_alert = abs(score) >= config.ALERT_SCORE_THRESHOLD or (
        config.ALWAYS_ALERT_ON_HIGH_IMPACT and high_impact
    )

    if should_alert:
        notifier.notify(config.COMPANY_KEYWORD, config.TICKER, result, new_articles)
    else:
        print(
            f"[main] Score {score:+.2f} below threshold "
            f"({config.ALERT_SCORE_THRESHOLD}) and no high-impact news. No alert sent."
        )
        print(f"[main] Summary: {result.get('summary', '')}")

    # Mark all fetched articles as seen regardless of alert outcome
    storage.mark_seen(config.DB_PATH, new_articles)


def main():
    parser = argparse.ArgumentParser(description="Stock News Monitor")
    parser.add_argument("--once", action="store_true", help="Run a single check and exit")
    args = parser.parse_args()

    if not config.ANTHROPIC_API_KEY:
        print(
            "[main] WARNING: ANTHROPIC_API_KEY is not set. "
            "Set it as an environment variable or in config.py before running."
        )
        return

    if args.once:
        run_once()
        return

    print(
        f"[main] Starting continuous monitoring for '{config.COMPANY_KEYWORD}' "
        f"every {config.CHECK_INTERVAL_MINUTES} minutes. Press Ctrl+C to stop."
    )
    while True:
        try:
            run_once()
        except Exception as e:
            print(f"[main] Error during run: {e}")
        time.sleep(config.CHECK_INTERVAL_MINUTES * 60)


if __name__ == "__main__":
    main()
