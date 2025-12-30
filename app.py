import streamlit as st
import feedparser
import re
from datetime import datetime

def strip_html(text):
    """HTMLタグを除去"""
    return re.sub('<[^<]+?>', '', text)

def get_date_info(entry):
    """日付情報を取得（表示用とソート用）"""
    t = None
    if hasattr(entry, 'published_parsed') and entry.published_parsed:
        t = entry.published_parsed
    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
        t = entry.updated_parsed

    if t:
        date_str = f"{t.tm_year}年{t.tm_mon}月{t.tm_mday}日"
        sort_key = (t.tm_year, t.tm_mon, t.tm_mday)
        return date_str, sort_key
    return "", (0, 0, 0)

# ページ設定
st.set_page_config(
    page_title="AI × ビジネス ニュース",
    page_icon="🤖",
    layout="wide"
)

# RSSフィード
RSS_FEEDS = [
    ("ITmedia NEWS", "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml", True),
    ("AINOW", "https://ainow.ai/feed/", False),
    ("AIsmiley", "https://aismiley.co.jp/sitemap.rss", False),
    ("Zenn LLM", "https://zenn.dev/topics/llm/feed", False),
    ("AI SHIFT", "https://www.ai-shift.co.jp/techblog/feed", False),
    ("日経クロステック", "https://xtech.nikkei.com/rss/index.rdf", True),
    ("Ledge.ai", "https://news.google.com/rss/search?q=site:ledge.ai&hl=ja&gl=JP&ceid=JP:ja", False),
    ("AIツールギャラリー", "https://news.google.com/rss/search?q=site:ai-gallery.jp&hl=ja&gl=JP&ceid=JP:ja", False),
]

# AIビジネス関連キーワード（フィルタリング用）
KEYWORDS = ['AI', '人工知能', 'ChatGPT', '生成AI', 'DX', '自動化', '業務効率', 'RPA', 'クラウド']

def fetch_news():
    """複数のRSSフィードからニュースを取得（日付順）"""
    all_articles = []

    for source_name, url, needs_filter in RSS_FEEDS:
        feed = feedparser.parse(url)

        for entry in feed.entries:
            # タイトルと概要を取得
            title = entry.title
            summary = ""
            if hasattr(entry, 'summary') and entry.summary:
                summary = strip_html(entry.summary)
            elif hasattr(entry, 'description') and entry.description:
                summary = strip_html(entry.description)
            elif hasattr(entry, 'content') and entry.content:
                summary = strip_html(entry.content[0].value) if entry.content else ""

            # キーワードフィルタリング（必要な場合のみ）
            if needs_filter:
                text = title + summary
                if not any(k in text for k in KEYWORDS):
                    continue

            # 日付処理（日本語形式とソート用）
            date_str, sort_key = get_date_info(entry)

            all_articles.append({
                "title": title,
                "link": entry.link,
                "date": date_str,
                "sort_key": sort_key,
                "summary": summary,
                "source": source_name
            })

    # 日付の新しい順にソート
    all_articles.sort(key=lambda x: x["sort_key"], reverse=True)

    return all_articles

# タイトル
st.title("🤖 AI × ビジネス ニュース")
st.caption("中小企業のAI活用・業務効率化情報")

# フィード選択
feed_names = ["すべて"] + [name for name, url, _ in RSS_FEEDS]
selected_feed = st.selectbox("フィードを選択", feed_names)

# 更新ボタン
if st.button("🔄 更新", type="primary"):
    st.rerun()

st.divider()

# ニュース取得・表示
with st.spinner("ニュースを取得中..."):
    articles = fetch_news()

# フィードでフィルタリング
if selected_feed != "すべて":
    articles = [a for a in articles if a["source"] == selected_feed]

if articles:
    st.subheader(f"記事一覧（{len(articles)}件）")

    for article in articles:
        st.markdown(f"**[{article['title']}]({article['link']})**")
        if article['summary']:
            st.write(article['summary'][:200] + "..." if len(article['summary']) > 200 else article['summary'])
        st.caption(f"📅 {article['date']}　｜　{article['source']}")
        st.divider()
else:
    st.info("該当する記事がありません")

# フッター
st.caption(f"最終更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
