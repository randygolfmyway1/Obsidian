#!/usr/bin/env python3
"""Builds Logical-Levels-Workbook.pdf.

Content source of truth: Plans/Logical Levels Mini-Course — Outline.md
Usage: python3 build_workbook.py [output.pdf ...]
"""
import os
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ll_common import (BOTTOM_UP, CONFIRM, DIAGNOSTIC, EXPLAIN, GOLD, INK, LEVELS, MUTE, NAVY, ONE_ON_ONE, RULE,
                       SIZE_ORDER, SIZES, SOFT, SPELL_CHECKER, SUPPORT, TOP_DOWN, WHITE, mix)

PW, PH = letter
M = 46
CW = PW - 2 * M


def _register():
    """Embed Arimo + Gelasio when present; otherwise fall back to the PDF base fonts."""
    wanted = {
        "Sans": ["/usr/share/fonts/truetype/croscore/Arimo-Regular.ttf", "C:/Windows/Fonts/arial.ttf"],
        "Sans-Bold": ["/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"],
        "Sans-Italic": ["/usr/share/fonts/truetype/croscore/Arimo-Italic.ttf", "C:/Windows/Fonts/ariali.ttf"],
        "Serif": [os.path.expanduser("~/.fonts/Gelasio[wght].ttf"), "C:/Windows/Fonts/georgia.ttf"],
        "Serif-Italic": [os.path.expanduser("~/.fonts/Gelasio-Italic[wght].ttf"), "C:/Windows/Fonts/georgiai.ttf"],
    }
    base = {"Sans": "Helvetica", "Sans-Bold": "Helvetica-Bold", "Sans-Italic": "Helvetica-Oblique",
            "Serif": "Times-Roman", "Serif-Italic": "Times-Italic"}
    names = {}
    for name, paths in wanted.items():
        names[name] = base[name]
        for path in paths:
            if os.path.exists(path):
                try:
                    pdfmetrics.registerFont(TTFont(name, path))
                    names[name] = name
                    break
                except Exception:
                    continue
    return names


F = _register()
SANS, BOLD, ITAL, SERIF, SERIF_I = F["Sans"], F["Sans-Bold"], F["Sans-Italic"], F["Serif"], F["Serif-Italic"]


def col(hex_):
    return HexColor("#" + hex_)


def st(name, font=None, size=10, lead=None, color=INK, align=0, **kw):
    return ParagraphStyle(name, fontName=font or SANS, fontSize=size, leading=lead or size * 1.36,
                          textColor=col(color), alignment=align, **kw)


BODY = st("body", size=10, lead=13.8)
SMALL = st("small", size=8.6, lead=11.6, color=MUTE)
CELL = st("cell", size=9.2, lead=12.2)
CELLQ = st("cellq", font=SERIF_I, size=10, lead=13)
QUOTE = st("quote", font=SERIF_I, size=11.5, lead=15.5, color=NAVY)
LEAD = st("lead", size=11, lead=15.2)
H2 = st("h2", font=SERIF, size=14, lead=17, color=NAVY)
LABEL = st("label", font=BOLD, size=7.8, lead=10, color=GOLD)
LABELM = st("labelm", font=BOLD, size=7.8, lead=10, color=MUTE)


def esc(s):
    return s.replace("&", "&amp;")


def b(s):
    return f'<font name="{BOLD}">{s}</font>'


def it(s):
    return f'<font name="{SERIF_I}">{s}</font>'


