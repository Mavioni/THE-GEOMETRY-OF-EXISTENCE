"""The shape of the book: every file of book/ mapped to its pages in the PDF.

This is the one place that says how the edition is cut. extract.py reads it
to write book/ and art/; the other tools read the manifest that extract.py
writes. Page numbers are the PDF's own page numbers, which are also the
numbers printed at the foot of each page (page 1 is the cover).
"""

PDF = "edition/The-Geometry-of-Everything.pdf"

TITLE = "The Geometry of Everything"
SUBTITLE = "Existence Needs No Permission · Earn Your Reality"
AUTHOR = "Massimo Vincent Panella"
EDITION = "The Evolved Edition, December 2026"

# The parts of the book, in order. "accent" is the colour the edition uses for
# that part; "painting" names the picture that opens it (in art/paintings/).
PARTS = [
    dict(n=0, dir="0-opening", kicker="Before the Books", name="The Opening", painting=None,
         accent="#a8792b"),
    dict(n=1, dir="1-the-ground", kicker="Book One", name="The Ground", painting="1-the-ground",
         accent="#a8792b"),
    dict(n=2, dir="2-the-light", kicker="Book Two", name="The Light", painting="2-the-light",
         accent="#2f4f95"),
    dict(n=3, dir="3-the-bond", kicker="Book Three", name="The Bond", painting="3-the-bond",
         accent="#ad3f2a"),
    dict(n=4, dir="4-the-work", kicker="Book Four", name="The Work", painting="4-the-work",
         accent="#2c6b62"),
    dict(n=5, dir="5-the-becoming", kicker="Book Five", name="The Becoming", painting="5-the-becoming",
         accent="#674a87"),
    dict(n=6, dir="6-the-summit", kicker="The Summit", name="The Two Geometries", painting="6-the-summit",
         accent="#a8792b"),
    dict(n=7, dir="7-at-the-back", kicker="After the Summit", name="At the Back", painting=None,
         accent="#a8792b"),
]

