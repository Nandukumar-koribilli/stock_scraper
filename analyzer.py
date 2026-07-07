"""
Sends news articles to Claude for sentiment analysis and produces an
aggregate "is this good or bad for the stock" verdict.

NOTE: This is a heuristic/opinionated read of news sentiment, not a
prediction of actual price movement. News sentiment and stock price
frequently diverge (markets price in expectations, react to things
unrelated to news, etc). Treat the output as one input among many,
not investment advice.
"""

import json
import anthropic
import config


SYSTEM_PROMPT = """You are a financial news analyst. You will be given a batch \
of recent news headlines/snippets about a public company. For EACH article, \
assess whether it is likely to be perceived by investors as positive, \
negative, or neutral for the company's stock price, and whether it represents \
"high impact" news (e.g. earnings results, guidance changes, lawsuits, \
regulatory action, M&A, executive departures, product recalls, major \
partnerships, security breaches).

Then produce an AGGREGATE verdict across all articles as a single JSON object.

Respond with ONLY valid JSON (no markdown fences, no preamble), in this exact \
shape:

{
  "articles": [
    {
      "title": "...",
      "sentiment": "positive" | "negative" | "neutral",
      "score": -1.0 to 1.0,
      "high_impact": true | false,
      "reason": "one short sentence"
    }
  ],
  "aggregate_score": -1.0 to 1.0,
  "verdict": "bullish" | "bearish" | "neutral" | "mixed",
  "summary": "2-3 sentence plain-English summary of what's driving the news and why it matters",
  "has_high_impact": true | false
}

Scoring guide: -1.0 = severely bad for the stock (e.g. fraud, bankruptcy risk), \
-0.5 = moderately negative, 0 = neutral/no clear direction, 0.5 = moderately \
positive, 1.0 = extremely positive. Base the aggregate_score on a weighted \
sense of the whole batch, giving more weight to high_impact articles."""


def analyze_articles(articles: list, company_keyword: str) -> dict:
    if not articles:
        return {
            "articles": [],
            "aggregate_score": 0.0,
            "verdict": "neutral",
            "summary": "No new articles to analyze.",
            "has_high_impact": False,
        }

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    article_blob = "\n\n".join(
        f"Title: {a['title']}\nSource: {a.get('source', 'Unknown')}\n"
        f"Published: {a.get('published', '')}\nSnippet: {a.get('snippet', '')}"
        for a in articles
    )

    user_prompt = (
        f"Company: {company_keyword}\n\n"
        f"Here are {len(articles)} recent articles:\n\n{article_blob}"
    )

    response = client.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    text = "".join(block.text for block in response.content if block.type == "text")
    text = text.strip()
    # Defensive cleanup in case the model wraps in code fences anyway
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        print("[analyzer] Failed to parse model output as JSON:")
        print(text)
        result = {
            "articles": [],
            "aggregate_score": 0.0,
            "verdict": "neutral",
            "summary": "Could not parse analysis output this run.",
            "has_high_impact": False,
        }

    return result
