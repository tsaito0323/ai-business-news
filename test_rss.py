import feedparser

# ITmedia NEWS AI関連をテスト
urls = [
    ("ITmedia NEWS", "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml"),
]

for name, url in urls:
    try:
        feed = feedparser.parse(url)
        print(f"{name}: {len(feed.entries)}件")
        if feed.entries:
            print(f"  例: {feed.entries[0].title}")
    except Exception as e:
        print(f"{name}: エラー - {e}")
