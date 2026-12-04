#!/usr/bin/env python3
"""Write the pages that are built from the book rather than cut from it.

    python3 tools/build_pages.py

Reads   book/manifest.json   (written by extract.py)
Writes  book/README.md       the contents, with every part, chapter and Law
        art/README.md        the gallery: paintings, plates and figures
        workbook/*.md        a practice sheet for every chapter, the
                             Ninety-Day Trial and the Respect Ledger
Standard library only.
"""
from __future__ import annotations

import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rel(src: str, dst: str) -> str:
    return os.path.relpath(os.path.join(ROOT, dst), os.path.dirname(os.path.join(ROOT, src))).replace(os.sep, "/")


def pages(u) -> str:
    a, b = u["pages"][0], u["pages"][-1]
    return f"p. {a}" if a == b else f"pp. {a}–{b}"


def esc(s: str) -> str:
    return s.replace("|", "\\|").replace("*", "\\*")


def write(path: str, text: str):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def unit(m, title):
    return next(u for u in m["units"] if u["title"] == title)


# ---------------------------------------------------------------------------
# book/README.md: the contents
# ---------------------------------------------------------------------------

def contents(m):
    src = "book/README.md"
    units = m["units"]
    out = [
        f'<p align="center"><img src="{rel(src, m["paintings"]["cover"])}" alt="The cover of The Geometry of Everything" width="240"></p>',
        '<h1 align="center">Contents</h1>',
        f'<p align="center"><i>{m["title"]} · {m["subtitle"]}</i><br>{m["author"]} · {m["edition"]}</p>',
        "",
        "> **New here?** Begin with [How to Carry This Book](0-opening/01-how-to-carry-this-book.md). "
        "Every page ends with a link to the next one, so you can read straight through. "
        "Each chapter opens with one **Law**, a single sentence to learn by heart; they are listed below. "
        "To look something up by what is happening in your life, use the "
        "[Index of Situations](7-at-the-back/04-index-of-situations.md).",
        "",
    ]
    for part in m["parts"]:
        mine = [u for u in units if u["part"] == part["n"]]
        heading = part["name"] if part["n"] in (0, 7) else f"{part['kicker']} · {part['name']}"
        out += [f"## {heading}", ""]
        opener = next((u for u in mine if u["kind"] == "opener"), None)
        if part["painting"]:
            img = m["paintings"][part["painting"]]
            out += [f'<a href="{rel(src, opener["path"])}"><img src="{rel(src, img)}" '
                    f'alt="{part["kicker"]}: {part["name"]}" width="110" align="left"></a>', ""]
        if opener and opener.get("intro"):
            out += [f"*{opener['intro']}*", ""]
        for u in mine:
            if u["kind"] == "opener":
                continue
            link = rel(src, u["path"])
            if u["kind"] == "chapter":
                sub = f" · *{u['subtitle']}*" if u.get("subtitle") else ""
                out.append(f"{u['number']}. [{u['title']}]({link}){sub} <sub>{pages(u)}</sub>  ")
                out.append(f"   <sub>THE LAW</sub> {u.get('law', '')}")
            else:
                out.append(f"- [{u['title']}]({link}) <sub>{pages(u)}</sub>")
        out.append("")
        if part["painting"]:
            out += ['<br clear="left">', ""]
    out += [
        "---",
        "",
        '<p align="center"><a href="../README.md">Home</a> &nbsp;·&nbsp; '
        '<a href="../art/README.md">Gallery</a> &nbsp;·&nbsp; '
        '<a href="../workbook/README.md">Workbook</a> &nbsp;·&nbsp; '
        f'<a href="../{m["pdf"]}">The PDF</a></p>',
    ]
    write(src, "\n".join(out))


# ---------------------------------------------------------------------------
# art/README.md: the gallery
# ---------------------------------------------------------------------------

