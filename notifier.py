"""
Sends alerts via Telegram and/or email when significant news is found.
Both are optional - configure whichever you want in config.py.
"""

import smtplib
import urllib.request
import urllib.parse
import json
from email.mime.text import MIMEText

import config


def send_telegram(message: str):
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode(
        {
            "chat_id": config.TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "Markdown",
            "disable_web_page_preview": "true",
        }
    ).encode()
    try:
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp.read()
        print("[notifier] Telegram alert sent.")
    except Exception as e:
        print(f"[notifier] Telegram send failed: {e}")


def send_email(subject: str, message: str):
    if not all([config.SMTP_HOST, config.SMTP_USER, config.SMTP_PASSWORD, config.EMAIL_TO]):
        return
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = config.SMTP_USER
    msg["To"] = config.EMAIL_TO

    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.sendmail(config.SMTP_USER, [config.EMAIL_TO], msg.as_string())
        print("[notifier] Email alert sent.")
    except Exception as e:
        print(f"[notifier] Email send failed: {e}")


def build_alert_text(company: str, ticker: str, result: dict, articles: list) -> str:
    verdict = result.get("verdict", "neutral").upper()
    score = result.get("aggregate_score", 0.0)
    summary = result.get("summary", "")

    arrow = "📈" if score > 0 else "📉" if score < 0 else "➖"

    lines = [
        f"{arrow} *{company}* ({ticker}) — {verdict}  (score: {score:+.2f})",
        "",
        summary,
        "",
        "Top articles:",
    ]
    for a in result.get("articles", [])[:5]:
        lines.append(f"• [{a.get('sentiment', '?')}] {a.get('title', '')}")

    lines.append("")
    lines.append("⚠️ Automated sentiment read, not financial advice.")

    return "\n".join(lines)


def notify(company: str, ticker: str, result: dict, articles: list):
    text = build_alert_text(company, ticker, result, articles)
    send_telegram(text)
    send_email(f"[Stock Alert] {company} ({ticker}) - {result.get('verdict', '').upper()}", text)
    print("\n" + text + "\n")
