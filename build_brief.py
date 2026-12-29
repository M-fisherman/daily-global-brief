#!/usr/bin/env python3
"""Build a static daily briefing page from brief-YYYY-MM-DD.json."""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "site" / "template.html"
ARCHIVE = ROOT / "archive"
SITE = ROOT / "site"

SECTIONS = [
    ("ai", "AI", "Artificial Intelligence"),
    ("tech", "科技", "Science & Technology"),
    ("military", "军事", "Military"),
    ("politics", "政治", "Politics"),
    ("finance", "财经", "Finance"),
    ("film", "影视", "Film & TV"),
    ("sports", "体育", "Sports"),
    ("music", "音乐", "Music"),
]


def esc(value):
    return html.escape(str(value or ""), quote=True)


def load_index():
    path = ARCHIVE / "INDEX.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def write_index(issue):
    ARCHIVE.mkdir(exist_ok=True)
    index = load_index()
    date = issue["brief_date"]
    index = [x for x in index if x.get("date") != date]
    index.append({
        "date": date,
        "title": issue.get("title", "每日全球要闻简报"),
        "window_label": issue.get("window_label", ""),
        "item_count": issue.get("item_count", 0),
        "file": f"archive/brief-{date}.json",
        "html": f"archive/brief-{date}.html",
    })
    index.sort(key=lambda x: x["date"], reverse=True)
    (ARCHIVE / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# 每日全球要闻存档索引", ""]
    for item in index:
        lines.append(f"- [{item['date']}](brief-{item['date']}.html)：{item.get('item_count', 0)} 条；{item.get('window_label', '')}")
    (ARCHIVE / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return index


def render_sections(issue):
    by_id = {s.get("id"): s for s in issue.get("sections", [])}
    out = []
    seq = 0
    for sid, name, en in SECTIONS:
        section = by_id.get(sid, {"items": []})
        items = section.get("items", [])
        out.append(f'<section id="{esc(sid)}"><div class="sec-head"><span class="dot"></span><h2>{esc(name)}</h2><span class="en">{esc(en)}</span><button class="sec-toggle" type="button" aria-expanded="true">收起</button></div><div class="sec-body">')
        for item in items:
            seq += 1
            published = esc(item.get("published_at", ""))
            source = esc(item.get("source", ""))
            url = esc(item.get("url", ""))
            out.append('<div class="item">')
            out.append(f'<div class="item-top"><span class="num">{seq}</span><h3>{esc(item.get("title", ""))}</h3></div>')
            out.append(f'<p>{esc(item.get("summary", ""))}</p>')
            out.append('<div class="src">')
            if published or source:
                out.append(f'<span class="tag">{published + (" · " if published and source else "") + source}</span>')
            if url:
                out.append(f'<a href="{url}" target="_blank" rel="noopener">阅读原文 ↗</a>')
            out.append('</div></div>')
        out.append('</div></section>')
    return "\n".join(out)


def render_nav():
    return "\n".join(f'<a href="#{sid}">{esc(name)}</a>' for sid, name, _ in SECTIONS)


def build(json_path: Path):
    issue = json.loads(json_path.read_text(encoding="utf-8"))
    date = issue["brief_date"]
    index = write_index(issue)
    template = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "{{BRIEF_DATE}}": esc(date),
        "{{WINDOW_LABEL}}": esc(issue.get("window_label", "")),
        "{{SECTION_COUNT}}": str(len(issue.get("sections", []))),
        "{{ITEM_COUNT}}": str(issue.get("item_count", sum(len(s.get("items", [])) for s in issue.get("sections", [])))),
        "{{NAV_LINKS}}": render_nav(),
        "{{SECTIONS_HTML}}": render_sections(issue),
        "{{JSON_DATA}}": json.dumps(issue, ensure_ascii=False).replace("</script>", "<\\/script>"),
    }
    for key, value in replacements.items():
        template = template.replace(key, value)
    # Inject archive index into the placeholder script.
    template = template.replace(
        '<script id="archive-index" type="application/json">[]</script>',
        '<script id="archive-index" type="application/json">' + json.dumps(index, ensure_ascii=False).replace("</script>", "<\\/script>") + '</script>'
    )
    ARCHIVE.mkdir(exist_ok=True)
    SITE.mkdir(exist_ok=True)
    (ARCHIVE / f"brief-{date}.html").write_text(template, encoding="utf-8")
    (SITE / "index.html").write_text(template, encoding="utf-8")
    print(f"built {date}: {SITE / 'index.html'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("json_file", nargs="?")
    args = parser.parse_args()
    if args.json_file:
        build(Path(args.json_file))
    else:
        files = sorted(ARCHIVE.glob("brief-*.json"))
        if not files:
            raise SystemExit("no brief JSON found")
        build(files[-1])
