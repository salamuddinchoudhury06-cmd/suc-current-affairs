import hashlib
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

RSS_FEEDS = [
    ("Assam & Northeast", "https://www.thehindu.com/news/national/other-states/feeder/default.rss"),
    ("National", "https://www.thehindu.com/news/national/feeder/default.rss"),
    ("International", "https://www.thehindu.com/news/international/feeder/default.rss"),
]

MCQ_BANK = [
    {
        "q": "Which constitutional body conducts civil services examinations in Assam?",
        "options": ["UPSC", "APSC", "SSC", "RBI"],
        "answer": 1,
        "exp": "The Assam Public Service Commission (APSC) conducts state-level civil services examinations in Assam.",
    },
    {
        "q": "Which river forms Majuli, one of the world's largest inhabited river islands?",
        "options": ["Barak", "Brahmaputra", "Subansiri", "Kopili"],
        "answer": 1,
        "exp": "Majuli is situated on the Brahmaputra River in Assam.",
    },
    {
        "q": "Kaziranga National Park is most famous for protecting which species?",
        "options": ["Snow Leopard", "Great Indian One-Horned Rhinoceros", "Asiatic Lion", "Hangul"],
        "answer": 1,
        "exp": "Kaziranga National Park in Assam is a UNESCO World Heritage Site renowned for the Great Indian One-Horned Rhinoceros.",
    },
    {
        "q": "Which scheme primarily focuses on expanding renewable energy transmission capacity in India?",
        "options": ["Green Energy Corridor", "PM-KISAN", "AMRUT 2.0", "PMGSY"],
        "answer": 0,
        "exp": "The Green Energy Corridor strengthens grid infrastructure to evacuate renewable power into the national grid.",
    },
    {
        "q": "Which feature supports small-value digital payments on feature phones or low-connectivity setups in India?",
        "options": ["NEFT", "RTGS", "UPI123Pay / UPI Lite", "SWIFT"],
        "answer": 2,
        "exp": "UPI Lite and UPI123Pay are designed to make small-value and accessible digital transactions easier.",
    },
]

IST = timezone(timedelta(hours=5, minutes=30))
today = datetime.now(IST).strftime("%Y-%m-%d")


def clean_html(text: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", text or "")
    unescaped = html.unescape(no_tags)
    return re.sub(r"\s+", " ", unescaped).strip()


def pick_daily_mcqs(date_str: str, count: int = 3) -> list:
    seed = int(hashlib.sha256(date_str.encode("utf-8")).hexdigest(), 16)
    bank = MCQ_BANK.copy()
    start = seed % len(bank)
    rotated = bank[start:] + bank[:start]
    return rotated[: min(count, len(rotated))]


articles = []
seen_titles = set()

for category, url in RSS_FEEDS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        xml_data = urllib.request.urlopen(req, timeout=20).read()
        root = ET.fromstring(xml_data)
        for item in root.findall(".//item")[:5]:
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
    "articles": articles[:12],
    "questions": pick_daily_mcqs(today, count=3),
}

with open("daily.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)

print(f"Updated daily.json with {len(payload['articles'])} articles and {len(payload['questions'])} MCQs for {today}")