# Every file, in reading order: (pages, part, file, title, kind)
#   kind "front"   the cover, title page, dedication and epigraphs
#        "section" a piece of the Opening, the Summit or the back
#        "opener"  the page that opens a Book; becomes that folder's README.md
#        "chapter" one of the twenty-six chapters
UNITS = [
    ([1, 5, 6, 7], 0, "00-the-geometry-of-everything.md", "The Geometry of Everything", "front"),
    ((8, 10), 0, "01-how-to-carry-this-book.md", "How to Carry This Book", "section"),
    ((11, 11), 0, "02-the-rivers-that-became-this-book.md", "The Rivers That Became This Book", "section"),
    ((12, 14), 0, "03-the-first-principle.md", "The First Principle", "section"),
    ((15, 16), 0, "04-the-kept-middle.md", "The Kept Middle", "section"),
    ((17, 18), 0, "05-the-floor-and-the-ceiling.md", "The Floor and the Ceiling", "section"),
    ((19, 21), 0, "06-the-model-of-change.md", "The Model of Change", "section"),
    ((22, 23), 0, "07-the-architecture.md", "The Architecture", "section"),

    ((24, 24), 1, "README.md", "The Ground", "opener"),
    ((25, 30), 1, "01-existence-needs-no-permission.md", "Existence Needs No Permission", "chapter"),
    ((31, 36), 1, "02-the-vessel.md", "The Vessel", "chapter"),
    ((37, 42), 1, "03-the-appointment.md", "The Appointment", "chapter"),
    ((43, 47), 1, "04-starry-heavens.md", "Starry Heavens", "chapter"),

    ((48, 49), 2, "README.md", "The Light", "opener"),
    ((50, 55), 2, "05-know-the-one-who-knows.md", "Know the One Who Knows", "chapter"),
    ((56, 61), 2, "06-the-instrument.md", "The Instrument", "chapter"),
    ((62, 67), 2, "07-where-attention-goes.md", "Where Attention Goes", "chapter"),
    ((68, 73), 2, "08-the-open-door.md", "The Open Door", "chapter"),
    ((74, 79), 2, "09-the-dark-half-with-the-lights-on.md", "The Dark Half, with the Lights On", "chapter"),
    ((80, 85), 2, "10-the-lifelong-student.md", "The Lifelong Student", "chapter"),
    ((86, 91), 2, "11-the-last-freedom.md", "The Last Freedom", "chapter"),

    ((92, 93), 3, "README.md", "The Bond", "opener"),
    ((94, 99), 3, "12-peace-the-unsent-letter.md", "Peace: The Unsent Letter", "chapter"),
    ((100, 105), 3, "13-love-another-self.md", "Love: Another Self", "chapter"),
    ((106, 111), 3, "14-the-root.md", "The Root", "chapter"),
    ((112, 117), 3, "15-the-living-word.md", "The Living Word", "chapter"),
    ((118, 123), 3, "16-unity-through-other-persons.md", "Unity: Through Other Persons", "chapter"),
    ((124, 129), 3, "17-respect-the-floor-and-the-ceiling.md", "Respect: The Floor and the Ceiling", "chapter"),
    ((130, 135), 3, "18-repair.md", "Repair", "chapter"),

    ((136, 136), 4, "README.md", "The Work", "opener"),
    ((137, 142), 4, "19-the-blade-that-stays-sharp.md", "The Blade That Stays Sharp", "chapter"),
    ((143, 148), 4, "20-enough.md", "Enough", "chapter"),
    ((149, 154), 4, "21-the-headland.md", "The Headland", "chapter"),
    ((155, 160), 4, "22-the-book-of-earned-power.md", "The Book of Earned Power", "chapter"),

    ((161, 161), 5, "README.md", "The Becoming", "opener"),
    ((162, 167), 5, "23-becoming-without-erasing.md", "Becoming Without Erasing", "chapter"),
    ((168, 173), 5, "24-the-wheel.md", "The Wheel", "chapter"),
    ((174, 179), 5, "25-the-author.md", "The Author", "chapter"),
    ((180, 185), 5, "26-the-daily-rite.md", "The Daily Rite", "chapter"),

    ((186, 186), 6, "README.md", "The Two Geometries", "opener"),
    ((187, 190), 6, "01-the-geometry-of-the-mind.md", "The Geometry of the Mind", "section"),
    ((191, 195), 6, "02-the-secret-knowledge.md", "The Secret Knowledge", "section"),
    ((196, 203), 6, "03-the-geometry-of-form.md", "The Geometry of Form", "section"),
    ((204, 212), 6, "04-how-this-book-could-be-wrong.md", "How This Book Could Be Wrong", "section"),
    ((213, 214), 6, "05-epilogue-the-sophont.md", "Epilogue: The Sophont", "section"),
    ((215, 215), 6, "06-the-law-of-the-sophont.md", "The Law of the Sophont", "section"),

    ((216, 218), 7, "01-the-ninety-day-trial.md", "The Ninety-Day Trial", "section"),
    ((219, 220), 7, "02-the-monthly-reading-cycle.md", "The Monthly Reading Cycle", "section"),
    ((221, 221), 7, "03-the-respect-ledger.md", "The Respect Ledger", "section"),
    ((222, 223), 7, "04-index-of-situations.md", "Index of Situations", "section"),
    ((224, 244), 7, "05-sources.md", "Sources", "section"),
    ((245, 248), 7, "06-errata-of-the-evolution.md", "Errata of the Evolution", "section"),
    ((249, 250), 7, "07-colophon.md", "Colophon", "section"),
]

# Pages that are not carried into the Markdown, and why.
SKIPPED_PAGES = {
    2: "the printed table of contents; book/README.md replaces it",
    3: "the printed table of contents; book/README.md replaces it",
    4: "a blank page",
}

# The ten steps of every chapter, as the book names them, with the mark each
# heading carries ("" for none).
MOVEMENTS = [("I", "◆", "The Teaching"), ("II", "●", "The Mechanism"), ("III", "◇", "The Five Scales"),
             ("IV", "", "The Witnesses"), ("V", "●", "The Tale"), ("VI", "○", "The Secret"),
             ("VII", "", "The Practice"), ("VIII", "", "The Reversal"), ("IX", "", "The Ledger"),
             ("X", "", "The Song")]

# The marks.
MARKS = {"◆": "Commitment", "●": "Evidence", "◇": "Analogy", "○": "Failed", "∎": "Proved"}

# Descriptions for pictures the book prints without a caption.
ALT = {
    "0-the-geometry-of-everything-2.png": "Ruled lines on which to write the letter by hand",
}

# The audit of the first edition, kept beside the edition.
AUDIT = "edition/audit-2026-12-02.md"


def pages(unit) -> list[int]:
    """The pages of a unit, without the skipped ones."""
    p = unit[0]
    nums = list(p) if isinstance(p, list) else list(range(p[0], p[1] + 1))
    return [n for n in nums if n not in SKIPPED_PAGES]
