import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

RSS_FEEDS = [
    ("National", "https://www.thehindu.com/news/national/feeder/default.rss"),
    ("International", "https://www.thehindu.com/news/international/feeder/default.rss"),
]

IST = timezone(timedelta(hours=5, minutes=30))
today = datetime.now(IST).strftime("%Y-%m-%d")


def clean_html(text: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", text or "")
    unescaped = html.unescape(no_tags)
    return re.sub(r"\s+", " ", unescaped).strip()


articles = []
seen_titles = set()

for category, url in RSS_FEEDS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        xml_data = urllib.request.urlopen(req, timeout=20).read()
        root = ET.fromstring(xml_data)
        for item in root.findall(".//item")[:6]:
            title = clean_html(item.findtext("title", ""))
            if not title or title in seen_titles:
                continue
            seen_titles.add(title)
            summary = clean_html(item.findtext("description", ""))
            link = (item.findtext("link", "") or "").strip()
            articles.append({
                "category": category,
                "headline": title,
                "summary": summary[:280],
                "link": link,
            })
    except Exception as exc:
        print(f"Warning: failed to fetch {category} feed ({url}): {exc}")

payload = {
    "date": today,
    "youtube_id": "",
    "show_title": f"Daily Current Affairs Analysis — {today}",
    "show_desc": "Auto-updated daily via GitHub Actions RSS feed for SUC COACHING CENTRE.",
    "articles": articles[:10],
    "questions": [
        {
            "q": "Which constitutional body conducts civil services examinations in Assam?",
            "options": ["UPSC", "APSC", "SSC", "RBI"],
            "answer": 1,
            "exp": "The Assam Public Service Commission (APSC) conducts state-level civil services examinations in Assam.",
        }
    ],
}

with open("daily.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print(f"Updated daily.json with {len(payload['articles'])} articles for {today}")
