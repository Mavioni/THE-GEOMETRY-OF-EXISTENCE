#!/usr/bin/env python3
"""Cut the edition PDF into the illustrated Markdown book.

    python3 tools/extract.py

Reads   edition/The-Geometry-of-Everything.pdf
Writes  book/**.md           one file per unit listed in tools/book.py
        book/manifest.json   the reading order and each chapter's parts
        art/paintings/       the cover, the Book paintings, the back cover
        art/plates/          the twenty-six chapter plates
        art/figures/         every other picture

Nothing is retyped. The typesetting decides what each line is: its font,
weight, size, colour and indent say whether it is a title, a teaching, a
quotation, a list item, a table cell, a verse or a caption. Bullets, the
quotation bar and the table rules are read from the page's drawings, and
the pictures are copied out of the PDF byte for byte. Requires PyMuPDF.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field

import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import book as B  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK_DIR = os.path.join(ROOT, "book")
ART_DIR = os.path.join(ROOT, "art")

MARGIN = 74.2         # the left edge of the text
LIST_X = 104.2        # text of a list item
SMALL = 9.5           # table cells
CAPTION = 9.6         # captions and kickers


# ---------------------------------------------------------------------------
# Fonts: the PDF's Type3 fonts only name themselves by reference, so their
# weight and slant are read from each font's descriptor.
# ---------------------------------------------------------------------------

class Fonts:
    def __init__(self, doc):
        self.doc = doc
        self.cache = {}

    def __call__(self, font: str):
        if font in self.cache:
            return self.cache[font]
        m = re.match(r"Type3 \((\d+) 0 R\)", font)
        if m:
            obj = self.doc.xref_object(int(m.group(1)))
            desc = self.doc.xref_object(int(re.search(r"/FontDescriptor (\d+) 0 R", obj).group(1)))
            name = re.search(r"/FontName /\w+\+(\S+)", desc).group(1)
            bold = int(re.search(r"/FontWeight (\d+)", desc).group(1)) >= 600
            italic = re.search(r"/ItalicAngle (-?[\d.]+)", desc).group(1) not in ("0", "0.0")
        else:
            name, bold, italic = font, "Bold" in font, "Italic" in font
        fam = "CG" if name.startswith("Cormorant") else "EB" if name.startswith("EBGaramond") else "SYM"
        if fam == "CG":
            bold = False              # the display face is set in one weight
        self.cache[font] = (fam, bold, italic)
        return self.cache[font]


# ---------------------------------------------------------------------------
# A page: lines, pictures, bullets, quotation bars and table rules
# ---------------------------------------------------------------------------

@dataclass
class Line:
    runs: list               # [(text, fmt)] with fmt in "", "b", "i", "bi"
    x0: float
    y0: float
    x1: float
    y1: float
    size: float
    color: int
    fam: str
    bold: bool
    italic: bool
    bullet: bool = False
    quote: bool = False

    @property
    def text(self) -> str:
        return "".join(t for t, _ in self.runs).strip()

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2


@dataclass
class Picture:
    xref: int
    bbox: tuple
    y0: float


@dataclass
class Page:
    n: int
    items: list = field(default_factory=list)      # Lines and Pictures, in reading order
    rules: list = field(default_factory=list)      # y of each table rule


def read_page(doc, fonts, n) -> Page:
    page = doc[n - 1]
    out = Page(n)
    bullets, bars = [], []
    for d in page.get_drawings():
        r = d["rect"]
        fill = d.get("fill") or (1, 1, 1)
        if r.width > 400 and r.height > 400:
            continue                                       # the page itself
        if r.width < 6 and r.height < 6 and sum(fill) < 1:
            bullets.append((r.y0 + r.y1) / 2)              # a list bullet
        elif r.width < 4 and r.height > 10:
            bars.append((r.y0, r.y1))                      # a quotation bar
        elif r.height < 2 and r.width > 30 and sum(fill) > 2.4:
            out.rules.append((r.y0 + r.y1) / 2)            # a table rule
    out.rules = sorted(set(round(y, 1) for y in out.rules))

    links = []
    for lk in page.get_links():
        target = lk.get("uri") or (f"@page:{lk['page'] + 1}" if lk.get("page", -1) >= 0 else None)
        if target:
            links.append((lk["from"], target))

    def link_at(bbox):
        cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
        for r, target in links:
            if r.x0 - 1 <= cx <= r.x1 + 1 and r.y0 - 1 <= cy <= r.y1 + 1:
                return target
        return None

    for b in page.get_text("rawdict")["blocks"]:
        if b["type"] == 1:
            continue
        for ln in b["lines"]:
            for s in ln["spans"]:
                s["text"] = "".join(c["c"] for c in s["chars"])
            spans = [s for s in ln["spans"] if s["text"]]
            if not spans:
                continue
            first = next((s for s in spans if s["text"].strip()), spans[0])
            fam, bold, italic = fonts(first["font"])
            if first["font"].startswith("DejaVuSerif") and first["size"] < 9 and ln["bbox"][1] > 750:
                continue                                   # the page number
            runs = []
            for s in spans:
                f_fam, f_bold, f_italic = fonts(s["font"])
                fmt = ("b" if f_bold else "") + ("i" if f_italic else "")
                # a link may cover only part of a span: split it where the link starts and ends
                piece, piece_target = "", None
                for c in s["chars"]:
                    target = link_at(c["bbox"]) if c["c"].strip() else piece_target
                    if piece and target != piece_target:
                        runs.append((piece, fmt + (f"|{piece_target}" if piece_target else "")))
                        piece = ""
                    piece += c["c"]
                    piece_target = target
                if piece:
                    runs.append((piece, fmt + (f"|{piece_target}" if piece_target else "")))
            x0, y0, x1, y1 = ln["bbox"]
            line = Line(runs, x0, y0, x1, y1, round(first["size"], 1), first["color"], fam, bold, italic)
            if line.text:
                line.bullet = any(y0 - 2 <= by <= y1 + 2 for by in bullets) and x0 > MARGIN + 20
                line.quote = any(a - 2 <= line.cy <= z + 2 for a, z in bars)
                out.items.append(line)

    for im in page.get_image_info(xrefs=True):
        if not im["xref"]:
            continue                                       # the cover's background wash
        out.items.append(Picture(im["xref"], tuple(im["bbox"]), im["bbox"][1]))
    out.items.sort(key=lambda it: (round(it.y0), it.x0 if isinstance(it, Line) else 0))
    return out


def rows(page: Page):
    """Group a page's lines into rows that share a baseline (table cells)."""
    out, cur = [], []
    for it in page.items:
        if isinstance(it, Picture):
            if cur:
                out.append(cur)
                cur = []
            out.append(it)
            continue
        if cur and abs(it.y0 - cur[0].y0) > 4:
            out.append(cur)
            cur = []
        cur.append(it)
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------------------
# Markdown helpers
# ---------------------------------------------------------------------------