class Book:
    def __init__(self, path, title="Logical Levels: Stop Fixing the Wrong Problem — Workbook",
                 footer="Logical Levels  ·  Workbook  ·  The Wedge Group"):
        self.footer = footer
        self.c = canvas.Canvas(path, pagesize=letter)
        self.c.setTitle(title)
        self.c.setAuthor("Randy Schwantz · The Wedge Group")
        self.n = 0
        self.y = 0

    # -- low-level drawing in top-down coordinates
    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.6, r=0):
        c = self.c
        c.saveState()
        if fill:
            c.setFillColor(col(fill))
        if stroke:
            c.setStrokeColor(col(stroke))
            c.setLineWidth(lw)
        if r:
            c.roundRect(x, PH - y - h, w, h, r, fill=1 if fill else 0, stroke=1 if stroke else 0)
        else:
            c.rect(x, PH - y - h, w, h, fill=1 if fill else 0, stroke=1 if stroke else 0)
        c.restoreState()

    def hline(self, x, y, w, color=RULE, lw=0.6):
        c = self.c
        c.saveState()
        c.setStrokeColor(col(color))
        c.setLineWidth(lw)
        c.line(x, PH - y, x + w, PH - y)
        c.restoreState()

    def para(self, x, y, w, text, style=BODY):
        """Draw a paragraph with its top at y. Returns its height."""
        p = Paragraph(text, style)
        _, h = p.wrap(w, 10000)
        p.drawOn(self.c, x, PH - y - h)
        return h

    def para_mid(self, x, y, w, h, text, style=CELL):
        """Paragraph vertically centered in a cell."""
        p = Paragraph(text, style)
        _, ph = p.wrap(w, 10000)
        p.drawOn(self.c, x, PH - y - (h + ph) / 2)
        return ph

    def s(self, x, y, text, font=None, size=10, color=INK, align="l"):
        c = self.c
        c.saveState()
        c.setFont(font or SANS, size)
        c.setFillColor(col(color))
        yy = PH - y
        if align == "c":
            c.drawCentredString(x, yy, text)
        elif align == "r":
            c.drawRightString(x, yy, text)
        else:
            c.drawString(x, yy, text)
        c.restoreState()

    def chip(self, x, y, w, h, key, size=8.6, text=None, sub=None):
        name, q, color = LEVELS[key]
        self.rect(x, y, w, h, fill=color, r=3.5)
        if sub:
            self.s(x + w / 2, y + h / 2 - 0.5, text or name, font=BOLD, size=size, color=WHITE, align="c")
            self.s(x + w / 2, y + h / 2 + size * 0.95, sub, size=size - 1.8, color=mix(color, WHITE, 0.8), align="c")
        else:
            self.s(x + w / 2, y + h / 2 + size * 0.34, text or name, font=BOLD, size=size, color=WHITE, align="c")

    def lines(self, x, y, w, n, gap=21, color="B9B2A3"):
        """n write-in rules starting at y. Returns height used."""
        for i in range(n):
            self.hline(x, y + gap * (i + 1) - 4, w, color=color, lw=0.6)
        return gap * n

    def field(self, x, y, w, label, n=1, gap=21, style=LABELM):
        h = self.para(x, y, w, label.upper() if style in (LABEL, LABELM) else label, style)
        return h + self.lines(x, y + h - 2, w, n, gap=gap) + 6

    def inline_field(self, x, y, w, label, label_w=None, size=9.2):
        """Label and a rule on the same baseline."""
        lw_ = label_w or pdfmetrics.stringWidth(label, BOLD, size) + 6
        self.s(x, y + 12, label, font=BOLD, size=size, color=INK)
        self.hline(x + lw_, y + 13.5, w - lw_, color="B9B2A3")
        return 22

    # -- page furniture
    def page(self, eyebrow, title, intro=None):
        if self.n:
            self.c.showPage()
        self.n += 1
        self.rect(0, 0, PW, 10, fill=NAVY)
        self.rect(0, 10, PW, 2.2, fill=GOLD)
        self.s(M, 40, eyebrow.upper(), font=BOLD, size=8, color=GOLD)
        self.y = 50
        self.y += self.para(M, self.y, CW, title, st("h1", font=SERIF, size=22, lead=26, color=NAVY)) + 4
        self.rect(M, self.y, 46, 2.2, fill=GOLD)
        self.y += 12
        if intro:
            self.y += self.para(M, self.y, CW, intro, LEAD) + 10
        self.s(M, PH - 26, self.footer, size=7.6, color=MUTE)
        self.s(PW - M, PH - 26, str(self.n), size=7.6, color=MUTE, align="r")

    def h2(self, text, gap_before=6):
        self.y += gap_before
        self.y += self.para(M, self.y, CW, text, H2) + 5

    def label(self, text, x=M, w=CW, style=LABEL):
        self.y += self.para(x, self.y, w, text.upper(), style) + 3

    def text(self, text, style=BODY, x=M, w=CW, after=6):
        self.y += self.para(x, self.y, w, text, style) + after

    def write(self, label, n=1, x=M, w=CW, gap=21):
        self.y += self.field(x, self.y, w, label, n=n, gap=gap)

    def level_rows(self, keys, cols, rows, chip_w=92, row_h=None, head=True, x=M, w=CW, pad=6, styles=None,
                   chip_text=None, chip_sub=False):
        """Table keyed by level. cols: [(header, fraction)]. rows: {key: [markup, ...]}. Empty cell = write-in."""
        gap = 4
        avail = w - chip_w - gap * len(cols)
        widths = [avail * f for _, f in cols]
        if head and any(h for h, _ in cols):
            cx = x + chip_w + gap
            for (hd, _), cw in zip(cols, widths):
                self.s(cx + pad, self.y + 8, hd.upper(), font=BOLD, size=7.4, color=MUTE)
                cx += cw + gap
            self.y += 13
        for key in keys:
            cells = rows[key]
            heights = []
            for i, (cell, cw) in enumerate(zip(cells, widths)):
                style = (styles or [CELL] * len(cols))[i]
                if cell:
                    p = Paragraph(cell, style)
                    heights.append(p.wrap(cw - 2 * pad, 10000)[1] + 2 * pad)
                else:
                    heights.append(0)
            rh = max([row_h or 0] + heights)
            self.chip(x, self.y, chip_w, rh, key, text=(chip_text or {}).get(key),
                      sub=LEVELS[key][1] if chip_sub else None)
            cx = x + chip_w + gap
            for i, (cell, cw) in enumerate(zip(cells, widths)):
                style = (styles or [CELL] * len(cols))[i]
                self.rect(cx, self.y, cw, rh, fill=WHITE, stroke=RULE, r=3)
                if cell:
                    self.para_mid(cx + pad, self.y, cw - 2 * pad, rh, cell, style)
                cx += cw + gap
            self.y += rh + gap

    def callout(self, text, style=QUOTE, fill=SOFT, bar=GOLD, pad=10, x=M, w=CW, after=10):
        p = Paragraph(text, style)
        _, h = p.wrap(w - 2 * pad - 4, 10000)
        self.rect(x, self.y, w, h + 2 * pad, fill=fill, r=3)
        self.rect(x, self.y, 3.5, h + 2 * pad, fill=bar)
        p.drawOn(self.c, x + pad + 4, PH - self.y - pad - h)
        self.y += h + 2 * pad + after

    def circle_choices(self, label, choices, x=M, w=CW):
        self.s(x, self.y + 11, label, font=BOLD, size=9.2)
        cx = x + pdfmetrics.stringWidth(label, BOLD, 9.2) + 12
        for ch in choices:
            wd = pdfmetrics.stringWidth(ch, SANS, 9.2) + 16
            self.rect(cx, self.y, wd, 16, stroke="B9B2A3", r=8)
            self.s(cx + wd / 2, self.y + 11.2, ch, size=9.2, color=INK, align="c")
            cx += wd + 6
        self.y += 24

    def save(self):
        self.c.showPage()
        self.c.save()


