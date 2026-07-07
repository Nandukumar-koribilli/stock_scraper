# Stock News Monitor

Watches the news for a company, uses Claude to judge whether the coverage
is good or bad for the stock, and sends you a Telegram/email alert when
something significant happens.

## How it works

1. **`scraper.py`** pulls recent articles from Google News' public RSS
   search feed for your company keyword. This is used instead of scraping
   Google's search results page directly — that page's HTML changes
   constantly and scraping it violates Google's Terms of Service. The RSS
   feed is public, stable, and aggregates thousands of outlets automatically.
2. **`storage.py`** keeps a local SQLite database (`seen_articles.db`) so
   the same article never triggers two alerts.
3. **`analyzer.py`** sends new articles to Claude, which scores each one
   (positive/negative/neutral, -1 to +1) and produces an aggregate score
   and verdict (bullish/bearish/neutral/mixed) for the whole batch.
4. **`notifier.py`** sends a Telegram message and/or email if the
   aggregate score crosses your threshold, or if any high-impact news
   (earnings, lawsuits, M&A, recalls, etc.) is detected.
5. **`main.py`** ties it together and can run once or loop forever on a
   timer.

## Setup

```bash
pip install -r requirements.txt
```

### 1. Anthropic API key (required) 
Get one at https://console.anthropic.com/ and set it as an environment
variable:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### 2. Edit `config.py`
At minimum, set:
- `COMPANY_KEYWORD` — e.g. `"Tesla"` or `"Tesla TSLA"`
- `TICKER` — e.g. `"TSLA"`

### 3. (Optional) Telegram alerts
- Message [@BotFather](https://t.me/BotFather) on Telegram, create a bot,
  get the token.
- Send your bot any message, then visit
  `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your `chat_id`.
- Set:
```bash
export TELEGRAM_BOT_TOKEN="..."
export TELEGRAM_CHAT_ID="..."
```

### 4. (Optional) Email alerts
Set SMTP credentials (for Gmail, use an
[app password](https://support.google.com/accounts/answer/185833)):
```bash
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER="you@gmail.com"
export SMTP_PASSWORD="your-app-password"
export EMAIL_TO="you@gmail.com"
```

## Running it

Single check (good for testing / cron jobs):
```bash
python main.py --once
```

Continuous monitoring (checks every `CHECK_INTERVAL_MINUTES`, default 30):
```bash
python main.py
```

To run it 24/7 without keeping a terminal open, use `cron`, a `systemd`
service, or a small always-on server/VPS.

## Extending it

- **More sources**: add more RSS feeds in `scraper.py` (e.g. Yahoo Finance,
  Reuters, or a specific country's financial press) and merge them into
  `fetch_all()`.
- **Multiple companies**: wrap `run_once()` in a loop over a list of
  `(keyword, ticker)` pairs, each with its own DB file.
- **Social sentiment**: Reddit and X/Twitter both have official APIs with
  free tiers if you want to add social buzz alongside news — scraping
  either directly breaks their Terms of Service and often gets blocked.
- **Price correlation**: log the alerts and later cross-reference them
  against actual price moves (e.g. via a free market data API) to see how
  well the sentiment score tracks reality for your particular company.

## Important limitations — please read

- **This is not financial advice and not a price predictor.** It's a
  news-sentiment reader. Stock prices are driven by far more than news
  sentiment — market-wide moves, analyst positioning, macro data, and
  already-priced-in expectations often matter more than the headline
  sentiment on any given day. Positive news doesn't guarantee a stock
  goes up, and vice versa.
- **Google News RSS is unofficial** in the sense that Google could change
  or restrict it without notice, though it has been stable for years.
- **The AI's read can be wrong.** Treat the verdict as one fast, rough
  signal to prompt you to go read the actual articles yourself, not a
  final answer.
