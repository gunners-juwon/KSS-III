"""대표 페이지와 아카이브의 로컬 링크·이미지·앵커를 점검한다."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import sys

SITE = Path(__file__).resolve().parents[1] / "site"
PAGES = ("index.html", "archive/index.html")


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k == "id":
                self.ids.add(v)
            if k in ("href", "src") and v:
                self.links.append(v)


pages = {SITE / n: Page((SITE / n).read_text(encoding="utf-8")) for n in PAGES}
errors, n = [], 0
for path, page in pages.items():
    for v in page.links:
        u = urlsplit(v)
        if u.scheme or u.netloc or v.startswith("mailto:"):
            continue
        if u.path.startswith("/"):
            errors.append(f"{path.relative_to(SITE)}: 절대 경로 사용 {v}")
            continue
        target = (path.parent / unquote(u.path)).resolve() if u.path else path
        n += 1
        if not target.is_file():
            errors.append(f"{path.relative_to(SITE)}: 파일 없음 {v}")
            continue
        if u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append(f"{path.relative_to(SITE)}: 앵커 없음 {v}")
for page in PAGES:
    text = (SITE / page).read_text(encoding="utf-8")
    for word in ("claude.ai", "Confidential"):
        if word in text:
            errors.append(f"{page}: 공개 페이지에 남으면 안 되는 문자열 '{word}'")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK — 로컬 링크 {n}개 확인")