def esc(text: str) -> str:
    text = text.replace("\\", "\\\\")
    text = re.sub(r"([*_`])", r"\\\1", text)
    text = re.sub(r"\[(?=[^\]]*\]\()", r"\\[", text)
    return text.replace("<", "&lt;")


def join(a: list, b: list) -> list:
    """Join two lines of runs as a reader reads them."""
    if not a:
        return list(b)
    if not b:
        return list(a)
    tail = a[-1][0].rstrip()
    if re.search(r"\w-$", tail) or tail.endswith("—"):
        return a[:-1] + [(tail, a[-1][1])] + list(b)
    return a + [(" ", "")] + list(b)


def md(runs: list) -> str:
    merged = []
    for t, f in runs:
        if not t:
            continue
        if not t.strip():
            if merged:
                merged[-1][0] += t
            else:
                merged.append([t, ""])
            continue
        if merged and merged[-1][1] == f:
            merged[-1][0] += t
        else:
            merged.append([t, f])
    out = []
    for t, f in merged:
        lead = t[:len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        core = re.sub(r"\s+", " ", t.strip())
        if not core:
            out.append(" ")
            continue
        style, _, target = f.partition("|")
        wrap = {"": "", "i": "*", "b": "**", "bi": "***"}[style]
        body = wrap + esc(core) + wrap
        if target:
            body = f"[{body}]({target})"
        out.append(lead + body + trail)
    s = re.sub(r"\s+", " ", "".join(out)).strip()
    s = re.sub(r"\s*\x01\s*", "<br>", s)
    return s


def plain(runs: list) -> str:
    s = "".join(t for t, _ in runs).replace("\x01", " ")
    return re.sub(r"\s+", " ", s).strip()


def rel(src: str, dst: str) -> str:
    return os.path.relpath(dst, os.path.dirname(src)).replace(os.sep, "/")


# ---------------------------------------------------------------------------
# Blocks
# ---------------------------------------------------------------------------

@dataclass
class Block:
    kind: str
    data: dict = field(default_factory=dict)


def is_table_line(ln: Line) -> bool:
    return ln.size <= 10.6 and ln.size != CAPTION and ln.x0 >= MARGIN + 6 and not ln.quote


class Builder:
    def __init__(self, unit):
        self.unit = unit
        self.blocks: list[Block] = []
        self.section = None
        self.last_y = None           # top of the previous line on this page
        self.page_rules: list = []
        self.prev_short = False

    @property
    def last(self):
        return self.blocks[-1] if self.blocks else None

    def add(self, kind, **data):
        self.blocks.append(Block(kind, data))
        return self.blocks[-1]

    def row(self, row: list, first_on_page: bool):
        ln = row[0]
        gap = None if (first_on_page or self.last_y is None) else ln.y0 - self.last_y
        self._row(row, ln, gap, first_on_page)
        self.last_y = ln.y0

    def _row(self, row, ln, gap, first_on_page):
        text = " ".join(x.text for x in row)
        runs = []
        for x in row:
            runs = join(runs, x.runs)

        # display type -----------------------------------------------------
        if ln.fam == "CG" and ln.size >= 25:
            if self.last and self.last.kind == "title" and gap is not None and gap < 40:
                self.last.data["text"] += " " + text
            elif any(b.kind == "title" for b in self.blocks):
                if text != next(b for b in self.blocks if b.kind == "title").data["text"]:
                    self.add("h2", runs=runs)
            else:
                self.add("title", text=text)
            return
        if ln.fam == "CG" and ln.size >= 20:
            m = re.match(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X) · (?:([◆●◇○∎]) )?(.+)$", text)
            if self.unit[4] == "chapter" and m:
                self.section = m.group(3)
                self.add("movement", roman=m.group(1), mark=m.group(2) or "", name=m.group(3))
            else:
                self.section = text
                self.add("h2", runs=runs)
            return
        if ln.fam == "CG" and ln.size >= 15:
            self.add("h3", runs=runs)
            return
        # kicker: CHAPTER ONE, BOOK ONE, THE SUMMIT --------------------------
        if ln.size == CAPTION and not ln.italic and text.upper() == text and len(row) == 1 \
                and not any(b.kind == "title" for b in self.blocks):
            self.add("kicker", text=text)
            return
        # captions -----------------------------------------------------------
        if ln.size == CAPTION and ln.italic and len(row) == 1:
            if self.last and self.last.kind == "figure" and not self.last.data.get("caption_closed"):
                self.last.data["caption"] = join(self.last.data.get("caption") or [], runs)
            elif self.last and self.last.kind == "caption" and gap is not None and gap < 16:
                self.last.data["runs"] = join(self.last.data["runs"], runs)
            else:
                self.add("caption", runs=runs)
            return
        if self.last and self.last.kind == "figure":
            self.last.data["caption_closed"] = True
        # tables -------------------------------------------------------------
        if all(is_table_line(x) for x in row):
            self.table_row(row, gap, first_on_page)
            return
        # quotations (an ochre bar at the left) ------------------------------
        if ln.quote:
            self.quote_row(runs, ln, gap)
            return
        # verse --------------------------------------------------------------
        if (self.section == "The Song" or self.unit[2].endswith("law-of-the-sophont.md")) and ln.italic \
                and all(f.split("|")[0] in ("i", "bi") for t, f in runs if t.strip()):
            entry = (ln.x0 > MARGIN + 6, runs)
            if self.last and self.last.kind == "verse" and gap is not None and gap < 24:
                self.last.data["stanzas"][-1].append(entry)
            elif self.last and self.last.kind == "verse":
                self.last.data["stanzas"].append([entry])
            else:
                self.add("verse", stanzas=[[entry]])
            return
        # numbered lists set as text: "1. Existence Needs No Permission" ------
        m = re.match(r"^(\d+)\. ", ln.text)
        in_bullets = self.last and self.last.kind == "list" and not self.last.data["ordered"]
        if m and in_bullets and LIST_X - 3 <= ln.x0 and not ln.bullet:
            m = None                         # "725. Grade B." continues a bulleted item
        if m and ln.x0 > MARGIN + 8 and not ln.bullet:
            n = int(m.group(1))
            body = [(re.sub(r"^\s*\d+\.\s*", "", runs[0][0]), runs[0][1])] + runs[1:]
            if self.last and self.last.kind == "list" and self.last.data["ordered"] and \
                    (gap is None or gap < 30):
                self.last.data["items"].append(body)
                self.last.data["numbers"].append(n)
            else:
                self.add("list", ordered=True, items=[body], numbers=[n])
            return
        if self.last and self.last.kind == "list" and self.last.data["ordered"] and \
                LIST_X - 20 <= ln.x0 and not ln.bullet and gap is not None and gap < 24:
            items = self.last.data["items"]
            items[-1] = join(items[-1], runs)            # a numbered item's wrapped line
            return
        # bulleted lists -----------------------------------------------------
        if LIST_X - 3 <= ln.x0 < LIST_X + 20:
            in_list = self.last and self.last.kind == "list" and not self.last.data["ordered"]
            starts = ln.bullet or text.startswith("★") or \
                (runs[0][1].split("|")[0] in ("b", "bi") and not (in_list and not self.prev_short))
            if in_list and not starts:
                items = self.last.data["items"]
                new_sentence = re.match(r"[“\"(]?[A-Z]", ln.text) is not None
                items[-1] = (items[-1] + [("\x01", "")] + runs) if (self.prev_short and new_sentence) \
                    else join(items[-1], runs)
            elif in_list:
                self.last.data["items"].append(runs)
            else:
                self.add("list", ordered=False, items=[runs])
            self.prev_short = ln.x1 < 470
            return
        # running text -------------------------------------------------------
        self.paragraph(runs, ln, gap, first_on_page)

    def paragraph(self, runs, ln, gap, first_on_page):
        cls = "italic" if all(f.split("|")[0] in ("i", "bi") for t, f in runs if t.strip()) else "body"
        if ln.x0 > MARGIN + 15 and cls == "italic":
            cls = "centred"
        last = self.last
        cont = False
        if last and last.kind == "para" and last.data["cls"] == cls:
            if first_on_page:
                cont = last.data.get("open", False)
            elif gap is not None and gap < 24:
                cont = True
        lead_bold = runs[0][1].split("|")[0] in ("b", "bi") and runs[0][0].strip()
        if cont and lead_bold and (re.match(r"\s*\d+\.\d+\b", runs[0][0]) or not last.data.get("open")):
            cont = False                     # a new teaching, or a new bold-led paragraph
        if cont:
            last.data["runs"] = join(last.data["runs"], runs)
        else:
            last = self.add("para", cls=cls, runs=runs)
        last.data["open"] = ln.x1 > 470          # a full line runs on to the next page

    def quote_row(self, runs, ln, gap):
        if self.last and self.last.kind == "quote" and gap is not None and gap < 40:
            paras = self.last.data["paras"]
            prev = plain(paras[-1])
            if gap >= 24 or ln.text.startswith(("—", "THE LAW")):
                paras.append(runs)
            elif prev[-1:].isalpha() and ln.text[:1].isupper() and ln.italic:
                paras[-1] = paras[-1] + [("\x01", "")] + runs       # a line of verse
            else:
                paras[-1] = join(paras[-1], runs)
        else:
            self.add("quote", paras=[runs])

    def table_row(self, row, gap, first_on_page):
        tab = self.last if (self.last and self.last.kind == "table") else None
        y = row[0].y0
        if tab is None or (gap is not None and gap > 60):
            tab = self.add("table", records=[], last_y=None)
        d = tab.data
        if not d["records"] or first_on_page or any(d["last_y"] < r < y for r in self.page_rules):
            d["records"].append([])
        d["records"][-1].append(row)
        d["last_y"] = y


def finish_table(block: Block):
    """Assign every piece of a table to a column, and find its header."""
    records = block.data["records"]
    xs = sorted({round(ln.x0) for rec in records for row in rec for ln in row})
    cols = []
    for x in xs:
        if cols and x - cols[-1][-1] < 12:
            cols[-1].append(x)
        else:
            cols.append([x])
    starts = [c[0] for c in cols]

    def col(ln):
        best = 0
        for i, s in enumerate(starts):
            if ln.x0 >= s - 6:
                best = i
        return best

    table = []
    for rec in records:
        cells = [[] for _ in starts]
        for row in rec:
            for ln in row:
                i = col(ln)
                cells[i] = join(cells[i], ln.runs)
        table.append(cells)
    head = None
    first = [ln for row in records[0] for ln in row] if records else []
    if first and all(ln.bold and ln.size <= SMALL + 0.1 for ln in first):
        head, table = table[0], table[1:]
    if head:                                   # the header repeats at the top of each page
        table = [r for r in table if [plain(c) for c in r] != [plain(c) for c in head]]
    keep = [i for i in range(len(starts)) if any(r[i] for r in table) or (head and head[i])]
    table = [[r[i] for i in keep] for r in table]
    head = [head[i] for i in keep] if head else None
    return head, table


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def render(blocks, unit, out_path, linkify=None) -> str:
    out = []
    w = out.append
    for b in blocks:
        d, k = b.data, b.kind
        if k == "kicker":
            w(f"<sub>{d['text']}</sub>\n")
        elif k == "title":
            w(f"# {esc(d['text'])}\n")
        elif k == "h2":
            w("## " + md(d["runs"]) + "\n")
        elif k == "h3":
            w("### " + md(d["runs"]) + "\n")
        elif k == "movement":
            mark = f" {d['mark']}" if d["mark"] else ""
            w(f"## {d['roman']} ·{mark} {esc(d['name'])}\n")
        elif k == "quote":
            w("\n>\n".join("> " + md(runs) for runs in d["paras"]) + "\n")
        elif k == "verse":
            stanzas = []
            for st in d["stanzas"]:
                stanzas.append("<br>\n".join(("&emsp;" if indent else "") + md(runs) for indent, runs in st))
            w("\n\n".join(stanzas) + "\n")
        elif k == "list":
            for j, item in enumerate(d["items"]):
                body = item[0][0][1:] if item and item[0][0].startswith("\x00") else md(item)
                body = body.replace("<br>", "  \n  ")
                w(f"{d['numbers'][j]}. {body}" if d["ordered"] else f"- {body}")
            w("")
        elif k == "table":
            head, body = finish_table(b)
            n = max([len(r) for r in body] + [len(head or [])])
            if not body:
                body = [[[] for _ in range(n)] for _ in range(6)]        # blank rows to write in

            def cell(runs):
                s = md(runs).replace("|", "\\|")
                return linkify(s) if linkify else s
            w("| " + " | ".join(md(c).replace("|", "\\|") for c in (head or [[]] * n)) + " |")
            w("|" + "---|" * n)
            for r in body:
                w("| " + " | ".join(cell(c) for c in r + [[]] * (n - len(r))) + " |")
            w("")
        elif k == "figure":
            src = rel(out_path, d["path"])
            alt = plain(d.get("caption") or []) or d.get("alt") or f"A picture from {unit[3]}"
            w(f'<p align="center"><img src="{src}" alt="{alt.replace(chr(34), "&quot;")}" width="{d["width"]}"></p>\n')
            if d.get("caption"):
                w(f'<p align="center"><sub><i>{md(d["caption"]).replace("*", "")}</i></sub></p>\n')
        elif k == "caption":
            w(f'<p align="center"><sub><i>{md(d["runs"]).replace("*", "")}</i></sub></p>\n')
        elif k == "para":
            t = re.sub(r"^(\d+)\. ", r"\1\\. ", md(d["runs"]))
            w(f'<p align="center"><i>{t.replace("*", "")}</i></p>\n' if d["cls"] == "centred" else t + "\n")
    if not any(b.kind == "title" for b in blocks):
        out.insert(0, f"# {esc(unit[3])}\n")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def navigation(i, units) -> str:
    path = units[i]["path"]
    bits = []
    if i:
        bits.append(f"[← {units[i - 1]['title']}]({rel(path, units[i - 1]['path'])})")
    bits.append(f"[Contents]({rel(path, 'book/README.md')})")
    if i + 1 < len(units):
        bits.append(f"[{units[i + 1]['title']} →]({rel(path, units[i + 1]['path'])})")
    return "\n---\n\n<p align=\"center\">" + " &nbsp;·&nbsp; ".join(bits) + "</p>\n"


# ---------------------------------------------------------------------------
# What the manifest records about each chapter
# ---------------------------------------------------------------------------

def collect(blocks, mu):
    section = None
    if mu["kind"] == "chapter":
        mu["movements"] = []
    for b in blocks:
        k, d = b.kind, b.data
        if k == "kicker":
            mu["kicker"] = d["text"]
        elif k == "para" and section is None and mu["kind"] == "chapter" and d["cls"] == "italic" \
                and "subtitle" not in mu:
            mu["subtitle"] = plain(d["runs"])
        elif k == "quote" and section is None and mu["kind"] == "chapter":
            for runs in d["paras"]:
                t = plain(runs)
                if t.startswith("THE LAW"):
                    mu["law"] = re.sub(r"^THE LAW\s*·\s*", "", t)
                elif t.startswith("—"):
                    mu.setdefault("epigraph", {})["source"] = t.lstrip("— ")
                else:
                    mu.setdefault("epigraph", {})["text"] = t
        elif k == "para" and mu["kind"] == "opener" and d["cls"] in ("italic", "centred"):
            mu["intro"] = plain(d["runs"])
        elif k == "movement":
            section = d["name"]
            mu["movements"].append(dict(roman=d["roman"], mark=d["mark"], name=d["name"]))
        elif k == "para" and section == "The Teaching" and re.match(r"\d+\.\d+ ", plain(d["runs"])):
            mu.setdefault("teachings", []).append(plain(d["runs"]))
        elif k == "table" and section in ("The Practice", "The Ledger", "The Five Scales"):
            head, body = finish_table(b)
            mu[section.split()[-1].lower()] = [[plain(r[0]), plain(r[-1])] for r in body if r]
        elif k in ("quote", "para") and section == "The Reversal":
            text = " ".join(plain(p) for p in d["paras"]) if k == "quote" else plain(d["runs"])
            mu["reversal"] = (mu.get("reversal", "") + " " + text).strip()
        elif k == "verse" and section == "The Song":
            mu["song"] = [plain(runs) for st in d["stanzas"] for _, runs in st]
        elif k == "h3" and section in ("The Tale", "The Secret"):
            mu[section.split()[-1].lower()] = plain(d["runs"])


# ---------------------------------------------------------------------------
# The whole book
# ---------------------------------------------------------------------------

def chapter_link(title, src, units) -> str:
    tgt = next((x for x in units if x["title"] == title and x["kind"] == "chapter"), None)
    return f"[{esc(title)}]({rel(src, tgt['path'])})" if tgt else esc(title)


def link_chapters(cell, src, by_number, units) -> str:
    """In the Index of Situations, chapter numbers become links."""
    def rep(m):
        tgt = by_number.get(int(m.group(0)))
        return f"[{m.group(0)}]({rel(src, tgt['path'])})" if tgt else m.group(0)
    km = next(x for x in units if x["title"] == "The Kept Middle")
    head, sep, tail = cell.rpartition("Then ")
    if not re.fullmatch(r"[\d, ]*(The Kept Middle)?[\d, ]*\.?", tail.strip()):
        return cell
    tail = re.sub(r"\b\d{1,2}\b", rep, tail)
    tail = tail.replace("The Kept Middle", f"[The Kept Middle]({rel(src, km['path'])})")
    return head + sep + tail


def page_target(n, entry, units) -> str:
    """A link to a page becomes a link to the file that holds it."""
    for u in units:
        if n in u["pages"]:
            return rel(entry["path"], u["path"]) if u is not entry else "#"
    nxt = min((u for u in units if u["pages"][0] > n), key=lambda u: u["pages"][0], default=units[-1])
    return rel(entry["path"], nxt["path"])


def link_chapter_mentions(text, entry, by_number) -> str:
    """The book's "(chapter 8)" cross-references become links to chapter 8."""
    def rep(m):
        tgt = by_number.get(int(m.group(2)))
        if not tgt or tgt is entry:
            return m.group(0)
        return f"{m.group(1)}[chapter {m.group(2)}]({rel(entry['path'], tgt['path'])})"
    body, sep, nav = text.rpartition("\n---\n")
    body = re.sub(r"(\(|\bsee |, )chapter (\d{1,2})\b(?![^\[]*\])", rep, body)
    return body + sep + nav


def cycle_links(text, src, units) -> str:
    """In the monthly cycle, each day's reading links to its pages."""
    out = []
    for piece in text.split(" · "):
        name = re.sub(r"^\d+ · ", "", piece)
        tgt = next((u for u in units if u["title"] == name), None)
        out.append(f"[{esc(piece)}]({rel(src, tgt['path'])})" if tgt else esc(piece))
    return " · ".join(out)


def main():
    doc = pymupdf.open(os.path.join(ROOT, B.PDF))
    fonts = Fonts(doc)
    for d in ("paintings", "plates", "figures"):
        full = os.path.join(ART_DIR, d)
        if os.path.isdir(full):
            shutil.rmtree(full)
        os.makedirs(full)
    for part in B.PARTS:
        full = os.path.join(BOOK_DIR, part["dir"])
        if os.path.isdir(full):
            shutil.rmtree(full)
        os.makedirs(full)

    units, number = [], 0
    for u in B.UNITS:
        _, part, file, title, kind = u
        entry = dict(path=f"book/{B.PARTS[part]['dir']}/{file}", title=title, kind=kind, part=part,
                     pages=B.pages(u))
        if kind == "chapter":
            number += 1
            entry["number"] = number
        units.append(entry)
    by_number = {u["number"]: u for u in units if u.get("number")}

    saved = {}            # xref -> art path, so a picture used twice is stored once

    def save_picture(xref, unit, entry, page_no):
        if xref in saved:
            return saved[xref]
        info = doc.extract_image(xref)
        ext = "jpg" if info["ext"] in ("jpeg", "jpg") else info["ext"]
        part = B.PARTS[unit[1]]
        if ext == "jpg" and info["height"] > info["width"]:            # a painting
            if page_no == doc.page_count:
                name = "back-cover"
            elif part["painting"] and unit[4] == "opener":
                name = part["painting"]
            else:
                name = "cover"
            path = f"art/paintings/{name}.{ext}"
        elif unit[4] == "chapter" and "plate" not in entry:
            path = f"art/plates/{unit[2][:-3]}.{ext}"
            entry["plate"] = path
        else:
            stem = f"{part['dir'][0]}-" + re.sub(r"^\d+-", "", unit[2][:-3])
            k = sum(1 for p in saved.values() if os.path.basename(p).startswith(stem)) + 1
            path = f"art/figures/{stem}" + (f"-{k}" if k > 1 else "") + f".{ext}"
        with open(os.path.join(ROOT, path), "wb") as f:
            f.write(info["image"])
        saved[xref] = path
        return path

    built = []
    for i, u in enumerate(B.UNITS):
        entry = units[i]
        out_path = os.path.join(ROOT, entry["path"])
        bld = Builder(u)
        figures = []
        for n in B.pages(u):
            page = read_page(doc, fonts, n)
            bld.page_rules = page.rules
            first = True
            for r in rows(page):
                if isinstance(r, Picture):
                    path = save_picture(r.xref, u, entry, n)
                    painting = "/paintings/" in path
                    if any(f.kind == "figure" and f.data["path"].endswith(path) for f in bld.blocks):
                        continue                   # the same picture twice on one unit's pages
                    width = 300 if painting else min(420, int((r.bbox[2] - r.bbox[0]) * 1.6))
                    alt = f"{B.PARTS[u[1]]['kicker']}: {B.PARTS[u[1]]['name']}" if painting and u[4] == "opener" \
                        else ("The cover of The Geometry of Everything" if path.endswith("/cover.jpg") else
                              "The back cover" if path.endswith("/back-cover.jpg") else "")
                    bld.add("figure", path=os.path.join(ROOT, path), caption=None, width=width, alt=alt)
                    if not painting:
                        figures.append(bld.last)
                    bld.last_y = r.bbox[3]
                    continue
                bld.row(r, first)
                first = False

        built.append((i, u, entry, out_path, bld, figures))

    # a picture printed without a caption borrows the caption it has elsewhere
    captions = {}
    for *_, bld, figures in built:
        for f in figures:
            if f.data.get("caption"):
                captions.setdefault(f.data["path"], f.data["caption"])
    for i, u, entry, out_path, bld, figures in built:
        for b in bld.blocks:
            if b.kind == "figure" and not b.data.get("caption") and not b.data.get("alt"):
                if b.data["path"] in captions:
                    b.data["alt"] = plain(captions[b.data["path"]])
                elif os.path.basename(b.data["path"]) in B.ALT:
                    b.data["alt"] = B.ALT[os.path.basename(b.data["path"])]
                elif "/plates/" in b.data["path"]:
                    b.data["alt"] = f"The plate of chapter {entry['number']}, {entry['title']}"
        linkify = None
        if u[2].startswith("04-index-of-situations"):
            linkify = (lambda c, _p=entry["path"]: link_chapters(c, _p, by_number, units))
        if u[4] == "opener":
            for b in bld.blocks:
                if b.kind == "list" and b.data["ordered"]:
                    b.data["items"] = [[("\x00" + chapter_link(plain(it), entry["path"], units), "")]
                                       for it in b.data["items"]]
        collect(bld.blocks, entry)
        entry["figures"] = [dict(path=os.path.relpath(f.data["path"], ROOT).replace(os.sep, "/"),
                                 caption=plain(f.data.get("caption") or [])) for f in figures]
        if u[2].startswith("02-the-monthly"):
            for b in bld.blocks:
                if b.kind == "list" and b.data["ordered"]:
                    b.data["items"] = [[("\x00" + cycle_links(plain(it), entry["path"], units), "")]
                                       for it in b.data["items"]]
        text = render(bld.blocks, u, out_path, linkify) + navigation(i, units)
        text = link_chapter_mentions(text, entry, by_number)
        text = re.sub(r"\]\(@page:(\d+)\)", lambda m: "](" + page_target(int(m.group(1)), entry, units) + ")", text)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        entry["words"] = len(re.findall(r"\w+", text))
        print(f"  {entry['path']:<58} pp. {entry['pages'][0]}-{entry['pages'][-1]}")

    manifest = dict(title=B.TITLE, subtitle=B.SUBTITLE, author=B.AUTHOR, edition=B.EDITION,
                    pdf=B.PDF, pages=doc.page_count, parts=B.PARTS, units=units,
                    paintings={os.path.splitext(os.path.basename(p))[0]: p
                               for p in saved.values() if "/paintings/" in p})
    with open(os.path.join(BOOK_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    print(f"wrote {len(units)} files to book/ and {len(saved)} pictures to art/")


if __name__ == "__main__":
    main()
