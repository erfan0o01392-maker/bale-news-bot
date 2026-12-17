import os
import json
import requests
import feedparser

TOKEN = os.environ["BALE_TOKEN"]
CHAT_ID = os.environ["BALE_CHAT_ID"]

RSS_URL = "https://www.khabarfoori.com/rss"
API = f"https://tapi.bale.ai/bot{TOKEN}"

STATE_FILE = "sent.json"

if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        sent = set(json.load(f))
else:
    sent = set()

response = requests.get(RSS_URL, timeout=20)
response.raise_for_status()

feed = feedparser.parse(response.content)

if not feed.entries:
    raise Exception("خبر جدید یا فید معتبر پیدا نشد.")

# اجرای اول: خبرهای فعلی فقط ثبت می‌شوند
if not os.path.exists(STATE_FILE):
    for item in feed.entries:
        link = item.get("link")
        if link:
            sent.add(link)

else:
    for item in reversed(feed.entries):
        link = item.get("link", "")
        title = item.get("title", "")

        if not link or not title or link in sent:
            continue

        result = requests.post(
            API + "/sendMessage",
            json={
                "chat_id": CHAT_ID,
                "text": f"📰 {title}\n\n🔗 {link}"
            },
            timeout=20
        )

        result.raise_for_status()

        if result.json().get("ok"):
            sent.add(link)

        else:
            raise Exception("ارسال پیام به بله ناموفق بود.")

with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(list(sent), f, ensure_ascii=False)

print("بررسی خبرها انجام شد.")
