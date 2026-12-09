"""사이트 RSS(rss.xml)를 다시 만듭니다. 네이버 서치어드바이저 'RSS 제출'용.

guide/index.html 카드 목록(최신순)과 입시 정보 페이지를 읽어 최신 30개를 넣습니다.
update_guide_links.py 를 실행하면 자동으로 함께 실행됩니다.
"""
import re
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://sonkr0403.kr"
KST = timezone(timedelta(hours=9))
CARD = re.compile(r'<a class="gcard" href="(/guide/([^/"]+)/)"><span class="chip">([^<]*)</span><b>([^<]*)</b>')
EXTRA = ["admission/nursing-graduate"]


def meta(path):
    html = (ROOT / path / "index.html").read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).split(" | ")[0].strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    pub = re.search(r'"datePublished":\s*"([\d-]+)"', html)
    mod = re.search(r'"dateModified":\s*"([\d-]+)"', html)
    d = (mod or pub)
    date = datetime.strptime(d.group(1), "%Y-%m-%d").replace(hour=9, tzinfo=KST) if d else datetime.now(KST)
    return unescape(title), unescape(desc.group(1)) if desc else "", date


def main():
    items = []
    for href, slug, chip, _ in CARD.findall((ROOT / "guide" / "index.html").read_text(encoding="utf-8")):
        if (ROOT / "guide" / slug / "index.html").exists():
            t, d, dt = meta(f"guide/{slug}")
            items.append((dt, t, d, SITE + href, chip))
    for p in EXTRA:
        if (ROOT / p / "index.html").exists():
            t, d, dt = meta(p)
            items.append((dt, t, d, f"{SITE}/{p}/", "입시 정보"))
    items.sort(key=lambda x: x[0], reverse=True)
    body = "".join(
        f"""  <item>
    <title>{escape(t)}</title>
    <link>{u}</link>
    <guid isPermaLink="true">{u}</guid>
    <category>{escape(c)}</category>
    <description>{escape(d)}</description>
    <pubDate>{format_datetime(dt)}</pubDate>
  </item>
""" for dt, t, d, u, c in items[:30])
    last = format_datetime(items[0][0]) if items else format_datetime(datetime.now(KST))
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>소니의 학습나침반 · 학습 가이드</title>
  <link>{SITE}/guide/</link>
  <atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>
  <description>학점은행제로 갈 수 있는 길(편입·대졸자전형, 학력 개선, 사회복지사·보육교사, 산업기사·기사)을 정리한 학습 가이드</description>
  <language>ko</language>
  <lastBuildDate>{last}</lastBuildDate>
{body}</channel>
</rss>
"""
    (ROOT / "rss.xml").write_text(xml, encoding="utf-8")
    print("rss.xml", len(items), "items")


if __name__ == "__main__":
    main()
