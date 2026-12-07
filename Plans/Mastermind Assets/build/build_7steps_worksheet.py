#!/usr/bin/env python3
"""Builds 7-Steps-Stop-Fixing-the-Wrong-Problem-Worksheet.pdf (two pages, one sheet).

Same six levels and the same 24 statements as the Logical Levels workbook.
Usage: python3 build_7steps_worksheet.py [output.pdf ...]
"""
import os
import sys

from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Paragraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_workbook import BOLD, CW, M, PH, SANS, SERIF, SMALL, Book, b, esc, it, st
from ll_common import CONFIRM, DIAGNOSTIC, GOLD, LEVELS, MUTE, NAVY, QUICK_REF, RULE, STEPS, TOP_DOWN, WHITE

SUPPORT_ROLE = {"env": "Guide", "beh": "Coach", "cap": "Teacher", "bel": "Mentor", "idn": "Sponsor", "pur": "Awakener"}
TINY = st("tiny", size=8, lead=10.2)


def diag_block(k, key, x, w):
    """Four statements for one level with 0/1/2 circles and a total box, drawn in a column."""
    name, q, color = LEVELS[key]
    k.rect(x, k.y, w, 18, fill=color, r=3)
    k.s(x + 7, k.y + 12.3, name.upper(), font=BOLD, size=7.8, color=WHITE)
    for j, lab in enumerate(("0", "1", "2")):
        k.s(x + w - 56 + j * 17 + 7, k.y + 12.3, lab, font=BOLD, size=7.6, color=WHITE, align="c")
    k.y += 21
    for stmt in DIAGNOSTIC[key]:
        p = Paragraph(esc(stmt).replace("'", "’"), TINY)
        _, h = p.wrap(w - 72, 1000)
        rh = max(h + 7, 19)
        k.rect(x, k.y, w, rh, fill=WHITE, stroke=RULE, r=2.5)
        p.drawOn(k.c, x + 7, PH - k.y - (rh + h) / 2)
        for j in range(3):
            k.rect(x + w - 56 + j * 17, k.y + (rh - 13) / 2, 14, 13, stroke="B9B2A3", r=6.5)
        k.y += rh + 2
    k.s(x + w - 64, k.y + 11.5, "Total", font=BOLD, size=7.8, color=color, align="r")
    k.rect(x + w - 56, k.y + 1, 48, 15, fill=WHITE, stroke=color, lw=0.9, r=3)
    k.s(x + w - 12, k.y + 11.5, "/ 8", size=7.4, color=MUTE, align="r")
    k.y += 22


