import os
import time
import sqlite3
import requests
import feedparser

TOKEN = os.environ["BALE_TOKEN"]
CHAT_ID = os.environ["BALE_CHAT_ID"]
RSS_URL = "https://www.khabarfoori.com/rss"

API = f"https://tapi.bale.ai/bot{TOKEN}"
db = sqlite3.connect("news.db", check_same_thread=False)

db.execute("CREATE TABLE IF NOT EXISTS sent (link TEXT PRIMARY KEY)")
db.commit()

while True:
    try:
        feed = feedparser.parse(RSS_URL)

        for item in reversed(feed.entries):
            link = item.get("link", "")
            title = item.get("title", "")

            if not link or not title:
                continue

            exists = db.execute(
                "SELECT 1 FROM sent WHERE link=?", (link,)
            ).fetchone()

            if not exists:
                response = requests.post(
                    API + "/sendMessage",
                    json={
                        "chat_id": CHAT_ID,
                        "text": f"📰 {title}\n\n🔗 {link}"
                    },
                    timeout=20
                )

                response.raise_for_status()

                if response.json().get("ok"):
                    db.execute(
                        "INSERT INTO sent VALUES (?)", (link,)
                    )
                    db.commit()

        print("بررسی خبرها انجام شد.")

    except Exception as error:
        print("خطا:", error)

    time.sleep(30)
