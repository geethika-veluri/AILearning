"""Local AI news summarizer dependencies and simple sanity-check script.

This file replaced an invalid pip-install line with Python imports so the
module can be executed or imported without syntax errors.
"""

import feedparser
import requests
from bs4 import BeautifulSoup
from ollama import chat

RSS_FEED = "https://news.google.com/rss/search?q=artificial+intelligence&hl=en-US&gl=US&ceid=US:en"

MODEL_NAME = "llama3"

# ----------------------------------------------------------
# FETCH RSS FEED
# ----------------------------------------------------------

feed = feedparser.parse(RSS_FEED)

print("Feed status:", feed.get("status"))

if feed.bozo:
    print("Feed parsing error:", feed.bozo_exception)

if not feed.entries:
    print("No entries found in the RSS feed.")
    exit()

articles = feed.entries[:5]

print(f"\nLoaded {len(articles)} articles\n")

# ----------------------------------------------------------
# EXTRACT ARTICLE CONTENT
# ----------------------------------------------------------

def extract_content(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        if response.status_code != 200:
            print("Failed to fetch article page.")
            return ""

        soup = BeautifulSoup(response.text, "html.parser")

        paragraphs = soup.find_all("p")

        content = " ".join(
            [p.get_text().strip() for p in paragraphs]
        )

        return content[:4000]

    except Exception as e:
        print("Error extracting content:", e)
        return ""

# ----------------------------------------------------------
# SUMMARIZE ARTICLES
# ----------------------------------------------------------

for i, article in enumerate(articles, start=1):

    print("\n" + "=" * 60)
    print(f"ARTICLE {i}")
    print("=" * 60)

    print("\nTITLE:")
    print(article.title)

    print("\nLINK:")
    print(article.link)

    article_content = extract_content(article.link)

    if len(article_content) < 200:
        article_content = article.get("summary", "")

    if not article_content:
        print("\nCould not extract article content or summary.")
        continue

    prompt = f"""
    Summarize the following news article in 3-4 sentences.

    ARTICLE:
    {article_content}
    """

    try:
        response = chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        summary = response["message"]["content"]

        print("\nSUMMARY:\n")
        print(summary)

    except Exception as e:
        print("\nError generating summary:", e)

print("\nDone.")