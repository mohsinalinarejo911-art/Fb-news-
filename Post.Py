import json, os, sys, urllib.parse, urllib.request, urllib.error
import xml.etree.ElementTree as ET

FEED = "https://feeds.bbci.co.uk/urdu/rss.xml"
SKIP = ["پاکستان"]          # in lafzon wali khabrein post nahi hongi
SEEN_FILE = "posted.json"


def load_seen():
    try:
        with open(SEEN_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def next_item(seen):
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        desc = (item.findtext("description") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link or link in seen:
            continue
        if any(w in title + " " + desc for w in SKIP):
            continue
        return title, link
    return None


def main():
    seen = load_seen()
    item = next_item(seen)
    if not item:
        print("Koi nayi khabar nahi")
        return
    title, link = item
    data = urllib.parse.urlencode({
        "message": f"{title}\n\n#عالمی_خبریں",
        "link": link,
        "access_token": os.environ["FB_PAGE_TOKEN"],
    }).encode()
    url = f"https://graph.facebook.com/{os.environ['FB_PAGE_ID']}/feed"
    try:
        with urllib.request.urlopen(url, data=data, timeout=30) as r:
            print("Post ho gayi:", r.read().decode())
    except urllib.error.HTTPError as e:
        sys.exit("Facebook error: " + e.read().decode())
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump((seen + [link])[-300:], f)


main()