def grid(cells, cols=3):
    out = ["| " + " | ".join([""] * cols) + " |", "|" + ":---:|" * cols]
    for i in range(0, len(cells), cols):
        row = cells[i:i + cols] + [""] * (cols - len(cells[i:i + cols]))
        out.append("| " + " | ".join(row) + " |")
    return out


def gallery(m):
    src = "art/README.md"
    p = m["paintings"]
    out = [
        "# The Gallery",
        "",
        "Every picture in the book, in reading order. The paintings open the book, each of its five "
        "Books and the Summit; the plates open the chapters; the figures illustrate the Opening and "
        "the mathematics of the Summit. Select a picture to see it full size, or its title to read "
        "the page it belongs to.",
        "",
        "## The paintings",
        "",
    ]
    cells = [f'<a href="{rel(src, p["cover"])}"><img src="{rel(src, p["cover"])}" alt="The cover" width="200"></a><br><sub>The cover</sub>']
    for part in m["parts"]:
        if part["painting"]:
            label = f"{part['kicker']} · {part['name']}"
            cells.append(f'<a href="{rel(src, p[part["painting"]])}"><img src="{rel(src, p[part["painting"]])}" '
                         f'alt="{label}" width="200"></a><br><sub>{label}</sub>')
    cells.append(f'<a href="{rel(src, p["back-cover"])}"><img src="{rel(src, p["back-cover"])}" alt="The back cover" width="200"></a><br><sub>The back cover</sub>')
    out += grid(cells) + ["", "## The chapter plates", ""]
    cells = []
    for u in m["units"]:
        if u["kind"] == "chapter":
            cells.append(f'<a href="{rel(src, u["plate"])}"><img src="{rel(src, u["plate"])}" '
                         f'alt="The plate of chapter {u["number"]}, {u["title"]}" width="200"></a>'
                         f'<br><sub><a href="{rel(src, u["path"])}"><b>{u["number"]} · {u["title"]}</b></a>'
                         f'<br><i>{u.get("subtitle", "")}</i></sub>')
    out += grid(cells) + ["", "## The figures", ""]
    seen = set()
    for u in m["units"]:
        for f in u.get("figures", []):
            if "/figures/" not in f["path"] or f["path"] in seen:
                continue
            seen.add(f["path"])
            cap = f["caption"] or "(printed without a caption)"
            out += [f'<a href="{rel(src, f["path"])}"><img src="{rel(src, f["path"])}" alt="{esc(f["caption"])}" width="240" align="left"></a>',
                    "",
                    f"**[{u['title']}]({rel(src, u['path'])})** <sub>{pages(u)}</sub>  ",
                    f"*{esc(cap)}*",
                    "",
                    '<br clear="left">',
                    ""]
    out += ["---", "", '<p align="center"><a href="../README.md">Home</a> &nbsp;·&nbsp; '
            '<a href="../book/README.md">Contents</a></p>']
    write(src, "\n".join(out))


