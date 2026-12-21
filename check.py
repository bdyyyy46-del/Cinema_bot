import requests, json, os, sys
from urllib.parse import urljoin
from bs4 import BeautifulSoup

URL = "https://cfc.scenecinemas.com/home"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

html = requests.get(URL, timeout=20, headers={"User-Agent": "Mozilla/5.0"}).text
soup = BeautifulSoup(html, "html.parser")

movies = {}
for a in soup.select('a[href*="/movie-details/"]'):
    name = a.get("title") or a.get_text(strip=True)
    if name:
        movies[a["href"]] = name

print("لقيت", len(movies), "فيلم")

if not movies:
    sys.exit("مفيش أفلام اتقرأت")

# ---- من هنا تكملة مني ----
seen = set(json.load(open(FILE))) if os.path.exists(FILE) else set()
first_run = not os.path.exists(FILE)

def send(text):
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": text},
        timeout=20,
    )
    if not r.ok:
        sys.exit(f"تليجرام رفض الرسالة: {r.status_code} {r.text}")

if first_run:
    send(f"البوت اشتغل ✅ وبيتابع {len(movies)} فيلم")
else:
    for href, name in movies.items():
        if href not in seen:
            send(f"🎬 فيلم جديد: {name}\n{urljoin(URL, href)}")

with open(FILE, "w") as f:
    json.dump(sorted(seen | set(movies)), f)
