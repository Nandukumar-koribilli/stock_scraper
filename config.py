"""
Configuration for the Stock News Monitor.
Fill in the values below before running main.py
"""

import os

# ------------------------------------------------------------------
# COMPANY SETTINGS
# ------------------------------------------------------------------
# The keyword(s) used to search for news. Use the company's common
# name plus ticker for best coverage, e.g. "Tesla" or "Tesla TSLA"
COMPANY_KEYWORD = "suzlon"

# Optional: stock ticker, only used for labeling alerts
TICKER = "SUZLON"

# ------------------------------------------------------------------
# ANTHROPIC API (for sentiment analysis)
# ------------------------------------------------------------------
# Get a key at https://console.anthropic.com/
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-5"

# ------------------------------------------------------------------
# MONITORING BEHAVIOR
# ------------------------------------------------------------------
# How often to check for new news (minutes)
CHECK_INTERVAL_MINUTES = 30

# Max articles to fetch & analyze per run
MAX_ARTICLES_PER_RUN = 15

# Alert threshold: aggregate score ranges from -1.0 (very bearish)
# to +1.0 (very bullish). An alert fires if abs(score) >= this value.
ALERT_SCORE_THRESHOLD = 0.5

# Always alert immediately if any single article is flagged "high impact"
# by the analyzer (e.g. earnings, lawsuit, recall, M&A), regardless of
# the aggregate score.
ALWAYS_ALERT_ON_HIGH_IMPACT = True

# ------------------------------------------------------------------
# TELEGRAM ALERTS (optional - leave blank to disable)
# ------------------------------------------------------------------
# Create a bot via https://t.me/BotFather to get a token.
# Get your chat_id by messaging the bot then visiting:
# https://api.telegram.org/bot<TOKEN>/getUpdates
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# ------------------------------------------------------------------
# EMAIL ALERTS (optional - leave blank to disable)
# ------------------------------------------------------------------
SMTP_HOST = os.environ.get("SMTP_HOST", "")          # e.g. smtp.gmail.com
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")  # use an app password
EMAIL_TO = os.environ.get("EMAIL_TO", "")

# ------------------------------------------------------------------
# STORAGE
# ------------------------------------------------------------------
DB_PATH = "seen_articles.db"
