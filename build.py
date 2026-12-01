#!/usr/bin/env python3
"""Build publications.html from data/publications.json.

Usage: python3 build.py
"""
import html
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
OWNER = ("Zimmermann", "J.")

SECTIONS = [
    ("preprints", "Preprints", lambda e: e["status"] == "preprint"),
    ("in-press", "In press", lambda e: e["status"] == "in press"),
    ("articles", "Journal articles", lambda e: e["type"] == "article"),
    ("books", "Books and book chapters", lambda e: e["type"] in ("book", "chapter")),
    ("other", "Comments, letters and proceedings", lambda e: True),
]


def esc(s):
    return html.escape(str(s), quote=True)


def author_list(authors):
    names = []
    for a in authors:
        if a.get("ellipsis"):
            names.append(None)
            continue
        if a.get("literal"):
            names.append(esc(a["literal"]))
            continue
        fam, giv = a.get("family") or "", a.get("given") or ""
        name = esc(f"{fam}, {giv}" if giv else fam)
        if fam == OWNER[0] and giv.startswith(OWNER[1]):
            name = f"<strong>{name}</strong>"
        names.append(name)
    if len(names) == 1:
        return names[0]
    out = ""
    for i, n in enumerate(names):
        last = i == len(names) - 1
        if n is None:
            out += ". . . "
            continue
        if last and names[i - 1] is not None:
            out += "&amp; "
        out += n + ("" if last else ", ")
    return out


def editor_list(editors):
    eds = [esc(x.strip()) for x in (editors or "").split(";") if x.strip()]
    if not eds:
        return ""
    if len(eds) == 1:
        s = eds[0]
    elif len(eds) == 2:
        s = f"{eds[0]} &amp; {eds[1]}"
    else:
        s = ", ".join(eds[:-1]) + ", &amp; " + eds[-1]
    return s + (" (Eds.), " if len(eds) > 1 else " (Ed.), ")


def end(title, trans):
    """Closing period unless the title already ends with ? or !."""
    return "" if not trans and title[-1:] in "?!" else "."


def shown(e):
    """Manuscripts under review are listed only when a preprint is available."""
    return e["status"] != "preprint" or bool(e["doi"] or e["url"] or e["preprint_url"])


def link(url, label):
    return f'<a href="{esc(url)}">{esc(label)}</a>'


def entry(e):
    year = e["year"] if e["year"] and e["status"] != "in press" else (
        "in press" if e["status"] == "in press" else "n.d.")
    parts = [f"{author_list(e['authors_list'])} ({year}). "]
    title = esc(e["title"]).rstrip(".")
    trans = f' [{esc(e["title_translated"]).rstrip(".")}]' if e.get("title_translated") else ""
    t = e["type"]
    if t in ("chapter", "conference_paper") and e["book_title"]:
        parts.append(f"{title}{trans}{end(title, trans)} In ")
        parts.append(editor_list(e["editors"]))
        bt = f"<em>{esc(e['book_title'])}</em>"
        extra = [x for x in (e["edition"], f"pp. {e['pages']}" if e["pages"] else None) if x]
        if extra:
            bt += f" ({esc(', '.join(extra))})"
        parts.append(bt + ". ")
        if e["publisher"]:
            parts.append(f"{esc(e['publisher'])}. ")
    elif t == "book":
        parts.append(f"<em>{title}</em>{trans}{end(title, trans)} ")
        if e["publisher"]:
            parts.append(f"{esc(e['publisher'])}. ")
    else:
        parts.append(f"{title}{trans}{end(title, trans)} ")
        if e["journal"]:
            src = f"<em>{esc(e['journal'])}"
            if e["volume"]:
                src += f", {esc(e['volume'])}</em>"
                if e["issue"]:
                    src += f"({esc(e['issue'])})"
            else:
                src += "</em>"
            if e["pages"]:
                src += f", {esc(e['pages'])}"
            parts.append(src + ". ")
    links = []
    if e["doi"]:
        links.append(link(f"https://doi.org/{e['doi']}", "DOI"))
    elif e["url"]:
        links.append(link(e["url"], "Link"))
    if e["preprint_url"]:
        links.append(link(e["preprint_url"], "Preprint"))
    if e["open_data_url"]:
        links.append(link(e["open_data_url"], "Data"))
    notes = []
    if e["shared_authorship"]:
        notes.append(esc(e["shared_authorship"].lstrip("* ").capitalize()))
    if e["registered_report"]:
        notes.append("Registered report")
    tail = ""
    if notes:
        tail += f' <span class="note">{"; ".join(notes)}.</span>'
    if links:
        tail += f' <span class="links">{" · ".join(links)}</span>'
    if e.get("abstract"):
        tail += f'<details><summary>Abstract</summary><p>{esc(e["abstract"])}</p></details>'
    return f'<li>{"".join(parts).strip()}{tail}</li>'


def main():
    pubs = [e for e in json.loads((ROOT / "data" / "publications.json").read_text(encoding="utf-8")) if shown(e)]
    groups = defaultdict(list)
    for e in pubs:
        for key, _, test in SECTIONS:
            if test(e):
                groups[key].append(e)
                break

    def sort_key(e):
        return -(e["year"] or 9999)

    body = []
    nav = []
    for key, label, _ in SECTIONS:
        items = sorted(groups[key], key=sort_key)  # stable: keeps CV order within a year
        if not items:
            continue
        nav.append(f'<a href="#{key}">{label}</a>')
        body.append(f'<h2 id="{key}">{label} <span class="count">{len(items)}</span></h2>')
        if key in ("articles", "books", "other"):
            by_year = defaultdict(list)
            for e in items:
                by_year[e["year"]].append(e)
            for y in sorted(by_year, key=lambda y: -(y or 0)):
                body.append(f"<h3>{y or 'n.d.'}</h3>")
                body.append("<ol>" + "\n".join(entry(e) for e in by_year[y]) + "</ol>")
        else:
            body.append("<ol>" + "\n".join(entry(e) for e in items) + "</ol>")

    template = (ROOT / "templates" / "publications.html").read_text(encoding="utf-8")
    out = (template
           .replace("{{nav}}", " · ".join(nav))
           .replace("{{total}}", str(len(pubs)))
           .replace("{{body}}", "\n".join(body)))
    (ROOT / "publications.html").write_text(out, encoding="utf-8")
    print(f"publications.html: {len(pubs)} entries")


if __name__ == "__main__":
    main()