# ---------------------------------------------------------------------------
# workbook/: practice sheets
# ---------------------------------------------------------------------------

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def sheet(m, u, prev_u, next_u):
    src = f"workbook/{os.path.basename(u['path'])}"
    part = m["parts"][u["part"]]
    # a sheet to write on: where the edition lost its blanks, print them (edition/corrections.md, 2)
    practice = {k: re.sub(r"(\w) ([,.])(?=\s|$)", r"\1 \\_\\_\\_\\_\\_\2", v) for k, v in u.get("practice", [])}
    out = [
        f"<sub>WORKBOOK · {part['kicker'].upper()} · {part['name'].upper()}</sub>",
        "",
        f"# {u['number']} · {u['title']}",
        "",
        f"*{u.get('subtitle', '')}* &nbsp;·&nbsp; [Read the chapter]({rel(src, u['path'])}) <sub>({pages(u)})</sub>",
        "",
        f"> **THE LAW** · *{u.get('law', '')}*",
        "",
        "## The Practice",
        "",
        "*One practice at a time: choose one, keep it until it runs without effort, then add the next.* "
        "(How to Carry This Book)",
        "",
    ]
    for label in ("DAILY", "DOSE", "GRADE", "HOW YOU WILL KNOW"):
        if label in practice:
            out += [f"**{label.capitalize()}.** {practice[label]}", ""]
    out += ["Tick each day you did it:", "",
            "| | " + " | ".join(DAYS) + " |", "|---|" + ":---:|" * 7]
    for w in range(1, 5):
        out.append(f"| Week {w} | " + " | ".join(["☐"] * 7) + " |")
    out.append("")
    if "WEEKLY" in practice:
        out += [f"**Weekly.** {practice['WEEKLY']}", "",
                "| Week | My answer |", "|---|---|"] + [f"| {w} | |" for w in range(1, 5)] + [""]
    out += ["## The Ledger", "", "Four questions, one for each word of the creed, each ending in a next step.", "",
            "| | Question and next step | My answer |", "|---|---|---|"]
    for label, text in u.get("ledger", []):
        out.append(f"| **{label.title()}** | {esc(text)} | |")
    out += ["", "## Where it stops working", "",
            "*The Reversal: where the teaching stops working, and when to seek help this book cannot give.*", "",
            f"> {u.get('reversal', '')}", ""]
    if u.get("song"):
        out += ["## To carry", "", "*The Song:*", "", "<br>\n".join(f"*{line}*" for line in u["song"]), ""]
    nav = []
    if prev_u:
        nav.append(f"[← {prev_u['number']} · {prev_u['title']}]({os.path.basename(prev_u['path'])})")
    nav.append("[Workbook](README.md)")
    if next_u:
        nav.append(f"[{next_u['number']} · {next_u['title']} →]({os.path.basename(next_u['path'])})")
    out += ["---", "", '<p align="center">' + " &nbsp;·&nbsp; ".join(nav) + "</p>"]
    write(src, "\n".join(out))


def trial_sheet(m):
    src = "workbook/the-ninety-day-trial.md"
    trial = unit(m, "The Ninety-Day Trial")
    weeks = [str(w).replace("-", "−") for w in range(-2, 14)]
    out = [
        "<sub>WORKBOOK</sub>",
        "",
        "# The Ninety-Day Trial",
        "",
        "The book's own test of itself: one Practice, three behaviours and a rule written down before "
        f"you start. The full instructions are in [The Ninety-Day Trial]({rel(src, trial['path'])}) "
        f"<sub>({pages(trial)})</sub>; this sheet is for keeping score.",
        "",
        "## Day 0: the card",
        "",
        "*Write this before you begin the Practice, then seal it or give it to a friend.*",
        "",
        "| | |",
        "|---|---|",
        "| The one Practice (chapter) | |",
        "| **Primary** behaviour: the one the Practice should change | |",
        "| **Control 1**: something you care about that the Practice does not target | |",
        "| **Control 2** | |",
        "| How much I expect the primary to change | |",
        "| How sure I am, from 0 to 100 | |",
        "| My rater (someone who sees me often) | |",
        "",
        "## Weekly totals",
        "",
        "*Weeks −2 to 0 are the baseline: count, do not change. Add up each behaviour's week every Sunday.*",
        "",
        "| Week | " + " | ".join(weeks) + " |",
        "|---|" + "---|" * len(weeks),
    ]
    for row in ("Primary", "Control 1", "Control 2", "Rater (primary)"):
        out.append(f"| {row} | " + " | ".join("" for _ in weeks) + " |")
    out += [
        "",
        "## Day 90: the rule",
        "",
        "> **The Practice passes if each of your last three weekly totals of the primary behaviour "
        "(weeks 11 to 13) is better than every one of your three baseline weeks.**",
        "",
        "| | Weeks 11, 12 and 13 each better than every baseline week? |",
        "|---|---|",
        "| Primary | ☐ yes &nbsp; ☐ no |",
        "| Control 1 | ☐ yes &nbsp; ☐ no |",
        "| Control 2 | ☐ yes &nbsp; ☐ no |",
        "",
        "*Primary passes and the controls do not:* the change followed the Practice. "
        "*All three pass:* something changed, probably not the Practice. "
        f"*Primary does not pass:* change one thing, or choose another Practice. "
        f"(The full reading is in [the Trial]({rel(src, trial['path'])}).)",
        "",
        "---",
        "",
        '<p align="center"><a href="README.md">Workbook</a> &nbsp;·&nbsp; '
        '<a href="the-respect-ledger.md">The Respect Ledger →</a></p>',
    ]
    write(src, "\n".join(out))