def build(paths):
    for path in paths:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _build_one(path)
        print("wrote", path)


def _build_one(path):
    k = Book(path)
    c = k.c

    # ------------------------------------------------------------ 1 cover
    k.n = 1
    k.rect(0, 0, PW, 372, fill=NAVY)
    k.s(M, 92, "LOGICAL LEVELS  ·  WORKBOOK", font=BOLD, size=10, color=GOLD)
    k.para(M, 108, 330, "Stop Fixing the Wrong Problem", st("cov", font=SERIF, size=38, lead=42, color=WHITE))
    k.rect(M, 208, 54, 2.6, fill=GOLD)
    k.para(M, 222, 300, "Why capable producers stall, and how to find the level where it is actually stuck",
           st("covsub", size=12.5, lead=17.5, color=mix(NAVY, WHITE, 0.8)))
    k.s(M, 326, "Randy Schwantz  ·  The Wedge Group", font=BOLD, size=10, color=WHITE)
    k.s(M, 341, "Built on Robert Dilts’ Neuro-Logical Levels", size=8.6, color=mix(NAVY, WHITE, 0.6))
    sx, sw, sy = 388, PW - M - 388, 92
    for i, key in enumerate(TOP_DOWN):
        name, q, color = LEVELS[key]
        yy = sy + i * 41
        k.rect(sx, yy, sw, 35, fill=color, r=4)
        k.s(sx + 11, yy + 21.5, name, font=BOLD, size=10.5, color=WHITE)
        k.s(sx + sw - 10, yy + 21.5, q, size=8.4, color=mix(color, WHITE, 0.85), align="r")
    k.y = 398
    for lab in ("Name", "Agency", "Date"):
        k.y += k.inline_field(M, k.y, CW if lab != "Date" else 220, lab, label_w=52) + 4
    k.y += 8
    k.h2("How to use this workbook")
    for num, txt in (("1", "Pick <b>one thing you are not doing</b>. One of the 7 Steps, or a leadership job. Keep the "
                           "same thing all the way through."),
                     ("2", "Work the pages in order. Pages 2–7 teach you to see and hear the levels. Pages 8–10 are "
                           "the self-diagnostic. Pages 11–12 line the levels up. Pages 13–14 are for leaders."),
                     ("3", "Finish on page 15 with <b>one proof inside 48 hours</b>.")):
        k.s(M + 2, k.y + 15, num, font=SERIF, size=17, color=GOLD)
        k.y += k.para(M + 24, k.y, CW - 24, txt.replace("<b>", f'<font name="{BOLD}">').replace("</b>", "</font>"), LEAD) + 9
    k.y += 4
    k.callout("A producer who isn’t doing it has one of six problems, not one. Each of the six needs a different "
              "kind of help.", after=0)
    k.s(M, PH - 26, k.footer, size=7.6, color=MUTE)

    # ------------------------------------------------------------ 2 the six levels
    k.page("See the levels", "The six levels at a glance",
           "Robert Dilts’ levels, top to bottom. Each one answers a different question, and each one sounds different "
           "when it is the thing that’s stuck.")
    glance = {
        "pur": ["The larger system: your family, the owner and his people, the account team your book feeds.",
                it("“What’s another hundred grand going to change?”")],
        "idn": ["Who you say you are: “the relationship guy,” “a networker,” “a service agency.”",
                it("“This is just not me.”")],
        "bel": ["What you hold true, and what matters most. They give or withhold <b>permission</b> to use what you know.",
                it("“Cold call doesn’t work.” “I don’t want to impose.”")],
        "cap": ["The map in your head: what you do when the buyer leaves the script.",
                it("“I don’t know who they know.” “This is complicated.”")],
        "beh": ["One act you could film: the dial, the 5-Layer sent, the introduction asked for.",
                it("“I was planning to make calls, but I got slammed.”")],
        "env": ["The calendar, the book, the list, the market, who can hear you.",
                it("“It’s 1/1 renewals.” “I’ve got 140 accounts.”")],
    }
    glance = {key: [v[0].replace("<b>", f'<font name="{BOLD}">').replace("</b>", "</font>"), v[1]] for key, v in glance.items()}
    k.level_rows(TOP_DOWN, [("In your agency", 0.56), ("Sounds like", 0.44)], glance, chip_w=104, chip_sub=True, row_h=44)
    k.y += 6
    k.h2("Dilts’ piano")
    k.callout("“The keys of a piano and notes on a page of sheet music are in the environment. Pushing down a piano "
              "key with one’s finger is a behavior. Playing music… is a capability. Appreciating music is a function "
              "of beliefs and values. Being a musician is a combination of all of these processes.”"
              f'<br/><font name="{BOLD}" size="7.8" color="#{MUTE}">ROBERT DILTS</font>')
    k.h2("Start here", gap_before=2)
    k.write("The tool, skill or habit I already own and am not using", n=2)
    k.write("What I usually tell myself about why", n=2)

    # ------------------------------------------------------------ 3 the levels in Dilts' words
    k.page("See the levels", "The six levels, in Dilts’ words",
           "Robert Dilts’ own explanation of each level, and what each level supplies. In the right-hand column, "
           "write where it shows up for you. One line, your words.")
    words = {}
    for key in TOP_DOWN:
        e = EXPLAIN[key]
        words[key] = [f'<font name="{BOLD}" size="8" color="#{LEVELS[key][2]}">SUPPLIES  {esc(e["supplies"]).upper()}'
                      f'</font><br/>{it(esc(e["quote"]))}', ""]
    k.level_rows(TOP_DOWN, [("Dilts explains it", 0.64), ("In my world, this is", 0.36)], words, chip_w=92,
                 chip_sub=True, styles=[st("dq", size=8.8, lead=11.8), CELL], pad=6)
    k.text(f'<font color="#{MUTE}">From Robert Dilts, <font name="{ITAL}">A Brief History of Logical Levels</font>. '
           'An ellipsis marks a cut. Dilts calls the top level “spiritual”; we teach it as Purpose.</font>', SMALL, after=4)
    k.y += 2
    k.write("The level I recognized myself in while reading these", n=1)
    k.write("The level I understand least, and want an example of", n=1)

    # ------------------------------------------------------------ 4 how big a change
    k.page("See the levels", "How big a change is it?",
           "Dilts built his levels on Gregory Bateson’s levels of learning, and sums them up as five sizes of "
           "change. Each size reaches one level higher.")
    sizes = {key: [f'<font name="{BOLD}" size="7.6" color="#{MUTE}">{SIZES[key][1].upper()}</font>  '
                   + it(esc(SIZES[key][2])), esc(SIZES[key][3])] for key in SIZE_ORDER}
    k.level_rows(SIZE_ORDER, [("Dilts’ description", 0.56), ("In an agency", 0.44)], sizes, chip_w=118,
                 chip_text={key: SIZES[key][0] for key in SIZE_ORDER},
                 styles=[st("sq", size=9.2, lead=12), CELL], pad=6, row_h=40)
    k.y += 6
    k.h2("Dilts’ spell checker", gap_before=0)
    k.callout("“" + esc(SPELL_CHECKER) + "”" + f'<br/><font name="{BOLD}" size="7.8" color="#{MUTE}">ROBERT DILTS</font>')
    k.text("A spell checker is a good program. It is the wrong program for numbers. Training delivers “better in "
           "the same box.” If the stall is a belief, more training is the spell checker.", after=8)
    k.h2("My stall", gap_before=0)
    k.write("The fix I have tried most often on the thing I am not doing", n=1)
    k.circle_choices("That fix is this size:", ["No change", "Same box", "Different box", "Out of the building"])
    k.circle_choices("It probably needs:", ["Same box", "Different box", "Out of the building", "A new world"])
    k.write("If it needs a different box: the policy, value or priority that would have to change", n=2)

    # ------------------------------------------------------------ 5 feel the levels
    k.page("See the levels", "Feel the levels",
           "A producer loses his third-largest account on a broker-of-record letter. On Monday his sales leader can "
           "say five things. Same event. Five levels.")
    said = {
        "idn": [it("“Maybe you’re just not a middle-market producer.”"), "He hears it for the rest of his career."],
        "bel": [it("“If you can’t hold your big accounts, you’ll never build a real book.”"), "He carries it for a year."],
        "cap": [it("“You’re not strong with financial buyers.”"), "Something, if someone teaches him."],
        "beh": [it("“You hadn’t been in front of the CFO since last renewal.”"), "Something specific, this week."],
        "env": [it("“That class of business got hammered this year.”"), "Nothing. But he isn’t wounded."],
    }
    keys5 = ["idn", "bel", "cap", "beh", "env"]
    k.level_rows(keys5, [("The leader says", 0.62), ("What he can do with it", 0.38)], said, row_h=30)
    k.text(f'<font color="#{MUTE}">Pattern from Robert Dilts’ spelling-test example. Dilts noticed people “feel '
           'progressively more offended or complimented” as a statement climbs the levels.</font>', SMALL, after=8)
    k.h2("Something said to you")
    k.write("Something a leader, client or parent once said that you still remember", n=2)
    k.circle_choices("Which level was it?", ["Environment", "Behavior", "Capability", "Belief", "Identity"])
    k.h2("Correct low. Recognize high.", gap_before=2)
    k.text("Correct at the level where it can be fixed (behavior, capability). Recognize at the level where it lands "
           "(identity).", after=6)
    k.write("Leaders: one piece of feedback I gave this month, as I said it", n=2)
    k.write("The same point, said at behavior or capability", n=2)
    k.write("Something true I could say to that person at identity", n=1)
    k.write("Producers: after my last loss, I explained it to myself as", n=2)
    k.circle_choices("That explanation sits at:", ["Environment", "Behavior", "Capability", "Belief", "Identity"])

    # ------------------------------------------------------------ 6 behavior vs capability
    k.page("See the levels", "Behavior is not capability")
    hw = (CW - 12) / 2
    top = k.y
    for i, (key, head, lines) in enumerate((
            ("beh", "BEHAVIOR", [b("One act, in one situation.") + " You can film it.", "Piano: pressing a key.",
                                 "Producer: reading the opening line."]),
            ("cap", "CAPABILITY", [b("The map that produces the right act when the situation changes.") + " You see it as range.",
                                   "Piano: playing music.",
                                   "Producer: hearing “we’re happy with our agent” and knowing where to go."]))):
        x = M + i * (hw + 12)
        k.rect(x, top, hw, 106, fill=WHITE, stroke=RULE, r=4)
        k.rect(x, top, hw, 20, fill=LEVELS[key][2], r=4)
        k.s(x + 10, top + 13.5, head, font=BOLD, size=8.6, color=WHITE)
        yy = top + 28
        for ln in lines:
            yy += k.para(x + 10, yy, hw - 20, ln, CELL) + 4
    k.y = top + 116
    k.callout("“Behaviors without any inner map, plan or strategy to guide them… are like knee jerk reactions, habits "
              f'or rituals.”<br/><font name="{BOLD}" size="7.8" color="#{MUTE}">ROBERT DILTS</font>')
    k.h2("The four boxes", gap_before=0)
    k.text("Put the thing you are not doing (or not doing well) in one box. Mark it with an X.", after=6)
    gx, gw, gh = M + 62, (CW - 62 - 8) / 2, 74
    k.s(gx + gw / 2, k.y + 8, "HAS THE MAP", font=BOLD, size=7.6, color=LEVELS["cap"][2], align="c")
    k.s(gx + gw + 8 + gw / 2, k.y + 8, "NO MAP", font=BOLD, size=7.6, color=MUTE, align="c")
    k.y += 13
    grid = [("Performing", LEVELS["bel"][2], "Raise the target and get out of the way."),
            ("Ritual", GOLD, "Activity without results. " + b("Fix: teach. Not more dials.")),
            ("Withheld", LEVELS["idn"][2], "You can, and you don’t. Never a training problem. " + b("Fix: look up or down.")),
            ("Untrained", LEVELS["env"][2], "Learn it first. Then see which box you move to.")]
    for i, (ttl, color, body) in enumerate(grid):
        x = gx + (i % 2) * (gw + 8)
        y = k.y + (i // 2) * (gh + 8)
        k.rect(x, y, gw, gh, fill=mix(color, WHITE, 0.9), stroke=mix(color, WHITE, 0.5), r=4)
        k.rect(x, y, 4, gh, fill=color)
        k.s(x + 14, y + 20, ttl, font=SERIF, size=14, color=color)
        k.para(x + 14, y + 27, gw - 60, body, CELL)
        k.rect(x + gw - 34, y + gh - 34, 22, 22, fill=WHITE, stroke="B9B2A3", r=3)
    k.s(M + 54, k.y + gh / 2 + 3, "DOING IT", font=BOLD, size=7.6, color=LEVELS["beh"][2], align="r")
    k.s(M + 54, k.y + gh + 8 + gh / 2 + 3, "NOT DOING IT", font=BOLD, size=7.6, color=MUTE, align="r")
    k.y += 2 * gh + 8 + 12
    k.h2("Three tests", gap_before=0)
    for lab in ("1. Change the situation. With a different buyer or a different objection, what happens?",
                "2. Teach it back. Could I explain to a new producer why it works?",
                "3. The speed-limit test. I can, and I don’t, because"):
        k.y += k.para(M, k.y, CW, lab, st("q", font=BOLD, size=9.2, lead=12)) - 2
        k.y += k.lines(M, k.y, CW, 2) + 7

    # ------------------------------------------------------------ 7 hear the level
    k.page("Hear the level", "Hear the level", "Each level has its own language. Dilts’ listening cues:")
    hear = {
        "idn": [b("“I am a…”   “I’m not a…”"), it("“Hey man, this is just not me. I’m more of a networker.”")],
        "bel": [b("“if… then…”   “one should…”   “we have to…”"), it("“Cold call doesn’t work.”")],
        "cap": [b("“know”   “how”   “am able”   “think”"), it("“I don’t know who they know.”")],
        "beh": [b("Specific actions: “do,” “act,” “say”"), it("“I was planning to make calls, but I got slammed.”")],
        "env": [b("Observable details: places, times, things, people"), it("“It’s 1/1 renewals.”")],
    }
    k.level_rows(keys5, [("Listen for", 0.44), ("Sounds like", 0.56)], hear, row_h=28)
    k.y += 4
    k.h2("“I can’t do that here.”")
    k.text("A sentence NLP trainers use to teach Dilts’ levels. Five words, five levels. Think of the thing you are "
           "not doing and say the sentence five times, leaning on a different word each time.", after=8)
    words = [("I", "idn"), ("can’t", "bel"), ("do", "cap"), ("that", "beh"), ("here", "env")]
    ww = (CW - 4 * 6) / 5
    for i, (wd, key) in enumerate(words):
        x = M + i * (ww + 6)
        color = LEVELS[key][2]
        k.rect(x, k.y, ww, 50, fill=WHITE, stroke=color, lw=0.9, r=4)
        k.s(x + ww / 2, k.y + 24, wd, font=SERIF, size=17, color=color, align="c")
        k.s(x + ww / 2, k.y + 40, LEVELS[key][0].upper(), font=BOLD, size=6.6, color=color, align="c")
    k.y += 60
    k.write("The word that is true for me, and what I mean by it", n=2)
    k.h2("Unmask it", gap_before=0)
    k.text("The first answer is usually lower than the real one. Take away the obstacle you named and ask again. "
           "Stop when your answer changes register: from logistics, to “should,” to “I’m not.”", after=8)
    k.write("My first answer for why it isn’t happening", n=2)
    k.write("Suppose that were handled. Would I do it Thursday? If not, why not", n=1)
    k.write("Suppose that were handled too. Now why not", n=1)
    k.write("The level where my answer changed", n=2)

    # ------------------------------------------------------------ 8–9 self-diagnostic
    def diag_block(key):
        name, q, color = LEVELS[key]
        k.rect(M, k.y, CW, 22, fill=color, r=4)
        k.s(M + 10, k.y + 14.6, name.upper(), font=BOLD, size=9, color=WHITE)
        k.s(M + 10 + pdfmetrics.stringWidth(name.upper(), BOLD, 9) + 10, k.y + 14.6, q, size=8.6, color=mix(color, WHITE, 0.82))
        for j, lab in enumerate(("0", "1", "2")):
            k.s(PW - M - 86 + j * 24 + 9, k.y + 14.6, lab, font=BOLD, size=8.6, color=WHITE, align="c")
        k.y += 26
        for stmt in DIAGNOSTIC[key]:
            p = Paragraph(esc(stmt).replace("'", "’"), CELL)
            _, h = p.wrap(CW - 110, 1000)
            rh = max(h + 9, 24)
            k.rect(M, k.y, CW, rh, fill=WHITE, stroke=RULE, r=3)
            p.drawOn(c, M + 10, PH - k.y - (rh + h) / 2)
            for j in range(3):
                cx = PW - M - 86 + j * 24
                k.rect(cx, k.y + (rh - 16) / 2, 18, 16, stroke="B9B2A3", r=8)
            k.y += rh + 3
        k.s(PW - M - 96, k.y + 13, f"{name} total", font=BOLD, size=8.6, color=color, align="r")
        k.rect(PW - M - 86, k.y + 1, 66, 18, fill=WHITE, stroke=color, lw=0.9, r=3)
        k.s(PW - M - 26, k.y + 13.5, "/ 8", size=8.6, color=MUTE, align="r")
        k.y += 28

    k.page("Diagnose", "The self-diagnostic (1 of 2)",
           "Score every statement about <b>one</b> thing you are not doing. "
           "2 = true.  1 = sometimes.  0 = not true. Go with your first answer."
           .replace("<b>", f'<font name="{BOLD}">').replace("</b>", "</font>"))
    k.write("The one thing I am not doing", n=1)
    k.write("In my own words, why it isn’t happening", n=2)
    k.y += 2
    for key in ("env", "beh", "cap"):
        diag_block(key)

    k.page("Diagnose", "The self-diagnostic (2 of 2)")
    for key in ("bel", "idn", "pur"):
        diag_block(key)
    k.callout("This is a structured way to hear yourself, not a psychometric test. Use it to start the right "
              "conversation, with yourself or with your leader.", style=st("note", size=9.6, lead=13.4, color=INK), after=0)

    # ------------------------------------------------------------ 10 read your result
    k.page("Diagnose", "Read your result",
           "Copy your six totals. Shade each bar to its score. The lowest level is your first suspect.")
    bx, bw = M + 108, CW - 108 - 44
    for key in TOP_DOWN:
        name, q, color = LEVELS[key]
        k.chip(M, k.y, 100, 20, key)
        cell = bw / 8
        for j in range(8):
            k.rect(bx + j * cell, k.y, cell - 2, 20, fill=mix(color, WHITE, 0.9), stroke=mix(color, WHITE, 0.55), r=2)
            k.s(bx + j * cell + (cell - 2) / 2, k.y + 13.5, str(j + 1), size=7.4, color=mix(color, WHITE, 0.35), align="c")
        k.rect(PW - M - 36, k.y, 36, 20, fill=WHITE, stroke=color, lw=0.9, r=3)
        k.y += 25
    k.y += 4
    half = (CW - 14) / 2
    y0 = k.y
    k.y += k.field(M, k.y, half, "My lowest level", n=1)
    k.y = y0
    k.y += k.field(M + half + 14, k.y, half, "Second lowest", n=1)
    k.text("If two tie, test the <b>lower</b> one first. It is cheap to rule out. If the stall survives that fix, "
           "the higher one is the real one.".replace("<b>", f'<font name="{BOLD}">').replace("</b>", "</font>"), after=8)
    k.h2("Confirm it with one question", gap_before=0)
    k.level_rows(TOP_DOWN, [("", 1.0)], {key: [it("“" + esc(CONFIRM[key]).replace("'", "’") + "”")] for key in TOP_DOWN},
                 head=False, row_h=24, chip_w=104)
    k.y += 6
    k.write("The wrong fix I have been using on myself", n=2)
    k.write("The kind of help this level needs (see page 14), and who can give it", n=2)

    # ------------------------------------------------------------ 11 ambition and mission
    k.page("Align", "Ambition and mission",
           "Dilts: identity has two sides. The ego is oriented toward survival, recognition and ambition. The soul "
           "is oriented toward purpose, contribution and mission.")
    k.callout("“Ego without soul creates ‘blind ambition.’ Soul without ego can lead to impotence and ‘burnout.’”"
              f'<br/><font name="{BOLD}" size="7.8" color="#{MUTE}">ROBERT DILTS</font>')
    y0 = k.y
    for i, (head, color, prompts) in enumerate((
            ("MY AMBITION", MUTE, ["The number", "The rank or recognition", "The lifestyle it pays for"]),
            ("MY MISSION", GOLD, ["Who is better off because I do this work", "What they get from me that they are not getting now",
                                  "What I want to be true of this agency after me"]))):
        x = M + i * (half + 14)
        k.rect(x, y0, half, 20, fill=NAVY if i == 0 else GOLD, r=4)
        k.s(x + 10, y0 + 13.5, head, font=BOLD, size=8.6, color=WHITE)
        yy = y0 + 28
        for pr in prompts:
            yy += k.field(x, yy, half, pr, n=2, gap=20)
        end = yy
    k.y = end + 2
    k.circle_choices("Right now, most of the pulling is done by:", ["Ambition", "Mission", "Both", "Neither"])
    k.h2("Two questions", gap_before=0)
    k.write("What’s my number, and what is it for?", n=3)
    k.write("Who is worse off this year because I didn’t call them?", n=3)

    # ------------------------------------------------------------ 12 alignment walk
    k.page("Align", "The alignment walk",
           "Adapted from Robert Dilts’ Level Alignment worksheet. Take the thing you diagnosed. "
           "<b>Fill it in from the bottom up (1 to 6). Then read it aloud from the top down.</b>"
           .replace("<b>", f'<font name="{BOLD}">').replace("</b>", "</font>"))
    prompts = {
        "pur": "6. Who else am I serving? What is the vision I am pursuing?",
        "idn": "5. Who am I when I do this? Who am I being called to become?",
        "bel": "4. Why? What do I value here, and what do I believe?",
        "cap": "3. How will I carry it out? What capability does it take?",
        "beh": "2. What, specifically, will I do?",
        "env": "1. When and where?",
    }
    for key in TOP_DOWN:
        name, q, color = LEVELS[key]
        rh = 78
        k.rect(M, k.y, 104, rh, fill=color, r=4)
        k.s(M + 52, k.y + rh / 2, name, font=BOLD, size=9.2, color=WHITE, align="c")
        k.s(M + 52, k.y + rh / 2 + 12, q, size=7.4, color=mix(color, WHITE, 0.82), align="c")
        k.rect(M + 108, k.y, CW - 108, rh, fill=WHITE, stroke=RULE, r=4)
        k.s(M + 118, k.y + 16, prompts[key], font=BOLD, size=8.8, color=color)
        k.lines(M + 118, k.y + 20, CW - 128, 2, gap=22)
        k.y += rh + 5
    k.y += 4
    k.write("Reading it from the top, what changed about how line 2 feels?", n=2)

    # ------------------------------------------------------------ 13 leaders: the one-on-one
    k.page("For leaders", "The ten-minute one-on-one",
           "Six questions, asked from the bottom up. Write what you hear, in their words. Stop climbing when the "
           "answer changes register. Write down the level before you prescribe anything.")
    y0 = k.y
    k.inline_field(M, y0, half, "Producer")
    k.y += k.inline_field(M + half + 14, y0, half, "Stuck on") + 6
    for i, key in enumerate(BOTTOM_UP):
        name, q, color = LEVELS[key]
        rh = 76
        k.rect(M, k.y, 104, rh, fill=color, r=4)
        k.s(M + 52, k.y + rh / 2 + 3, f"{i + 1}.  {name}", font=BOLD, size=9, color=WHITE, align="c")
        k.rect(M + 108, k.y, CW - 108, rh, fill=WHITE, stroke=RULE, r=4)
        ph = k.para(M + 118, k.y + 7, CW - 128, "“" + esc(ONE_ON_ONE[key]).replace("'", "’") + "”", CELLQ)
        k.lines(M + 118, k.y + 9 + ph, CW - 128, 2, gap=19)
        k.y += rh + 4
    k.y += 4
    y0 = k.y
    k.field(M, y0, half, "The level I am calling", n=1)
    k.y += k.field(M + half + 14, y0, half, "The kind of help it needs", n=1)
    y0 = k.y
    k.field(M, y0, half, "The fix I will NOT use this time", n=1)
    k.y += k.field(M + half + 14, y0, half, "Their 48-hour proof", n=1)

    # ------------------------------------------------------------ 14 leaders: six kinds of help
    k.page("For leaders", "Six kinds of help, one for each level",
           "From Robert Dilts’ <i>From Coach to Awakener</i>. The mistake is giving the right help at the wrong "
           "level: tips for someone who needs a sponsor, encouragement for someone who needs a teacher."
           .replace("<i>", f'<font name="{ITAL}">').replace("</i>", "</font>"))
    k.level_rows(TOP_DOWN, [("Role", 0.17), ("Dilts’ words", 0.43), ("In an agency", 0.40)],
                 {key: [f'<font name="{SERIF}" size="11" color="#{LEVELS[key][2]}">{SUPPORT[key][0]}</font>',
                        f'<font name="{ITAL}">{SUPPORT[key][1]}</font>', SUPPORT[key][2]] for key in TOP_DOWN},
                 chip_w=86, styles=[CELL, st("c2", size=8.2, lead=10.6), st("c3", size=8.4, lead=10.8)], row_h=34, pad=5)
    k.y += 4
    k.h2("Where do I spend my leadership?", gap_before=0)
    third = (CW - 16) / 3
    y0 = k.y
    for i, (nm, lv, ex) in enumerate((("Micro", "Environment · Behavior · Capability", "Pipeline meeting. Activity. Training."),
                                      ("Macro", "Beliefs & Values · Identity", "What we stand for. Where each producer fits."),
                                      ("Meta", "Identity · Purpose", "Linking people to something larger than the agency."))):
        x = M + i * (third + 8)
        k.rect(x, y0, third, 64, fill=WHITE, stroke=RULE, r=4)
        k.s(x + 10, y0 + 19, nm, font=SERIF, size=13, color=NAVY)
        k.s(x + 10, y0 + 31, lv, font=BOLD, size=6.8, color=GOLD)
        k.para(x + 10, y0 + 37, third - 62, ex, st("c4", size=8.4, lead=11))
        k.rect(x + third - 46, y0 + 36, 36, 22, fill=WHITE, stroke="B9B2A3", r=3)
        k.s(x + third - 14, y0 + 51, "%", size=8, color=MUTE, align="r")
    k.y = y0 + 72
    k.h2("My agency as a stack", gap_before=0)
    k.level_rows(TOP_DOWN, [("Today", 0.5), ("What it would take", 0.5)], {key: ["", ""] for key in TOP_DOWN},
                 chip_w=104, row_h=27)

    # ------------------------------------------------------------ 15 proof + sources
    k.page("Prove it", "One proof inside 48 hours",
           "Question first. Proof second. Then build every level underneath it. A new belief with no call block "
           "under it is a nice conversation.")
    k.write("The level I am working", n=1)
    k.write("The question that opens it (ask yourself, or have your leader ask you)", n=2)
    k.write("The proof: one action, observable, inside 48 hours", n=2)
    y0 = k.y
    k.field(M, y0, half, "Who will know I did it", n=1)
    k.y += k.field(M + half + 14, y0, half, "Day and time", n=1)
    k.h2("What I will build under it", gap_before=0)
    for key in ("cap", "beh", "env"):
        name, q, color = LEVELS[key]
        k.chip(M, k.y + 2, 100, 20, key)
        k.hline(M + 108, k.y + 20, CW - 108, color="B9B2A3")
        k.y += 30
    k.y += 2
    k.write("After the proof: what I noticed, and what I now believe about it", n=3)
    k.h2("Sources and credits", gap_before=4)
    for src in (
            "Robert Dilts, <i>A Brief History of Logical Levels</i> and <i>Logical Level Alignment</i>, nlpu.com",
            "Robert Dilts, <i>Levels of Learning and Change</i>, NLPU 100 Practitioner booklet",
            "Robert Dilts, <i>From Coach to Awakener</i> and <i>The New Leadership Paradigm</i>, nlpu.com",
            "Robert Dilts, <i>Success Factor Modeling</i>, diltsstrategygroup.com",
            "Dilts, Hallbom &amp; Smith, <i>Beliefs: Pathways to Health &amp; Well-Being</i>",
            "5-Layer story, 7 Steps to 7 Figures and field language: Randy Schwantz, The Wedge Group"):
        k.text("•  " + src.replace("<i>", f'<font name="{ITAL}">').replace("</i>", "</font>"), SMALL, after=2)
    k.y += 4
    k.text("“Correct low, recognize high,” the four boxes, the self-diagnostic and all agency examples are ours, built "
           "on Dilts’ model. “I can’t do that here” is a sentence NLP trainers use to teach the levels. The "
           "lost-account example is a teaching composite, not a real person.", SMALL, after=0)
    k.save()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    default = [os.path.join(os.path.dirname(here), "Logical-Levels-Workbook.pdf")]
    build(sys.argv[1:] or default)