def _build_one(path):
    k = Book(path, title="7 Steps · Stop Fixing the Wrong Problem — Worksheet",
             footer="7 Steps  ·  Stop Fixing the Wrong Problem  ·  Worksheet  ·  The Wedge Group")
    half = (CW - 14) / 2

    # ------------------------------------------------------------ page 1
    k.page("7 Steps to 7 Figures  ·  Monday Mastermind", "Stop Fixing the Wrong Problem",
           "A stuck Step is one of six problems. Find the level before you pick the fix.")
    y0 = k.y
    k.inline_field(M, y0, half, "Name")
    k.y += k.inline_field(M + half + 14, y0, half, "Date") + 2

    k.h2("1.  Circle the Step you are stuck on", gap_before=2)
    g = 5
    sw = (CW - g * 6) / 7
    for i, (num, name, short, what) in enumerate(STEPS):
        x = M + i * (sw + g)
        k.rect(x, k.y, sw, 46, fill=WHITE, stroke="B9B2A3", r=4)
        k.s(x + sw / 2, k.y + 21, str(num), font=SERIF, size=17, color=GOLD, align="c")
        k.s(x + sw / 2, k.y + 37, short, font=BOLD, size=7.6, color=NAVY, align="c")
    k.y += 54

    k.h2("2.  In your own words, why isn’t this happening?", gap_before=0)
    k.text("Two or three sentences. Use the words you would actually say to a coach, not polished language.", SMALL, after=0)
    k.y += k.lines(M, k.y, CW, 4, gap=20) + 8

    k.h2("3.  Hear the level", gap_before=0)
    k.text("Underline anything you wrote that sounds like one of these. Lines marked R are from Randy’s field notes.",
           SMALL, after=4)
    rows = {}
    for key in TOP_DOWN:
        cue, line_, randy, _, _ = QUICK_REF[key]
        tag = f' <font name="{BOLD}" size="7" color="#{GOLD}">R</font>' if randy else ""
        rows[key] = [b(cue), it(line_) + tag, it("“" + esc(CONFIRM[key]).replace("'", "’") + "”")]
    k.level_rows(TOP_DOWN, [("Listen for", 0.27), ("Sounds like", 0.35), ("Confirm with", 0.38)], rows,
                 chip_w=88, row_h=36, pad=5, chip_sub=True,
                 styles=[st("w1", size=8.4, lead=10.8), st("w2", size=8.8, lead=11.2), st("w3", size=8.8, lead=11.2)])
    k.y += 4
    k.h2("4.  Unmask it", gap_before=0)
    k.text("The first answer is usually lower than the real one. Suppose the obstacle you named were handled. "
           "Would you do it Thursday? If not, why not?", SMALL, after=0)
    k.y += k.lines(M, k.y, CW, 2, gap=20)

    # ------------------------------------------------------------ page 2
    k.page("7 Steps to 7 Figures  ·  Monday Mastermind", "Score it, then lock it",
           "5.  Score each statement about the Step you circled. "
           f"{b('2')} = true.  {b('1')} = sometimes.  {b('0')} = not true. Go with your first answer.")
    top = k.y
    ends = []
    for ci, keys in enumerate((("env", "beh", "cap"), ("bel", "idn", "pur"))):
        k.y = top
        x = M + ci * (half + 14)
        for key in keys:
            diag_block(k, key, x, half)
        ends.append(k.y)
    k.y = max(ends) + 2

    k.h2("6.  Lock it", gap_before=0)
    k.text("The lowest total is your first suspect. If two tie, test the lower level first. Ask yourself its "
           "confirm question from page 1.", SMALL, after=4)
    y0 = k.y
    k.field(M, y0, half, "My level", n=1, gap=19)
    k.y += k.field(M + half + 14, y0, half, "My honest answer to its confirm question", n=1, gap=19)
    y0 = k.y
    k.field(M, y0, half, "The wrong fix I have been using", n=1, gap=19)
    k.y += k.field(M + half + 14, y0, half, "My 48-hour proof, at this level", n=1, gap=19)
    k.s(M, k.y + 11, "The help this level needs:", font=BOLD, size=8.6)
    cx = M + pdfmetrics.stringWidth("The help this level needs:", BOLD, 8.6) + 10
    for key in ("env", "beh", "cap", "bel", "idn", "pur"):
        lab = SUPPORT_ROLE[key]
        wd = pdfmetrics.stringWidth(lab, SANS, 8.6) + 16
        k.rect(cx, k.y, wd, 16, stroke=LEVELS[key][2], lw=0.9, r=8)
        k.s(cx + wd / 2, k.y + 11.2, lab, size=8.6, color=LEVELS[key][2], align="c")
        cx += wd + 6
    k.y += 24
    k.para(M, k.y, CW, f'<font color="#{MUTE}">Guide = Environment · Coach = Behavior · Teacher = Capability · '
           "Mentor = Beliefs &amp; Values · Sponsor = Identity · Awakener = Purpose. Put the proof on your calendar or "
           "in Bignition today. Reply in the Mastermind thread: Step · Level · Proof. Not a psychometric test: a "
           "structured way to hear yourself. Model: Robert Dilts’ Neuro-Logical Levels.</font>", st("fine", size=7.4, lead=9.6))
    k.save()


def build(paths):
    for path in paths:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _build_one(path)
        print("wrote", path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    default = [os.path.join(os.path.dirname(here), "7-Steps-Stop-Fixing-the-Wrong-Problem-Worksheet.pdf")]
    build(sys.argv[1:] or default)
