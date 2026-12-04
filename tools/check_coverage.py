#!/usr/bin/env python3
"""Confirm that every printed word of the edition reaches the Markdown book.

    python3 tools/check_coverage.py

For each file in book/, every word on its pages in the PDF must appear in
the file, as often as it is printed. Not counted: page numbers, and the
pages tools/book.py lists as skipped. Exits non-zero if anything is missing.
Requires PyMuPDF.
"""
from __future__ import annotations

import html
import os
import re
import sys
from collections import Counter

import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import book as B          # noqa: E402
import extract as X       # noqa: E402


def words(text: str) -> Counter:
    text = text.replace("’", "'").replace("‘", "'").lower()
    return Counter(re.findall(r"[^\W_]+(?:'[^\W_]+)*", text))


def markdown_words(path: str) -> Counter:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    alts = " ".join(re.findall(r'alt="([^"]*)"', text))
    text = re.sub(r"<[^>]+>", " ", text)            # HTML tags
    text = re.sub(r"\]\([^)]*\)", "] ", text)       # link targets
    text = text.replace("*", "").replace("\\", "")  # emphasis and escapes
    return words(html.unescape(text + " " + alts))


def main() -> int:
    doc = pymupdf.open(os.path.join(X.ROOT, B.PDF))
    fonts = X.Fonts(doc)
    missing_total = printed_total = 0
    for u in B.UNITS:
        path = os.path.join(X.ROOT, "book", B.PARTS[u[1]]["dir"], u[2])
        printed = Counter()
        headers = set()
        for n in B.pages(u):
            page = X.read_page(doc, fonts, n)
            for it in page.items:
                if isinstance(it, X.Line):
                    key = (it.text, round(it.x0))
                    if it.bold and it.size <= X.SMALL + 0.1 and key in headers:
                        continue            # a table header repeated at the top of a page
                    if it.bold and it.size <= X.SMALL + 0.1:
                        headers.add(key)
                    printed += words(X.plain(it.runs))
        missing = printed - markdown_words(path)
        printed_total += sum(printed.values())
        if missing:
            missing_total += sum(missing.values())
            print(f"MISSING in {os.path.relpath(path, X.ROOT)}: {dict(missing)}")
    print(f"{printed_total} printed words checked; {missing_total} missing.")
    return 1 if missing_total else 0


if __name__ == "__main__":
    sys.exit(main())
