#!/usr/bin/env python3
"""Build unified search index site/data/search_index.json for cross-site search."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = SITE / "data"
OUT = DATA / "search_index.json"

CLEAN_WS = re.compile(r"\s+")


def norm(text: str) -> str:
    return CLEAN_WS.sub(" ", (text or "").replace("\u2014", " ").replace("\u2013", " ")).strip()


class SectionExtractor(HTMLParser):
    """Extract headings + paragraphs grouped by nearest element id."""

    def __init__(self):
        super().__init__()
        self.items = []
        self.cur_id = ""
        self.in_main = False
        self.in_skip = 0
        self.tag_stack = []
        self.cur_heading = None
        self.cur_text_buf = []
        self.buf_tag = None

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        self.tag_stack.append(tag)
        if tag == "main":
            self.in_main = True
        if tag in ("script", "style", "svg", "noscript"):
            self.in_skip += 1
            return
        if not self.in_main or self.in_skip:
            return
        if attr_map.get("id"):
            eid = attr_map["id"]
            if tag in ("section", "article", "h1", "h2", "h3", "div"):
                self.cur_id = eid
        if tag in ("h1", "h2", "h3", "p", "li", "td"):
            self.buf_tag = tag
            self.cur_text_buf = []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg", "noscript") and self.in_skip > 0:
            self.in_skip -= 1
            return
        if tag == "main":
            self.in_main = False
        if self.buf_tag == tag and self.in_main and not self.in_skip:
            txt = norm("".join(self.cur_text_buf))
            if txt:
                if tag in ("h1", "h2", "h3") and len(txt) >= 4:
                    self.cur_heading = txt
                    self.items.append((self.cur_id, txt, ""))
                elif len(txt) >= 24 and self.cur_heading:
                    self.items.append((self.cur_id, self.cur_heading, txt[:220]))
            self.buf_tag = None
            self.cur_text_buf = []
        if self.tag_stack:
            self.tag_stack.pop()

    def handle_data(self, data):
        if self.in_main and not self.in_skip and self.buf_tag:
            self.cur_text_buf.append(data)


def extract_html(path: Path, section_label: str, page_url: str, max_items: int = 45):
    html = path.read_text(encoding="utf-8")
    p = SectionExtractor()
    p.feed(html)
    seen = set()
    entries = []
    # Merge heading + first snippet per heading
    grouped = {}
    order = []
    for eid, heading, snippet in p.items:
        key = heading.lower()
        if key not in grouped:
            grouped[key] = {"id": eid, "title": heading, "snippets": []}
            order.append(key)
        if snippet and len(grouped[key]["snippets"]) < 2:
            grouped[key]["snippets"].append(snippet)

    for key in order:
        g = grouped[key]
        title = g["title"]
        if title.lower() in seen:
            continue
        seen.add(title.lower())
        url = f"{page_url}#{g['id']}" if g["id"] else page_url
        entries.append({
            "type": section_label,
            "title": title,
            "snippet": norm(" ".join(g["snippets"]))[:220],
            "url": url,
            "year": "",
        })
        if len(entries) >= max_items:
            break
    return entries


def main():
    index = []

    # 1. History & Guide HTML sections
    index.extend(extract_html(SITE / "history.html", "Летопись", "./history.html", max_items=40))
    index.extend(extract_html(SITE / "guide.html", "Путеводитель", "./guide.html", max_items=25))

    # 2. Photos
    photos = json.loads((DATA / "photos.json").read_text(encoding="utf-8"))
    for ph in photos:
        title = norm(ph.get("title") or ph.get("album") or "Фото")
        note = norm(ph.get("caption_note") or ph.get("album") or "")
        year = str(ph.get("year_label") or ph.get("year") or "")
        q = title[:60]
        index.append({
            "type": "Фото",
            "title": title,
            "snippet": note[:180],
            "url": f"./archive.html?q={q}",
            "year": year,
        })

    # 3. Videos
    videos = json.loads((DATA / "videos.json").read_text(encoding="utf-8"))
    for v in videos:
        title = norm(v.get("title") or "Видео")
        src = "YouTube" if v.get("kind") == "youtube" else "VK Видео"
        index.append({
            "type": "Видео",
            "title": title,
            "snippet": f"{src}, {norm(v.get('date') or '')}".strip(", "),
            "url": "./videos.html",
            "year": str((v.get("date") or "")[:4]),
        })

    # 4. News
    news = json.loads((DATA / "news.json").read_text(encoding="utf-8"))
    for n in news:
        title = norm(n.get("title") or "")
        if not title:
            continue
        date = norm(n.get("date") or "")
        index.append({
            "type": "Новость",
            "title": title,
            "snippet": f"{date} ({norm(n.get('source') or '')})".strip(),
            "url": n.get("url") or "./index.html#news",
            "year": date[-4:] if len(date) >= 4 and date[-4:].isdigit() else "",
        })

    # 5. School links
    school_links = json.loads((DATA / "school_links.json").read_text(encoding="utf-8"))
    for sl in school_links:
        label = norm(sl.get("label") or "")
        if not label:
            continue
        index.append({
            "type": "Школа",
            "title": label,
            "snippet": norm(sl.get("group") or "МБОУ СОШ № 33"),
            "url": f"./school.html",
            "year": "",
        })

    OUT.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    counts = {}
    for row in index:
        counts[row["type"]] = counts.get(row["type"], 0) + 1
    size_kb = round(OUT.stat().st_size / 1024, 1)
    print(f"search_index.json written: {len(index)} items, {size_kb} KB, breakdown={counts}")


if __name__ == "__main__":
    main()
