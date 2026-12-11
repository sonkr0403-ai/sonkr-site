"""학습 가이드 페이지마다 '다른 학습 가이드' 칸을 채웁니다.

guide/index.html 의 카드 목록을 읽어, 각 가이드 페이지의
<!-- guides:start --> ~ <!-- guides:end --> 사이를 다시 씁니다.
새 가이드를 추가한 뒤 한 번 실행하세요:  python3 scripts/update_guide_links.py

같은 분류 이름(chip) → 같은 분야(GROUPS) → 나머지 순서로, 각 묶음 안에서는 최신 글부터 4개를 고릅니다.
이 칸 밖(본문, '같이 보면 좋은 글')에 이미 링크된 가이드는 다시 고르지 않습니다.
'그 외 과정'(etc)은 서로 관련 없는 주제의 모음이라 같은 분야로 묶지 않습니다.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE_HREF = re.compile(r'href="/guide/([^/"]+)/"')
CARD = re.compile(r'<a class="gcard" href="(/guide/([^/"]+)/)"><span class="chip">([^<]*)</span><b>([^<]*)</b>')
START, END = "<!-- guides:start -->", "<!-- guides:end -->"

# 홈의 '상담 분야'와 같은 다섯 갈래. guide/index.html 분야 탭의 MAP 과 같은 규칙입니다.
# 어디에도 맞지 않으면 'etc'(그 외 과정)입니다.
GROUPS = [
    ("tech", re.compile(r"산업기사|기사|기능사")),
    ("welfare", re.compile(r"사회복지|보육|청소년|평생교육")),
    ("transfer", re.compile(r"편입|대졸자|간호|물리치료|방사선|임상병리|치위생|작업치료|응급구조|보건")),
    ("degree", re.compile(r"학점은행제|학력|학사|고졸")),
]


def group(chip):
    for name, pattern in GROUPS:
        if pattern.search(chip):
            return name
    return "etc"


def related(cards, slug, chip, exclude=(), n=4):
    others = [c for c in cards if c[1] != slug and c[1] not in exclude]
    g = group(chip)
    same_chip = [c for c in others if c[2] == chip]
    same_group = [c for c in others if c[2] != chip and g != "etc" and group(c[2]) == g]
    rest = [c for c in others if c not in same_chip and c not in same_group]
    return (same_chip + same_group + rest)[:n]


def main():
    cards = CARD.findall((ROOT / "guide" / "index.html").read_text(encoding="utf-8"))
    for _, slug, chip, _ in cards:
        page = ROOT / "guide" / slug / "index.html"
        if not page.exists():
            continue
        html = page.read_text(encoding="utf-8")
        outside = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
        others = related(cards, slug, chip, exclude=set(GUIDE_HREF.findall(outside)))
        if not others:
            continue
        links = "\n".join(
            f'    <a href="{href}"><small>{chip}</small>{title}</a>' for href, _, chip, title in others
        )
        block = (f'{START}\n  <h2 style="font-size:24px;margin:44px 0 0">다른 학습 가이드</h2>\n'
                 f'  <div class="more">\n{links}\n  </div>\n  {END}')
        if START in html:
            html = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, html, flags=re.S)
        else:
            html = html.replace('</main>', '  ' + block + '\n</main>', 1)
        page.write_text(html, encoding="utf-8")
        print("updated", slug)


if __name__ == "__main__":
    main()
    import update_rss  # RSS도 함께 갱신
    update_rss.main()
