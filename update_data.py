#!/usr/bin/env python3
"""Copy the publication database into data/publications.json.

Usage: python3 update_data.py path/to/publikationen.json

Keeps only the fields the website uses. Where the source marks an author list as
incomplete (authors_incomplete), the omission is marked as an APA ellipsis at the
position the source citation shows it.
"""
import json
import re
import sys
from pathlib import Path

KEEP = ["id", "type", "status", "peer_reviewed", "year", "authors_list", "title", "title_translated",
        "language", "journal", "volume", "issue", "pages", "book_title", "editors", "edition",
        "publisher", "place", "doi", "url", "preprint_url", "open_data_url", "shared_authorship",
        "registered_report", "abstract"]


def with_ellipsis(entry):
    authors = entry["authors_list"]
    if not entry.get("authors_incomplete"):
        return authors
    head = (entry.get("citation_cv") or "").replace(". . .", "…").split("(")[0]
    out = []
    for a in authors:
        fam = a.get("family") or a.get("literal") or ""
        if re.search(r"…\s*&?\s*" + re.escape(fam), head):
            out.append({"ellipsis": True})
        out.append(a)
    return out


def main(src):
    db = json.loads(Path(src).read_text(encoding="utf-8"))
    out = []
    for e in db:
        rec = {k: e.get(k) for k in KEEP}
        rec["authors_list"] = with_ellipsis(e)
        out.append(rec)
    dest = Path(__file__).parent / "data" / "publications.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dest}: {len(out)} entries")


if __name__ == "__main__":
    main(sys.argv[1])