def ledger_sheet(m):
    src = "workbook/the-respect-ledger.md"
    led = unit(m, "The Respect Ledger")
    out = [
        "<sub>WORKBOOK</sub>",
        "",
        "# The Respect Ledger",
        "",
        "*Once a week, ten minutes, four columns.* It records your own conduct, never your worth, and "
        f"is never kept inside your closest bonds. The full page, with its stop rule, is [here]({rel(src, led['path'])}).",
        "",
        "| Week of | Given · dignity I extended freely | Kept · promises I kept | Repaired · lapses I owned and mended | Next · one step for the coming week |",
        "|---|---|---|---|---|",
    ]
    out += ["| | | | | |"] * 13
    out += ["", "**The stop rule.** If keeping the Ledger leaves you more ashamed than clear for two weeks "
            "running, stop it for a month.", "",
            "---", "", '<p align="center"><a href="the-ninety-day-trial.md">← The Ninety-Day Trial</a> '
            '&nbsp;·&nbsp; <a href="README.md">Workbook</a></p>']
    write(src, "\n".join(out))


def workbook(m):
    wb = os.path.join(ROOT, "workbook")
    if os.path.isdir(wb):
        shutil.rmtree(wb)
    chs = [u for u in m["units"] if u["kind"] == "chapter"]
    for i, u in enumerate(chs):
        sheet(m, u, chs[i - 1] if i else None, chs[i + 1] if i + 1 < len(chs) else None)
    trial_sheet(m)
    ledger_sheet(m)
    out = [
        "# The Workbook",
        "",
        "The book asks to be practised, not only read, and **one practice at a time**. These sheets hold "
        "each chapter's Law, Practice, Ledger and Reversal on one page, with room to write.",
        "",
        "**How to use them.** Open a sheet and print it (in your browser: *File → Print*), or copy it into "
        "your own notes. If you have a GitHub account you can also make your own copy of this whole "
        "repository (the **Fork** button at the top of the page) and fill the sheets in there.",
        "",
        "## For the whole book",
        "",
        "- [The Ninety-Day Trial](the-ninety-day-trial.md): the card, the weekly totals, the rule",
        "- [The Respect Ledger](the-respect-ledger.md): given, kept, repaired and next, week by week",
        "",
        "## One sheet for each chapter",
        "",
    ]
    for part in m["parts"]:
        mine = [u for u in chs if u["part"] == part["n"]]
        if mine:
            out += [f"### {part['kicker']} · {part['name']}", ""]
            for u in mine:
                out.append(f"{u['number']}. [{u['title']}]({os.path.basename(u['path'])}): *{u.get('law', '')}*")
            out.append("")
    out += ["---", "", '<p align="center"><a href="../README.md">Home</a> &nbsp;·&nbsp; '
            '<a href="../book/README.md">Contents</a></p>']
    write("workbook/README.md", "\n".join(out))


def main():
    with open(os.path.join(ROOT, "book", "manifest.json"), encoding="utf-8") as f:
        m = json.load(f)
    contents(m)
    gallery(m)
    workbook(m)
    print("wrote book/README.md, art/README.md and workbook/")


if __name__ == "__main__":
    main()
