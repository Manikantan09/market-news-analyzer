"""Fetch recent headlines from public RSS feeds."""
import calendar
import time

import feedparser
import requests

FEEDS = [
    "https://www.cnbc.com/id/100003114/device/rss/rss.html",
]


def fetch_news(limit: int = 5, max_age_hours: int = 24, feeds=FEEDS) -> list[dict]:
    items, seen = [], set()
    cutoff = time.time() - max_age_hours * 3600
    for url in feeds:
        try:
            resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
        except requests.RequestException as exc:
            print(f"Feed failed ({url}): {exc}")
            continue
        for entry in feedparser.parse(resp.content).entries:
            title = entry.get("title", "").strip()
            stamp = entry.get("published_parsed")
            published = calendar.timegm(stamp) if stamp else time.time()
            if not title or title.lower() in seen or published < cutoff:
                continue
            seen.add(title.lower())
            items.append({"title": title, "snippet": entry.get("summary", "")[:1000],
                          "link": entry.get("link", ""), "published": published})
    return sorted(items, key=lambda i: i["published"], reverse=True)[:limit]
