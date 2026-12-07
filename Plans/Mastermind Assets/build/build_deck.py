#!/usr/bin/env python3
"""Builds Logical-Levels-Mini-Course.pptx.

Content source of truth: Plans/Logical Levels Mini-Course — Outline.md
Usage: python3 build_deck.py [output.pptx ...]
"""
import os
import re
import sys

from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ll_common import (BOTTOM_UP, CASE_SIZES, CONFIRM, DIAGNOSTIC, EXPLAIN, GOLD, INK, LEVELS, MUTE, NAVY,
                       ONE_ON_ONE, PAPER, RULE, SIZE_ORDER, SIZES, SOFT, SPELL_CHECKER, SUPPORT, SUPPORT_SHORT,
                       TOP_DOWN, WHITE, WHY_LEVELS, mix)

HEAD = "Georgia"
BODY = "Arial"
W, H = 13.333, 7.5
LM = 0.6            # left/right margin
CW = W - 2 * LM     # content width
TOP = 1.72          # top of content area
BOT = 6.82          # bottom of content area

# ---------------------------------------------------------------- measuring

_FONT_FILES = {
    (BODY, False): ["/usr/share/fonts/truetype/croscore/Arimo-Regular.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                    "C:/Windows/Fonts/arial.ttf"],
    (BODY, True): ["/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                   "C:/Windows/Fonts/arialbd.ttf"],
    (HEAD, False): [os.path.expanduser("~/.fonts/Gelasio[wght].ttf"), "C:/Windows/Fonts/georgia.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"],
    (HEAD, True): [os.path.expanduser("~/.fonts/Gelasio[wght].ttf"), "C:/Windows/Fonts/georgiab.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"],
}
_SCALE = 4
_font_cache = {}


def _font(family, bold, size):
    key = (family, bold, round(size * 2) / 2)
    if key not in _font_cache:
        font = None
        for path in _FONT_FILES.get((family, bold), []):
            if os.path.exists(path):
                font = ImageFont.truetype(path, int(round(key[2] * _SCALE)))
                if bold and "wght" in path:
                    try:
                        font.set_variation_by_name("Bold")
                    except Exception:
                        pass
                break
        _font_cache[key] = font
    return _font_cache[key]


def _line_count(text, family, bold, size, width_in):
    font = _font(family, bold, size)
    max_px = width_in * 72 * _SCALE
    if font is None:
        return max(1, int(len(text) * size * 0.52 / (width_in * 72)) + 1)
    lines, cur = 1, 0.0
    space = font.getlength(" ")
    for word in text.split(" "):
        wlen = font.getlength(word)
        if cur and cur + space + wlen > max_px:
            lines += 1
            cur = wlen
        else:
            cur = cur + space + wlen if cur else wlen
    return lines


def _height(paras, scale, width_in, ls):
    """Estimated rendered height in inches of normalized paragraphs at a given scale."""
    total = 0.0
    for i, p in enumerate(paras):
        size = p["size"] * scale
        plain = "".join(r[0] for r in p["runs"])
        any_bold = p["bold"] or any(r[1].get("bold") for r in p["runs"])
        width = width_in - (0.24 if p["bullet"] else 0)
        n = _line_count(plain, p["font"], any_bold, size, width * 0.985)
        total += n * size * 1.19 * ls / 72
        if i < len(paras) - 1:
            total += p["gap"] * scale / 72
    return total


# ---------------------------------------------------------------- primitives

def rgb(hex_):
    return RGBColor.from_string(hex_)


def box(slide, x, y, w, h, fill=None, line=None, lw=0.75, radius=None, shape=None):
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = min(0.5, radius / min(w, h))
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(lw)
    else:
        shp.line.fill.background()
    style = shp._element.find(qn("p:style"))
    if style is not None:
        shp._element.remove(style)
    return shp


def line(slide, x1, y1, x2, y2, color=RULE, lw=1.0):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    return c


_TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*)")


def _runs(src):
    """'plain **bold** *italic*' or [(text, fmt)] -> [(text, fmt)]"""
    if isinstance(src, (list, tuple)):
        return [(t, dict(f)) for t, f in src]
    out = []
    for part in _TOKEN.split(src):
        if not part:
            continue
        if part.startswith("**"):
            out.append((part[2:-2], {"bold": True}))
        elif part.startswith("*"):
            out.append((part[1:-1], {"italic": True}))
        else:
            out.append((part, {}))
    return out


def text(slide, x, y, w, h, paras, size=16, color=INK, font=BODY, bold=False, italic=False,
         align="l", anchor="t", ls=1.08, gap=6, bullet=False, min_scale=0.62, margin=0.05, fit=True):
    """Add a text box. paras: str | [str | dict(t=..., size, color, font, bold, italic, bullet, gap, align)]."""
    if isinstance(paras, (str, dict)):
        paras = [paras]
    elif paras and all(isinstance(p, tuple) for p in paras):
        paras = [{"t": list(paras)}]  # a bare list of (text, fmt) runs is one paragraph
    norm = []
    for p in paras:
        d = p if isinstance(p, dict) else {"t": p}
        norm.append({
            "runs": _runs(d["t"]), "size": d.get("size", size), "color": d.get("color", color),
            "font": d.get("font", font), "bold": d.get("bold", bold), "italic": d.get("italic", italic),
            "bullet": d.get("bullet", bullet), "gap": d.get("gap", gap), "align": d.get("align", align),
        })
    scale = 1.0
    if fit:
        inner_w, inner_h = w - 2 * margin, h - 2 * margin
        while scale > min_scale and _height(norm, scale, inner_w, ls) > inner_h:
            scale -= 0.03
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    for i, p in enumerate(norm):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[p["align"]]
        para.line_spacing = ls
        para.space_after = Pt(round(p["gap"] * scale, 1)) if i < len(norm) - 1 else Pt(0)
        psize = max(8, round(p["size"] * scale * 2) / 2)
        if p["bullet"]:
            ppr = para._p.get_or_add_pPr()
            ppr.set("marL", str(int(Inches(0.24))))
            ppr.set("indent", str(-int(Inches(0.24))))
            bu = etree.SubElement(ppr, qn("a:buChar"))
            bu.set("char", "•")
        for txt, fmt in p["runs"]:
            run = para.add_run()
            run.text = txt
            f = run.font
            f.name = fmt.get("font", p["font"])
            f.size = Pt(max(8, round(fmt["size"] * scale * 2) / 2)) if "size" in fmt else Pt(psize)
            f.bold = fmt.get("bold", p["bold"])
            f.italic = fmt.get("italic", p["italic"])
            f.color.rgb = rgb(fmt.get("color", p["color"]))
    return tb


def chip(slide, x, y, w, h, key, sub=None, size=14, radius=0.08, label=None):
    name, question, color = LEVELS[key]
    box(slide, x, y, w, h, fill=color, radius=radius)
    paras = [{"t": label or name, "size": size, "bold": True, "color": WHITE, "gap": 1}]
    if sub is not None:
        paras.append({"t": sub if isinstance(sub, str) else question, "size": size - 3.5, "color": mix(color, WHITE, 0.82)})
    text(slide, x + 0.06, y, w - 0.12, h, paras, anchor="m", align="c", ls=1.0)


def card(slide, x, y, w, h, fill=WHITE, edge=RULE, radius=0.07):
    return box(slide, x, y, w, h, fill=fill, line=edge, lw=0.75, radius=radius)


def label(slide, x, y, w, txt, color=GOLD, size=10.5):
    text(slide, x, y, w, 0.28, txt.upper(), size=size, bold=True, color=color, fit=False)


# ---------------------------------------------------------------- deck scaffolding

class Deck:
    def __init__(self, footer_text="Logical Levels  ·  The Wedge Group"):
        self.footer_text = footer_text
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.n = 0

    def slide(self, bg=PAPER, notes=None):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(bg)
        self.n += 1
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        return s

    def content(self, eyebrow, title, notes=None, source=None, tag=None):
        s = self.slide(notes=notes)
        text(s, LM, 0.40, CW, 0.3, eyebrow.upper(), size=11, bold=True, color=GOLD, fit=False)
        text(s, LM, 0.68, CW, 0.82, title, size=31, font=HEAD, color=NAVY, anchor="m", min_scale=0.7)
        box(s, LM + 0.05, 1.52, 0.9, 0.045, fill=GOLD)
        self.footer(s, source=source, tag=tag)
        return s

    def footer(self, s, source=None, tag=None, dark=False):
        col = mix(NAVY, WHITE, 0.55) if dark else MUTE
        text(s, LM, 7.03, 4.2, 0.3, self.footer_text, size=9, color=col, fit=False)
        mid = "   ·   ".join(x for x in [tag, source] if x)
        if mid:
            text(s, 4.0, 7.03, 8.0, 0.3, mid, size=9, color=col, align="r", fit=False)
        text(s, W - LM - 0.6, 7.03, 0.6, 0.3, str(self.n), size=9, color=col, align="r", fit=False)

    def section(self, part, title, sub, notes=None):
        s = self.slide(bg=NAVY, notes=notes)
        box(s, LM, 2.55, 0.9, 0.05, fill=GOLD)
        text(s, LM, 2.0, CW, 0.4, part.upper(), size=13, bold=True, color=GOLD, fit=False)
        text(s, LM, 2.75, CW, 1.3, title, size=50, font=HEAD, color=WHITE, anchor="t")
        text(s, LM, 4.1, 9.5, 1.4, sub, size=20, color=mix(NAVY, WHITE, 0.78), ls=1.2)
        self.footer(s, dark=True)
        return s

    def quote(self, eyebrow, quote, who, kicker=None, notes=None, qsize=34):
        s = self.slide(bg=NAVY, notes=notes)
        text(s, LM, 0.6, CW, 0.3, eyebrow.upper(), size=11, bold=True, color=GOLD, fit=False)
        text(s, LM, 0.95, 1.2, 1.2, "“", size=110, font=HEAD, color=GOLD, fit=False)
        qh = 3.15 if kicker else 3.9
        text(s, LM + 0.95, 1.55, CW - 1.9, qh, quote, size=qsize, font=HEAD, color=WHITE, anchor="m", ls=1.18)
        text(s, LM + 0.95, 1.55 + qh + 0.1, CW - 1.9, 0.4, who, size=14, color=mix(NAVY, WHITE, 0.7), fit=False)
        if kicker:
            box(s, LM + 0.95, 5.55, CW - 1.9, 0.02, fill=mix(NAVY, WHITE, 0.25))
            text(s, LM + 0.95, 5.7, CW - 1.9, 1.0, kicker, size=20, color=mix(GOLD, WHITE, 0.45), anchor="t", ls=1.15)
        self.footer(s, dark=True)
        return s

    def save(self, path):
        self.prs.save(path)


def level_table(s, x, y, w, h, keys, cols, rows, chip_w=1.95, head_h=0.34, gap=0.08, size=14,
                chip_sub=True, chip_labels=None, cell_fill=WHITE):
    """Rows keyed by level. cols: [(header, fraction)]. rows: {key: [cell, ...]}; a cell is str | paras."""
    cx = x + chip_w + gap
    avail = w - chip_w - gap - gap * (len(cols) - 1)
    widths = [avail * f for _, f in cols]
    if any(hd for hd, _ in cols):
        px = cx
        for (hd, _), cw in zip(cols, widths):
            text(s, px + 0.08, y, cw - 0.1, head_h, hd.upper(), size=10.5, bold=True, color=MUTE, anchor="m", fit=False)
            px += cw + gap
        y += head_h
        h -= head_h
    rh = (h - gap * (len(keys) - 1)) / len(keys)
    for i, key in enumerate(keys):
        ry = y + i * (rh + gap)
        chip(s, x, ry, chip_w, rh, key, sub=True if chip_sub else None, size=min(15, 10 + rh * 6),
             label=(chip_labels or {}).get(key))
        px = cx
        for cell, cw in zip(rows[key], widths):
            card(s, px, ry, cw, rh, fill=cell_fill)
            text(s, px + 0.1, ry + 0.02, cw - 0.2, rh - 0.04, cell, size=size, anchor="m")
            px += cw + gap


def mini_stack(s, x, y, w, active, bar_h=0.16, gap=0.05, dim=None):
    for i, key in enumerate(TOP_DOWN):
        col = WHITE if key == active else (dim or mix(LEVELS[active][2], WHITE, 0.25))
        box(s, x, y + i * (bar_h + gap), w, bar_h, fill=col, radius=0.03)


# ---------------------------------------------------------------- slide builders

def level_slide(d, key, n, dilts, agency, sounds_label, sounds, trap, test, notes):
    color = LEVELS[key][2]
    s = d.slide(notes=notes)
    _band_head(s, key, n, "Spot it")
    text(s, LM, 4.7, 3.4, 1.95, [{"t": dilts, "italic": True, "size": 15, "color": WHITE, "gap": 6},
                                  {"t": "Robert Dilts", "size": 10.5, "bold": True, "color": mix(color, WHITE, 0.75)}],
         anchor="b", ls=1.15)
    rx, rw = 4.75, W - 4.75 - LM
    label(s, rx, 0.55, rw, "Where you see it")
    text(s, rx, 0.86, rw, 1.75, agency, size=18, ls=1.18)
    label(s, rx, 2.78, rw, sounds_label)
    card(s, rx, 3.1, rw, 1.55, fill=SOFT, edge=SOFT)
    box(s, rx, 3.1, 0.07, 1.55, fill=color)
    text(s, rx + 0.28, 3.14, rw - 0.45, 1.47, [{"t": q, "gap": 5} for q in sounds], size=17, font=HEAD,
         italic=True, anchor="m", color=INK)
    hw = (rw - 0.25) / 2
    label(s, rx, 4.9, hw, "The trap", color=MUTE)
    text(s, rx, 5.2, hw, 1.55, trap, size=15, ls=1.15)
    label(s, rx + hw + 0.25, 4.9, hw, "The test", color=color)
    card(s, rx + hw + 0.25, 5.22, hw, 1.5, fill=WHITE, edge=color)
    text(s, rx + hw + 0.4, 5.26, hw - 0.3, 1.42, test, size=15, anchor="m", ls=1.15)
    _band_foot(d, s, color)
    return s


def _band_head(s, key, n, tag):
    """Left color band shared by the two slides each level gets."""
    name, question, color = LEVELS[key]
    box(s, 0, 0, 4.25, H, fill=color)
    text(s, LM, 0.55, 3.4, 0.3, f"LEVEL {n} OF 6  ·  {tag.upper()}", size=11, bold=True,
         color=mix(color, WHITE, 0.75), fit=False)
    text(s, LM, 0.9, 3.4, 1.5, name, size=40, font=HEAD, color=WHITE, anchor="t", ls=1.0)
    qy = 2.45 if len(name) > 12 else 1.75
    text(s, LM, qy, 3.4, 0.5, question, size=22, color=mix(color, WHITE, 0.85), fit=False)
    mini_stack(s, LM, 3.35, 0.9, key)


def _band_foot(d, s, color, source=None):
    d.footer(s, source=source)
    # footer left sits on the colored band; repaint it light
    text(s, LM, 7.03, 3.4, 0.3, d.footer_text, size=9, color=mix(color, WHITE, 0.7), fit=False)


def level_explain(d, key, n, notes):
    """Dilts' own explanation of one level, then the same thing for a producer and for an agency."""
    e = EXPLAIN[key]
    color = LEVELS[key][2]
    light = mix(color, WHITE, 0.75)
    s = d.slide(notes=notes)
    _band_head(s, key, n, "What it is")
    text(s, LM, 4.82, 3.4, 0.28, "DILTS CALLS IT", size=10, bold=True, color=light, fit=False)
    first = (e["letter"] + ".  " if e["letter"] else "") + e["first"]
    text(s, LM, 5.08, 3.45, 0.75, [{"t": first, "size": 19, "font": HEAD, "color": WHITE, "gap": 1},
                                   {"t": e["first_sub"], "size": 12.5, "color": light}], fit=False, ls=1.0)
    text(s, LM, 5.92, 3.4, 0.28, "IT SUPPLIES", size=10, bold=True, color=light, fit=False)
    text(s, LM, 6.18, 3.45, 0.5, e["supplies"], size=17, bold=True, color=WHITE, fit=False)

    rx, rw = 4.75, W - 4.75 - LM
    label(s, rx, 0.45, rw, "Dilts explains it")
    text(s, rx, 0.72, rw, 1.42, e["quote"], size=17.5, font=HEAD, italic=True, ls=1.2, anchor="m")
    box(s, rx, 2.24, rw, 0.74, fill=SOFT, radius=0.06)
    box(s, rx, 2.24, 0.07, 0.74, fill=color)
    text(s, rx + 0.25, 2.24, rw - 0.4, 0.74, e["short"], size=16, bold=True, color=NAVY, anchor="m", ls=1.1)
    hw = (rw - 0.25) / 2
    rows = [(3.1, 1.5, (("For a producer", e["person"]), ("For an agency", e["org"]))),
            (5.0, 1.5, (("How much of you it takes", e["depth"]), ("What changing it looks like", e["change"])))]
    for y, h, pair in rows:
        for i, (lab, (his, ours)) in enumerate(pair):
            x = rx + i * (hw + 0.25)
            label(s, x, y, hw, lab, color=color if y < 5 else MUTE)
            card(s, x, y + 0.28, hw, h)
            text(s, x + 0.16, y + 0.33, hw - 0.32, h - 0.1,
                 [{"t": his, "font": HEAD, "italic": True, "size": 12, "color": MUTE, "gap": 5},
                  {"t": ours, "size": 14.5}], anchor="m", ls=1.12)
    _band_foot(d, s, color, source="Robert Dilts, A Brief History of Logical Levels")
    return s


def summary_table(s):
    """Dilts' one-table summary: his first-person name for each level and what it supplies."""
    says = {"pur": "“This is for…”", "idn": "“I am…”   “I’m not…”", "bel": "“I believe…”   “What matters is…”",
            "cap": "“I know how to…”", "beh": "“I did…”   “I didn’t…”", "env": "“Here, on Tuesday, with this list…”"}
    rows = {}
    for k in TOP_DOWN:
        e = EXPLAIN[k]
        name = [((e["letter"] + ".  ") if e["letter"] else "", {"bold": True, "color": GOLD}),
                (e["first"], {"bold": True, "color": NAVY}),
                ("   " + e["first_sub"], {"color": MUTE, "size": 11.5})]
        rows[k] = [{"t": name, "font": HEAD, "size": 15},
                   {"t": e["supplies"], "bold": True, "color": NAVY, "size": 15},
                   {"t": says[k], "font": HEAD, "italic": True, "size": 15}]
    level_table(s, LM, TOP - 0.08, CW, 4.12, TOP_DOWN,
                [("Dilts’ name for it", 0.4), ("It supplies", 0.27), ("A producer says it", 0.33)], rows)
    y = TOP + 4.18
    box(s, LM, y, CW, BOT - y, fill=SOFT, radius=0.07)
    text(s, LM + 0.3, y, CW - 0.6, BOT - y,
         [{"t": [("WHY THEY ARE LEVELS, NOT A LIST  ·  DILTS:   ", {"bold": True, "color": GOLD, "size": 10.5}),
                 (WHY_LEVELS, {"font": HEAD, "italic": True})], "gap": 3},
          {"t": "A book of business is at a different level than the dials that built it. Each level is made from "
                "the one below it, and organizes it.", "bold": True, "color": NAVY}], size=14.5, anchor="m", ls=1.12)


def sizes_table(s, y=TOP - 0.08, h=4.2, strip=True):
    """Five sizes of change: Dilts' summary of Bateson's levels of learning."""
    chip_w, gap, head_h = 2.75, 0.08, 0.34
    avail = CW - chip_w - gap * 2
    cols, cx = [], LM + chip_w + gap
    for hd, fr in (("Dilts’ description", 0.54), ("In an agency", 0.46)):
        cols.append((hd, cx, avail * fr))
        cx += avail * fr + gap
    for hd, px, w in cols:
        text(s, px + 0.08, y, w, head_h, hd.upper(), size=10.5, bold=True, color=MUTE, anchor="m", fit=False)
    rh = (h - head_h - gap * 4) / 5
    for i, key in enumerate(SIZE_ORDER):
        ours, bateson, his, agency = SIZES[key]
        col = LEVELS[key][2]
        ry = y + head_h + i * (rh + gap)
        box(s, LM, ry, chip_w, rh, fill=col, radius=0.08)
        text(s, LM + 0.1, ry, chip_w - 0.2, rh,
             [{"t": ours, "size": 16, "bold": True, "color": WHITE, "gap": 1},
              {"t": bateson, "size": 11, "color": mix(col, WHITE, 0.82)}], anchor="m", align="c", ls=1.0)
        cells = ((his, {"font": HEAD, "italic": True, "size": 13}), (agency, {"size": 14}))
        for (_, px, w), (cell, kw) in zip(cols, cells):
            card(s, px, ry, w, rh)
            text(s, px + 0.14, ry + 0.06, w - 0.28, rh - 0.12, {"t": cell, **kw}, anchor="m", ls=1.1)
    if strip:
        sy = y + h + 0.12
        box(s, LM, sy, CW, BOT - sy, fill=NAVY, radius=0.08)
        text(s, LM + 0.3, sy, CW - 0.6, BOT - sy,
             [("Training delivers “better in the same box.”  ", {"bold": True, "color": WHITE}),
              ("If the producer needs a different box, more training is the spell checker.",
               {"bold": True, "color": mix(GOLD, WHITE, 0.45)})], size=18, font=HEAD, anchor="m", align="c")


def _size_note(kind, n):
    size = CASE_SIZES.get((kind, n))
    return "\n\nSize of change: " + size if size else ""


def case_slide(d, n, title, who, symptom, tried, says, says_label, looks, is_key, is_text, move, proof, notes,
               tag="Composite case", kind="Case file", is_label=None):
    s = d.content(f"{kind} {n}", title, notes=notes + _size_note(kind, n), tag=tag)
    lx, lw = LM, 4.75
    y = TOP
    for lab, body, hgt in (("Who", who, 0.72), ("Symptom", symptom, 0.46), ("What leadership tried", tried, 0.72)):
        label(s, lx, y, lw, lab, color=MUTE)
        text(s, lx, y + 0.26, lw, hgt, body, size=15, ls=1.12)
        y += 0.26 + hgt + 0.08
    label(s, lx, y, lw, says_label, color=MUTE)
    sh = BOT - (y + 0.3)
    card(s, lx, y + 0.3, lw, sh, fill=SOFT, edge=SOFT)
    box(s, lx, y + 0.3, 0.07, sh, fill=MUTE)
    text(s, lx + 0.25, y + 0.34, lw - 0.4, sh - 0.08, [{"t": q, "gap": 5} for q in says], size=16, font=HEAD,
         italic=True, anchor="m")
    rx = lx + lw + 0.4
    rw = W - LM - rx
    color = LEVELS[is_key][2]
    # looks like -> is
    text(s, rx, TOP - 0.02, 1.0, 0.36, "LOOKS LIKE", size=10.5, bold=True, color=MUTE, anchor="m", fit=False)
    px = rx + 1.05
    for k in looks:
        nm = LEVELS[k][0]
        cwid = 0.5 + 0.095 * len(nm)
        b = box(s, px, TOP, cwid, 0.32, fill=PAPER, line=MUTE, radius=0.06)
        text(s, px, TOP, cwid, 0.32, nm, size=11, color=MUTE, anchor="m", align="c", fit=False)
        px += cwid + 0.1
    by = TOP + 0.5
    bh = 2.05
    box(s, rx, by, rw, bh, fill=color, radius=0.08)
    text(s, rx + 0.25, by + 0.12, rw - 0.5, 0.36, (is_label or f"WHAT IT IS:  {LEVELS[is_key][0].upper()}"),
         size=12, bold=True, color=mix(color, WHITE, 0.8), fit=False)
    text(s, rx + 0.25, by + 0.5, rw - 0.5, bh - 0.62, is_text, size=17, color=WHITE, ls=1.16, anchor="m")
    my = by + bh + 0.18
    label(s, rx, my, rw, "The move")
    mh = BOT - 0.78 - (my + 0.28)
    text(s, rx, my + 0.28, rw, mh, move, size=15.5, ls=1.15)
    py = BOT - 0.66
    card(s, rx, py, rw, 0.66, fill=WHITE, edge=GOLD)
    text(s, rx + 0.15, py, 1.5, 0.66, "48-HOUR PROOF", size=10.5, bold=True, color=GOLD, anchor="m", fit=False)
    text(s, rx + 1.65, py + 0.02, rw - 1.8, 0.62, proof, size=14, anchor="m", ls=1.08)
    return s


def four_boxes(s):
    """The doing-it / has-the-map grid (ours, built on Dilts' behavior / capability distinction)."""
    gx, gy = LM + 1.55, TOP + 0.42
    gw, gh = (CW - 1.55 - 0.15) / 2, (BOT - gy - 0.15) / 2
    text(s, gx, TOP, gw, 0.38, "HAS THE MAP", size=11.5, bold=True, color=LEVELS["cap"][2], anchor="m", align="c", fit=False)
    text(s, gx + gw + 0.15, TOP, gw, 0.38, "NO MAP", size=11.5, bold=True, color=MUTE, anchor="m", align="c", fit=False)
    text(s, LM, gy, 1.45, gh, "DOING IT", size=11.5, bold=True, color=LEVELS["beh"][2], anchor="m", align="r", fit=False)
    text(s, LM, gy + gh + 0.15, 1.45, gh, "NOT DOING IT", size=11.5, bold=True, color=MUTE, anchor="m", align="r", fit=False)
    cells = [
        (0, 0, "Performing", LEVELS["bel"][2], "Raise the target and get out of the way.", None),
        (1, 0, "Ritual", GOLD, "Activity without results. Sixty dials, no appointments. Leaders praise it because "
                               "the activity report looks good.", "Fix: teach. Not more dials."),
        (0, 1, "Withheld", LEVELS["idn"][2], "They can, and they don’t. This is never a training problem. Randy’s "
                                             "5-Layer producer.", "Fix: look up (beliefs, identity) or down (environment)."),
        (1, 1, "Untrained", LEVELS["env"][2], "Teach first. Then see which box they move to.", None),
    ]
    for cx_, cy_, ttl, col, body, fix in cells:
        x, y = gx + cx_ * (gw + 0.15), gy + cy_ * (gh + 0.15)
        card(s, x, y, gw, gh, fill=mix(col, WHITE, 0.9), edge=mix(col, WHITE, 0.55))
        box(s, x, y, 0.09, gh, fill=col)
        paras = [{"t": ttl, "font": HEAD, "size": 24, "color": col, "bold": True, "gap": 6}, {"t": body, "gap": 6}]
        if fix:
            paras.append({"t": fix, "bold": True, "color": NAVY})
        text(s, x + 0.3, y + 0.08, gw - 0.5, gh - 0.16, paras, size=15, anchor="m", ls=1.14)


def four_lines(s):
    """Randy's four warm-introduction lines sorted by level, with the sort and the move."""
    four = [("cap", "“I don’t know who they know.”"), ("beh", "“I think I need to do more work on their account before I…”"),
            ("bel", "“I don’t want to impose on my clients.”"), ("idn", "“I’m just not comfortable asking.”")]
    lw = 5.6
    label(s, LM, TOP - 0.04, lw, "Four lines, four levels, one producer", color=MUTE)
    rh = (BOT - TOP - 0.3 - 0.1 * 3) / 4
    for i, (key, q) in enumerate(four):
        yy = TOP + 0.3 + i * (rh + 0.1)
        chip(s, LM, yy, 1.55, rh, key, size=11.5)
        card(s, LM + 1.63, yy, lw - 1.63, rh, fill=SOFT, edge=SOFT)
        text(s, LM + 1.8, yy + 0.02, lw - 1.95, rh - 0.04, q, size=16, font=HEAD, italic=True, anchor="m")
    rx = LM + lw + 0.4
    rw = W - LM - rx
    label(s, rx, TOP - 0.04, rw, "How to sort it")
    text(s, rx, TOP + 0.26, rw, 1.5,
         [{"t": "**Test the lowest first.** It’s cheap. Build the who-they-know map together.", "gap": 6},
          {"t": "**If the ask still doesn’t happen,** that was a mask. Move up."}], size=15.5, ls=1.15)
    col = LEVELS["bel"][2]
    box(s, rx, TOP + 1.85, rw, 1.25, fill=col, radius=0.08)
    text(s, rx + 0.25, TOP + 1.9, rw - 0.5, 1.15,
         [{"t": "WHAT IT USUALLY IS:  BELIEF AND VALUE", "size": 11.5, "bold": True, "color": mix(col, WHITE, 0.8), "gap": 4},
          {"t": "Asking is taking. Underneath is something honorable: never be a burden to people who trust you.",
           "size": 16, "color": WHITE}], anchor="m", ls=1.14)
    label(s, rx, TOP + 3.25, rw, "The move: honor it, then widen it")
    text(s, rx, TOP + 3.52, rw, BOT - TOP - 3.52,
         "“You don’t want to impose because you take the relationship seriously. Good. Now, her friend runs a company "
         "the same size, and nobody has looked at his program the way you looked at hers. Who is protected by you "
         "staying quiet?”", size=15, font=HEAD, italic=True, ls=1.18, anchor="m")


# ---------------------------------------------------------------- the deck

def build(paths):
    d = Deck()

    # 1 — title
    s = d.slide(bg=NAVY, notes=(
        "Open cold with the question: what is the tool you already own and aren't using? Hold the answer; "
        "it is the thread for the whole session.\n\nModel: Robert Dilts' Neuro-Logical Levels. "
        "Purpose is our teaching name for the level Dilts calls Spiritual / Vision & Purpose."))
    text(s, LM, 1.15, 7.2, 0.35, "LOGICAL LEVELS", size=14, bold=True, color=GOLD, fit=False)
    text(s, LM, 1.6, 7.3, 2.6, "Stop Fixing the Wrong Problem", size=58, font=HEAD, color=WHITE, ls=1.02)
    box(s, LM + 0.05, 4.3, 0.9, 0.05, fill=GOLD)
    text(s, LM, 4.5, 6.9, 1.2, "Why capable producers stall, and how to find the level where it is actually stuck",
         size=21, color=mix(NAVY, WHITE, 0.8), ls=1.2)
    text(s, LM, 6.25, 7.0, 0.6, [{"t": "Randy Schwantz  ·  The Wedge Group", "size": 14, "bold": True, "color": WHITE, "gap": 3},
                                  {"t": "Built on Robert Dilts’ Neuro-Logical Levels", "size": 12, "color": mix(NAVY, WHITE, 0.6)}],
         fit=False)
    sx, sw, sy, bh, g = 8.55, 4.15, 1.2, 0.78, 0.12
    for i, key in enumerate(TOP_DOWN):
        name, q, col = LEVELS[key]
        yy = sy + i * (bh + g)
        box(s, sx, yy, sw, bh, fill=col, radius=0.08)
        text(s, sx + 0.25, yy, 2.4, bh, name, size=17, bold=True, color=WHITE, anchor="m", fit=False)
        text(s, sx + 2.0, yy, sw - 2.2, bh, q, size=13, color=mix(col, WHITE, 0.85), anchor="m", align="r", fit=False)

    # 2 — Part A
    d.section("Part A", "See the levels",
              "Seven short lessons. Each one starts with one of Robert Dilts’ own demonstrations, "
              "then puts it inside an agency.",
              notes=("Part A is about 75 minutes. Modules 1–7 in the outline. Each level gets two slides: Dilts' "
                     "explanation, then how to spot it. To hold Part A to 60 minutes: show both slides for the "
                     "level the room argues about and only the first slide for the rest, skip the five-sizes "
                     "table and keep the spell checker, and leave the three producers in Module 7 for the "
                     "workbook."))

    # 3 — two people
    s = d.content("Module 1", "Two people who had the tool and didn’t use it",
                  source="Dilts, Hallbom & Smith, Beliefs, ch. 1  ·  Randy Schwantz, 5-Layer story",
                  notes=(
        "LEFT is Dilts' story, from the book Beliefs. He was presenting to special-education teachers. Quote: "
        "'You know, I think the NLP strategy for spelling is great and I use it on all my students. It just "
        "doesn't work for me.' He tested her; she could spell the word frontwards and backwards. 'Because she "
        "didn't believe that she could spell, she would discount her new ability.'\n\n"
        "RIGHT is Randy's own story. Tell it in your words: the 5-Layer stacks problems one on top of the other "
        "to position you as a problem solver, so when they have a problem they think of you. Without it you have "
        "200 cold prospects who don't know you from Adam. We were stuck at the behavior level: use the 5-Layer.\n\n"
        "Land it: same finding in two rooms, forty years apart."))
    cw_ = (CW - 0.4) / 2
    for i, (hd, col, body) in enumerate((
        ("Robert Dilts’ classroom", LEVELS["bel"][2],
         ["A teacher raises her hand:",
          {"t": "“I use the spelling strategy on all my students. It just doesn’t work for me.”", "font": HEAD,
           "italic": True, "size": 21, "gap": 10},
          "He tests her. It works. She spells the word forwards and backwards.",
          "She still doesn’t believe she can spell, so she discounts what she just did."]),
        ("Randy’s coaching call", NAVY,
         ["A producer with 200 cold prospects in the database who “don’t know you from Adam.”",
          "The 5-Layer Voicemail & Email is already in Bignition.",
          {"t": "The coaching: “Use the 5-Layer.”", "font": HEAD, "italic": True, "size": 21, "gap": 10},
          "It doesn’t happen."]))):
        x = LM + i * (cw_ + 0.4)
        card(s, x, TOP, cw_, 3.85)
        box(s, x, TOP, cw_, 0.5, fill=col, radius=0.07)
        text(s, x + 0.25, TOP, cw_ - 0.5, 0.5, hd.upper(), size=12, bold=True, color=WHITE, anchor="m", fit=False)
        text(s, x + 0.3, TOP + 0.65, cw_ - 0.6, 3.1, body, size=18, gap=10, ls=1.15, anchor="m")
    box(s, LM, 5.8, CW, 1.0, fill=NAVY, radius=0.08)
    text(s, LM + 0.3, 5.8, CW - 0.6, 1.0,
         [("Both could do it. Neither did.  ", {"bold": True, "color": WHITE}),
          ("The tool was never the problem.", {"color": mix(GOLD, WHITE, 0.45), "bold": True})],
         size=24, font=HEAD, anchor="m", align="c")

    # 4 — Randy's question
    d.quote("Randy’s question",
            "Would this help you be seen and heard, and increase the likelihood someone will email you back or "
            "take your call, because they now know who you are and what you stand for?",
            "Randy Schwantz, to the producer who wouldn’t use the 5-Layer",
            kicker="They said yes. That was the belief change.",
            notes=("Read it slowly. This is your question, word for word from your notes. Then: 'They said yes. That "
                   "was the belief change.' Nothing about the tool changed. What it meant changed."), qsize=31)

    # 5 — Dilts quote
    d.quote("Dilts found the same thing",
            "If people really believe they can’t do something, they’re going to find an unconscious way to keep "
            "the change from occurring.",
            "Robert Dilts, Beliefs: Pathways to Health & Well-Being",
            kicker="Two more training sessions would have changed nothing.",
            notes=("Full quote continues: 'They'll find a way to interpret the results to conform to their existing "
                   "belief.' Ask the room: what is the tool you already own and aren't using? Write it down."))

    # 6 — six problems
    s = d.content("The big idea", "“Not doing it” is six different problems",
                  source="Levels and questions: Robert Dilts",
                  notes=("Walk the stack from the bottom. Dilts tied the levels to six questions: where and when, "
                         "what, how, why, who, and for whom / for what. Each level needs a different kind of help. "
                         "Second idea to plant: a stuck producer is not broken. Their levels are lined up around "
                         "something other than the goal, usually protecting what they already have."))
    stuck = {"pur": "“There’s no reason bigger than the number.”", "idn": "“That’s not me.”",
             "bel": "“It won’t work.”  “It isn’t right.”", "cap": "“I don’t know how.”",
             "beh": "“I didn’t do it.”", "env": "“I can’t do it here, now.”"}
    rh, g = 0.74, 0.1
    for i, key in enumerate(TOP_DOWN):
        name, q, col = LEVELS[key]
        yy = TOP + i * (rh + g)
        box(s, LM, yy, 3.0, rh, fill=col, radius=0.08)
        text(s, LM + 0.22, yy, 2.7, rh, name, size=18, bold=True, color=WHITE, anchor="m", fit=False)
        card(s, LM + 3.1, yy, 2.9, rh)
        text(s, LM + 3.28, yy, 2.6, rh, q, size=16, color=col, bold=True, anchor="m", fit=False)
        card(s, LM + 6.1, yy, CW - 6.1, rh)
        text(s, LM + 6.32, yy, CW - 6.5, rh, stuck[key], size=18, font=HEAD, italic=True, anchor="m", fit=False)

    # 7 — dangerous
    s = d.content("Module 2  ·  Feel it before you learn it", "One word, five levels",
                  source="Robert Dilts, A Brief History of Logical Levels",
                  notes=("This is how Dilts found the labels. Read the five lines aloud from the BOTTOM up, slowly. "
                         "Same judgment each time. Ask the room where it started to sting. His words: 'people would "
                         "feel progressively more offended or complimented, depending on the positive or negative "
                         "nature of the judgment.'\n\nWhy it climbs, in his words: 'the space or territory implied by "
                         "each statement becomes progressively larger,' and 'higher levels of process mobilize a "
                         "deeper commitment of the nervous system.' He also runs it as a compliment. Try it: your "
                         "surroundings are exceptional; the way you behaved in that particular situation was exceptional; you "
                         "really have the capability to be exceptional; what you believe and value is exceptional; "
                         "you are exceptional. That direction is the case for recognizing high."))
    keys5 = ["idn", "bel", "cap", "beh", "env"]
    danger = {"env": "That object in your environment is dangerous.",
              "beh": "Your actions in that particular context were dangerous.",
              "cap": "Your inability to make effective judgments is dangerous.",
              "bel": "Your beliefs and values are dangerous.",
              "idn": "You are a dangerous person."}
    level_table(s, LM, TOP, 8.1, BOT - TOP, keys5, [("", 1.0)],
                {k: [{"t": danger[k], "font": HEAD, "size": 19}] for k in keys5}, chip_sub=False, head_h=0)
    box(s, 9.05, TOP, 0.06, BOT - TOP, fill=GOLD)
    text(s, 9.35, TOP, 3.4, BOT - TOP,
         [{"t": "Read from the bottom up.", "bold": True, "size": 19, "color": NAVY, "gap": 12},
          {"t": "Same word every time. Dilts noticed people “feel progressively more offended or complimented” as the "
                "statement climbs.", "gap": 12},
          {"t": "That climb is the model.", "bold": True, "color": NAVY}], size=17, anchor="m", ls=1.2)

    # 8 — lost account
    s = d.content("Module 2  ·  The same thing in an agency", "He lost his third-largest account. What do you say Monday?",
                  tag="Composite case", source="Pattern: Dilts’ spelling-test example",
                  notes=("Set-up: a producer loses his third-largest account on a broker-of-record letter, three weeks "
                         "before renewal. Five things his sales leader can say. Dilts' original is a teacher talking "
                         "to a student who did poorly on a spelling test: 'The noise in the room makes it difficult "
                         "to take tests' / 'You did poorly on this particular test' / 'You are not very good at "
                         "spelling' / 'If you cannot spell well you cannot do well in school' / 'You are a "
                         "stupid/learning disabled person.'\n\nAsk: which one would you still be hearing at 2 a.m.? "
                         "Which one could you act on Monday?"))
    said = {
        "idn": ["“Maybe you’re just not a middle-market producer.”", "He hears it for the rest of his career."],
        "bel": ["“If you can’t hold your big accounts, you’ll never build a real book.”", "He carries it for a year."],
        "cap": ["“You’re not strong with financial buyers.”", "Something, if someone teaches him."],
        "beh": ["“You hadn’t been in front of the CFO since last renewal.”", "Something specific, this week."],
        "env": ["“That class of business got hammered this year. Tough market to defend.”", "Nothing. But he isn’t wounded."],
    }
    level_table(s, LM, TOP, CW, BOT - TOP, keys5,
                [("The leader says", 0.62), ("What he can do with it", 0.38)],
                {k: [{"t": v[0], "font": HEAD, "italic": True, "size": 16.5}, {"t": v[1], "size": 15}] for k, v in said.items()},
                chip_sub=False)

    # 9 — correct low recognize high
    s = d.content("Module 2  ·  What to do with that", "Correct low. Recognize high.",
                  source="Our application of Dilts’ observation",
                  notes=("This phrase is ours, not Dilts'. It applies his observation. Correct at the level where it "
                         "can be fixed. Recognize at the level where it lands. For producers: watch the level of your "
                         "own explanation after a loss. It decides whether you pick up the phone tomorrow."))
    hw = (CW - 0.4) / 2
    card(s, LM, TOP, hw, 2.8)
    label(s, LM + 0.3, TOP + 0.2, hw - 0.6, "Correct where it can be fixed", color=LEVELS["beh"][2])
    chip(s, LM + 0.3, TOP + 0.66, 1.6, 0.46, "beh", size=12)
    text(s, LM + 2.1, TOP + 0.54, hw - 2.35, 0.72, "“You hadn’t seen the CFO since last renewal.”", size=17.5, font=HEAD,
         italic=True, anchor="m")
    chip(s, LM + 0.3, TOP + 1.44, 1.6, 0.46, "cap", size=12)
    text(s, LM + 2.1, TOP + 1.32, hw - 2.35, 0.72, "“Let’s work on how you handle a financial buyer.”", size=17.5,
         font=HEAD, italic=True, anchor="m")
    text(s, LM + 0.3, TOP + 2.2, hw - 0.6, 0.45, "Specific. Fixable. He leaves with something to do.", size=15,
         color=MUTE, anchor="m")
    x2 = LM + hw + 0.4
    card(s, x2, TOP, hw, 2.8)
    label(s, x2 + 0.3, TOP + 0.2, hw - 0.6, "Recognize where it lands", color=LEVELS["idn"][2])
    chip(s, x2 + 0.3, TOP + 1.05, 1.6, 0.46, "idn", size=12)
    text(s, x2 + 2.1, TOP + 0.6, hw - 2.35, 1.4, "“You’re becoming the producer CFOs in this town call first.”",
         size=21, font=HEAD, italic=True, anchor="m", ls=1.15)
    text(s, x2 + 0.3, TOP + 2.2, hw - 0.6, 0.45, "He leaves knowing who he is turning into.", size=15, color=MUTE,
         anchor="m")
    box(s, LM, 4.72, CW, 1.05, fill=SOFT, radius=0.07)
    text(s, LM + 0.3, 4.72, CW - 0.6, 1.05,
         [("Under pressure most of us do the reverse.  ", {"bold": True, "color": NAVY}),
          ("“You’re just not a hunter” for the miss. “Nice job on that one” for the win.", {})],
         size=17, anchor="m")
    text(s, LM + 0.05, 5.95, CW, 0.85,
         [("Producers, watch your own.  ", {"bold": True, "color": NAVY}),
          ("“That underwriter killed me” and “I’m not cut out for this” are the same loss at two levels. "
           "The level you explain it at decides whether you pick up the phone tomorrow.", {})],
         size=15.5, anchor="m", ls=1.15)

    # 10 — piano
    s = d.content("Module 3  ·  The six levels", "Dilts’ piano, and a producer’s first call",
                  source="Piano: Robert Dilts, Levels of Learning and Change (NLPU)",
                  notes=("Dilts' words: 'The keys of a piano and notes on a page of sheet music are in the environment. "
                         "Pushing down a piano key with one's finger is a behavior. Playing music (sight reading the "
                         "notes and coordinating one's fingers to produce sounds in the right order) is a capability. "
                         "Appreciating music is a function of beliefs and values. Being a musician is a combination "
                         "of all of these processes.' The Purpose row for the piano is our addition; Dilts' example "
                         "stops at identity."))
    piano = {
        "pur": [{"t": "Who the music is for", "color": MUTE, "italic": True},
                "The owner and the people on his payroll, better protected because you showed up. Your family."],
        "idn": ["Being a musician", "Being a producer, not an account manager with a producer’s title."],
        "bel": ["Appreciating music", "Believing this buyer is better off for the conversation."],
        "cap": ["Playing music", "Hearing “we’re happy with our agent” and knowing three places to go from there."],
        "beh": ["Pressing one key", "One dial. One voicemail. One question asked."],
        "env": ["The keys and the sheet music", "The list, the phone, Tuesday at 8:00, the door, the renewal calendar."],
    }
    level_table(s, LM, TOP - 0.08, CW, BOT - TOP + 0.08, TOP_DOWN,
                [("The piano (Dilts)", 0.33), ("A first call on a prospect", 0.67)], piano, size=15.5)

    # 11 — speed limit
    d.quote("Module 3  ·  Dilts’ speed limit",
            "If one does not value the speed limit, one will not maintain it, even if one is capable.",
            "Robert Dilts, Levels of Learning and Change",
            kicker="Every agency has a producer who knows exactly how to ask for an introduction.",
            notes=("Set it up: pushing the gas pedal is a behavior. Holding the speed limit is a capability. "
                   "'Respecting the speed limit is a result of valuing laws and believing that there are consequences "
                   "if they are not kept.' Then the line on the slide. 'Being a good driver is a function of aligning "
                   "all of these levels.'"))

    # Dilts' own summary table
    s = d.content("Module 3  ·  Dilts’ own summary", "The six levels, in the first person",
                  source="Robert Dilts, A Brief History of Logical Levels",
                  notes=("This is Dilts' summary of the model. In 1987 he labeled the levels as the ABCs: what I Am, "
                         "what I Believe, what I am Capable of, what I Do, my Environment. Read it down the page as "
                         "A, B, C, D, E. He ties them to the W questions we use to organize our lives: where, when, "
                         "what, how (he calls it 'the backward W question'), why and who.\n\nWhat makes them levels "
                         "and not a list: his opening example is the speed of a car. Speed is not the car, the road "
                         "or the clock. It 'is the relationship between distance and time.' Each level is made from "
                         "the one below and organizes it.\n\nThe 'It supplies' column follows Dilts' figures and "
                         "text. The article's printed table shows Mission beside beliefs and Permission & Motivation "
                         "beside identity; his figures and his sentences put them the other way round, as here. "
                         "The right-hand column is ours. Workbook page 3 has his explanation of each level with room to write "
                         "where it shows up for them."))
    summary_table(s)

    # the six levels, bottom-up: Dilts' explanation, then how to spot it
    explain_notes = {
        "env": ("E in Dilts' ABCs: 'My Environment, external context.' His fuller sentence: the environment is 'when "
                "and where the operations and relationships within a system or organization take place.' Two "
                "points. It is the most basic influence, and people also shape it. By year ten most of a producer's "
                "environment is self-built: the book, the calendar, who they sit near. That is why it is real, and "
                "why it is also the most respectable cover story on the stack."),
        "beh": ("D: 'What I Do or have Done.' Note 'have done': behavior includes the record. Dilts' label for what "
                "this level supplies is Actions & Reactions. The reading of those two words is ours: an action is "
                "chosen; a reaction is pulled out of you by the environment. On reactions he is explicit: 'a "
                "particular behavioral reaction to a particular environmental stimulus is essentially a reflex or "
                "habit,' which is Bateson's Learning 0, no change. 'I got slammed' describes a day of reactions."),
        "cap": ("C: 'My Capabilities, strategies and states.' It supplies maps and plans. Dilts: 'Many of our "
                "behaviors come from mental maps and other internal processes whose source is within our minds... "
                "You can remember conversations and events that took place years ago. You can imagine events that "
                "may happen years from now.' That is why Step 5, pre-call strategy, is capability work: the call is "
                "run in the head before it is run in the room. 'States' (our reading): part of capability is being "
                "able to get calm and curious before the block, and back there after a rough call. Changing "
                "capability is Bateson's Learning I: gradual, incremental, inside the box."),
        "bel": ("B: 'My Belief system, values and meanings.' It supplies permission and motivation. How Dilts found "
                "this level: beliefs 'were not simply another type of strategy. Instead, they often tended to "
                "operate upon particular strategies... a certain belief could either function as motivation or "
                "interference.' So a belief is not one more skill. It is what switches skills on and off. "
                "'Meanings': the sentence 'we're happy with our agent' is a closed door to one producer and an "
                "opening to another. Changing a belief is Bateson's Learning II: a switch, not a gradual climb."),
        "idn": ("A: 'Who I Am.' Dilts: 'Identity level processes involve people's sense of role and mission with "
                "respect to their vision and the larger systems of which they are members.' Role is the ego side, "
                "mission the soul side (Module 7). His cascade: 'A particular identity or role is expressed in terms "
                "of several key values and beliefs, which determine the priorities to be followed by individuals "
                "within the role.' Changing it is Bateson's Learning III: out of the box and out of the building."),
        "pur": ("Dilts calls this level spiritual, and says 'we could call this level one of trans-mission.' We "
                "teach it as Purpose. His figure draws it as rings widening above identity: family, profession, "
                "community, planet, with the questions 'Who else? For whom?' For a group it is what he calls a "
                "relational field, 'sometimes referred to as a group mind, a group spirit.' Keep it concrete. Name "
                "the people."),
    }
    level_explain(d, "env", 1, explain_notes["env"])
    level_slide(d, "env", 1,
                "“Environmental factors determine the external opportunities or constraints a person has to react to.”",
                "The calendar. The book itself: how many accounts, what size, who services them. The list. The market "
                "and carrier appetite. Who can hear you on the phone. Renewal season.",
                "Sounds like", ["“It’s 1/1 renewals.”", "“I’ve got 140 accounts.”", "“Nobody gave me a list.”"],
                "Real, common and cheap to fix. Also the most respectable cover story on the whole stack.",
                "“If that were fixed by Friday, would you do it Monday?”",
                "Sounds-like lines here are typical, not from Randy's notes. To the producer the comp plan is "
                "environment; to the agency it is a statement of values.")
    level_explain(d, "beh", 2, explain_notes["beh"])
    level_slide(d, "beh", 2,
                "“Behavior is made up of the specific actions or reactions taken within the environment.”",
                "One act you could film. The dial. The 5-Layer sent. The introduction asked for. The service plan "
                "written and delivered.",
                "Sounds like  ·  Randy’s field notes",
                ["“I was planning to make calls, but I got slammed.”", "“I had a client problem I had to fix.”",
                 "“I’ll do it when I can.”"],
                "Every stuck shows up here, so this is where most coaching aims.",
                "“You know how, you believe it works, it feels like you, and it still isn’t on the calendar?” "
                "Four yeses: it’s structure. Any no: look higher.",
                "All three lines are verbatim from Randy's language bank (Steps 1 and 3).")
    level_explain(d, "cap", 3, explain_notes["cap"])
    level_slide(d, "cap", 3,
                "“Capabilities guide and give direction to behavioral actions through a mental map, plan or strategy.”",
                "The map in the producer’s head. How they think about an incumbent. What they listen for. What they "
                "do in the twenty seconds after the CFO says “send me a quote.”",
                "Sounds like  ·  Randy’s field notes",
                ["“This is complicated.”", "“I don’t know what my average size account is.”",
                 "“I don’t know who they know.”"],
                "Watching the video is not capability. Neither is making the dials.",
                "Change the situation. A different buyer, a different stall. Capability holds. A memorized behavior "
                "collapses.",
                "Lines verbatim from Randy's bank (Steps 1 and 4). Dilts' listening cues for this level: know, how, "
                "am able, think.")
    level_explain(d, "bel", 4, explain_notes["bel"])
    level_slide(d, "bel", 4,
                "“Beliefs and values provide the reinforcement (motivation and permission) that supports or denies "
                "capabilities.”",
                [{"t": "A belief is what I hold true: “Buyers buy on price.” A value is what wins when two good things "
                       "collide: the relationship, or the growth.", "gap": 8},
                 {"t": "**The word is permission.** Beliefs decide which of your skills you are allowed to use."}],
                "Sounds like  ·  Randy’s field notes",
                ["“Cold call doesn’t work.”", "“I don’t want to impose on my clients.”"],
                "Another script. They already know how.",
                "“You clearly can. What makes it not worth it?” Watch the stomach. Dilts: beliefs reach “the heart "
                "and ‘guts.’”",
                "Two things on one level, as Dilts teaches it. Dilts' cues: if... then, one should, we have to. "
                "'Values and beliefs determine how events are given meaning.' Body tell is from his Level Alignment "
                "article: beliefs call into play 'structures as deep as the autonomic nervous system (such as the "
                "heart and guts).'")
    level_explain(d, "idn", 5, explain_notes["idn"])
    level_slide(d, "idn", 5,
                "Identity “consolidates whole systems of beliefs and values into a sense of self.”",
                "“The relationship guy.” “A networker.” “A service agency.” “A salesman, not a manager.” Not job "
                "titles. Each one makes some actions feel natural and others feel like wearing someone else’s clothes.",
                "Sounds like  ·  Randy’s field notes",
                ["“Hey man, this is just not me. I’m more of a networker.”", "“I’m just not comfortable asking.”"],
                "Call blocks and quotas. You get the body, not the person.",
                "“Picture yourself doing this every week for a year. Is that you? Do you want to be that person?”",
                "Optional Dilts story, the two smokers (Beliefs, ch. 6): one quits because it bothers other people; "
                "'you're helping them to change a habit.' Another says 'If I can quit smoking, I can do anything. I "
                "can really be the person I've always wanted to be.' With him 'you'll be dealing with who the person "
                "is and who they'll become.' Same behavior, different level.")
    level_explain(d, "pur", 6, explain_notes["pur"])
    level_slide(d, "pur", 6,
                "“We are a part of a larger system that reaches beyond ourselves as individuals to our family, "
                "community and global systems.”",
                "In commercial insurance the larger system is concrete. Your family. The owner who personally "
                "guaranteed the loan. The people who get paid Friday if the claim is handled right. The account team "
                "your book feeds.",
                "Sounds like",
                ["“What’s another hundred grand going to change?”", "“I’m just trying to keep up.”"],
                "A revenue number is not a purpose. It is an ambition. You need both.",
                "“If you hit the number, then what? Who besides you is better off?”",
                "Dilts calls this level spiritual: vision and purpose, for whom and for what. We teach it as Purpose. "
                "Sounds-like lines are typical, not from Randy's notes.")

    # 18 — behavior is not capability
    s = d.content("Module 4  ·  The one people confuse", "Behavior is not capability",
                  source="Robert Dilts, Levels of Learning and Change",
                  notes=("This replaces 'can vs did'. Dilts' distinction is one act versus the inner map that adapts a "
                         "whole class of acts. One line to remember: behavior is the act, capability is the range. "
                         "Full quote: 'Behaviors without any inner map, plan or strategy to guide them… are like knee "
                         "jerk reactions, habits or rituals. At the level of capability we are able to select, alter "
                         "and adapt a class of behaviors to a wider set of external situations.' And from A Brief "
                         "History of Logical Levels: capability 'involves mastery over an entire class of behavior, "
                         "i.e., knowing how to do something within a variety of conditions.'"))
    for i, key in enumerate(("beh", "cap")):
        name, q, col = LEVELS[key]
        x = LM + i * (hw + 0.4)
        card(s, x, TOP, hw, 3.5)
        box(s, x, TOP, hw, 0.62, fill=col, radius=0.07)
        text(s, x + 0.3, TOP, hw - 0.6, 0.62, name.upper(), size=15, bold=True, color=WHITE, anchor="m", fit=False)
        body = ([{"t": "One act, in one situation.", "bold": True, "size": 20, "color": NAVY, "gap": 4},
                 {"t": "You can film it.", "color": MUTE, "gap": 16},
                 {"t": "**Piano:** pressing a key.", "gap": 8},
                 {"t": "**Producer:** reading the opening line."}] if key == "beh" else
                [{"t": "The map that produces the right act when the situation changes.", "bold": True, "size": 20,
                  "color": NAVY, "gap": 4},
                 {"t": "You can’t film it. You see it as range.", "color": MUTE, "gap": 16},
                 {"t": "**Piano:** playing music.", "gap": 8},
                 {"t": "**Producer:** hearing “we’re happy with our agent” and knowing where to go."}])
        text(s, x + 0.3, TOP + 0.8, hw - 0.6, 2.55, body, size=17, ls=1.15)
    box(s, LM, 5.45, CW, 1.37, fill=NAVY, radius=0.08)
    text(s, LM + 0.4, 5.45, CW - 0.8, 1.37,
         [{"t": "“Behaviors without any inner map, plan or strategy to guide them… are like knee jerk reactions, "
                "habits or rituals.”", "font": HEAD, "italic": True, "size": 19, "color": WHITE, "gap": 5},
          {"t": "Robert Dilts", "size": 11, "bold": True, "color": mix(GOLD, WHITE, 0.4)}], anchor="m", align="c")

    # 19 — four boxes
    s = d.content("Module 4  ·  Two questions", "Are they doing it? Do they have the map?",
                  source="Our tool, built on Dilts’ behavior / capability distinction",
                  notes=("The four boxes are ours. Randy's 5-Layer producer was in WITHHELD: could, didn't. More "
                         "training was the wrong fix. RITUAL is the box agencies miss, because the activity report "
                         "looks good. The word ritual is Dilts'."))
    four_boxes(s)

    # 20 — three tests
    s = d.content("Module 4  ·  How to tell", "Three tests for capability",
                  source="Coaching vs teaching: Dilts, From Coach to Awakener",
                  notes=("Coaching vs teaching, in Dilts' words. A coach 'observes a person's behavior and gives him or "
                         "her tips and guidance about how to improve in specific contexts and situations.' Teaching "
                         "'focuses on the acquisition of general cognitive abilities, rather than on particular "
                         "performances in specific situations.' A ride-along debrief is coaching. Explaining how an "
                         "incumbent relationship holds together is teaching. The Ritual producer needs the second and "
                         "usually gets the first."))
    tw = (CW - 0.6) / 3
    tests = [("1", "Change the situation", "Different buyer. Different objection. Different line of coverage.",
              "Capability holds. A memorized behavior collapses."),
             ("2", "Teach it back", "Can they explain to a new producer why it works?",
              "If they can only repeat the words, it is a script."),
             ("3", "The speed-limit test", "They can, and they don’t.",
              "Stop teaching. Ask what makes it not worth doing.")]
    for i, (num, ttl, a, b) in enumerate(tests):
        x = LM + i * (tw + 0.3)
        card(s, x, TOP, tw, 3.35)
        text(s, x + 0.3, TOP + 0.15, 1.0, 0.9, num, size=48, font=HEAD, color=GOLD, fit=False)
        text(s, x + 0.3, TOP + 1.1, tw - 0.6, 0.5, ttl, size=21, font=HEAD, color=NAVY, bold=True)
        text(s, x + 0.3, TOP + 1.68, tw - 0.6, 1.55, [{"t": a, "gap": 8}, {"t": b, "bold": True, "color": NAVY}], size=15.5, ls=1.16)
    box(s, LM, 5.3, CW, 1.52, fill=SOFT, radius=0.07)
    text(s, LM + 0.3, 5.36, CW - 0.6, 1.4,
         [{"t": "COACHING IS NOT TEACHING", "size": 10.5, "bold": True, "color": GOLD, "gap": 5},
          {"t": "A ride-along debrief is coaching: tips on one performance. Explaining how an incumbent relationship "
                "holds together, and where it is thin, is teaching. The Ritual producer needs the second and usually "
                "gets the first."}], size=15.5, anchor="m", ls=1.16)

    # 21 — hear the level
    s = d.content("Module 5  ·  Hear the level", "Each level has its own language",
                  source="Listening cues: Robert Dilts, Levels of Learning and Change",
                  notes=("Middle column is Dilts' own list of verbal cues. Right column: every line except the "
                         "Environment row is verbatim from Randy's field notes. The Environment line is a typical "
                         "example; Randy's bank has no environment lines yet."))
    hear = {
        "idn": ["“I am a…”   “I’m not a…”", "“Hey man, this is just not me. I’m more of a networker.”"],
        "bel": ["“if… then…”   “one should…”   “we have to…”", "“Cold call doesn’t work.”   “I don’t want to impose on my clients.”"],
        "cap": ["“know”   “how”   “am able”   “think”", "“I don’t know who they know.”   “This is complicated.”"],
        "beh": ["Specific actions: “do,” “act,” “say”", "“I was planning to make calls, but I got slammed.”"],
        "env": ["Observable details: places, times, things, people", "“It’s 1/1 renewals.” *(typical)*"],
    }
    level_table(s, LM, TOP - 0.08, CW, BOT - TOP + 0.08, keys5,
                [("Dilts: listen for", 0.4), ("From Randy’s field notes", 0.6)],
                {k: [{"t": v[0], "size": 15.5, "bold": True, "color": LEVELS[k][2]}, {"t": v[1], "font": HEAD, "italic": True, "size": 16}]
                 for k, v in hear.items()}, chip_sub=False)

    # 22 — I can't do that here
    s = d.content("Module 5  ·  Five words, five levels", "“I can’t do that here.”",
                  tag="A sentence NLP trainers use to teach Dilts’ levels",
                  notes=("Attribution: this sentence is a teaching device NLP trainers use with Dilts' levels. We did "
                         "not find it on Dilts' own pages, so do not credit it to him directly. Set-up: the sales "
                         "leader says, 'Ask your ten best clients for introductions this month.' Say the sentence "
                         "five times, leaning on a different word each time. Randy's field notes have the same "
                         "spread: 'I don't know who they know' (capability), 'I don't want to impose on my clients' "
                         "(belief), 'I'm just not comfortable asking' (identity)."))
    text(s, LM + 0.05, TOP - 0.1, CW, 0.5,
         [("The sales leader:  ", {"bold": True, "color": NAVY}),
          ("“Ask your ten best clients for introductions this month.”", {"italic": True, "font": HEAD})], size=17, anchor="m")
    words = ["I", "can’t", "do", "that", "here."]
    means = {"idn": "“Maybe the hunters can. I’m the relationship guy.”",
             "bel": "“You don’t ask clients for favors. It would cost me the relationship.”",
             "cap": "“I wouldn’t know how to bring it up, or what to say when they hesitate.”",
             "beh": "“I’ll ask for a testimonial. Not names.”",
             "env": "“Not this quarter. It’s renewal season and two of them have open claims.”"}
    ty = TOP + 0.5
    rh = (BOT - ty - 0.08 * 4) / 5
    for i, key in enumerate(keys5):
        col = LEVELS[key][2]
        yy = ty + i * (rh + 0.08)
        chip(s, LM, yy, 1.95, rh, key, size=13.5)
        card(s, LM + 2.03, yy, 3.9, rh)
        runs = []
        for j, wd in enumerate(words):
            on = j == i
            runs.append((wd + ("  " if j < 4 else ""), {"bold": on, "color": col if on else mix(MUTE, WHITE, 0.45),
                                                          "size": 25 if on else 19}))
        text(s, LM + 2.15, yy, 3.7, rh, [{"t": runs}], font=HEAD, anchor="m", align="c", fit=False)
        card(s, LM + 6.01, yy, CW - 6.01, rh)
        text(s, LM + 6.2, yy + 0.02, CW - 6.4, rh - 0.04, means[key], size=16, font=HEAD, italic=True, anchor="m")

    # 23 — masks
    s = d.content("Module 5  ·  Masks", "The first answer is usually lower than the real one",
                  source="Lines from Randy’s field notes",
                  notes=("People report the safest level. 'I got slammed' costs nothing to say. Both lines on this "
                         "slide are verbatim from Randy's notes, and Randy's notes already flagged them as possibly "
                         "masking a belief. Unmask by removing the stated obstacle and asking again. Keep removing "
                         "until the answer changes register: from logistics to 'should', or from 'should' to 'I'm not'."))
    masks = [("“I think I need to do more work on their account before I…”", "Sounds like process",
              "I haven’t earned the right to ask."),
             ("“I just want to send an email and tell them I’m gonna call before I call so they’re ready.”",
              "Sounds like method", "Calling uninvited is an intrusion.")]
    for i, (q, sounds, under) in enumerate(masks):
        yy = TOP + i * 1.72
        card(s, LM, yy, 6.6, 1.55, fill=SOFT, edge=SOFT)
        box(s, LM, yy, 0.07, 1.55, fill=MUTE)
        text(s, LM + 0.3, yy + 0.05, 6.1, 1.45, q, size=18, font=HEAD, italic=True, anchor="m", ls=1.15)
        text(s, LM + 6.75, yy, 1.15, 1.55, "→", size=30, color=GOLD, anchor="m", align="c", fit=False)
        card(s, LM + 7.95, yy, CW - 7.95, 1.55, edge=LEVELS["bel"][2])
        text(s, LM + 8.15, yy + 0.08, CW - 8.35, 1.4,
             [{"t": sounds.upper(), "size": 10, "bold": True, "color": MUTE, "gap": 3},
              {"t": "Underneath, a belief:", "size": 12.5, "color": LEVELS["bel"][2], "bold": True, "gap": 3},
              {"t": under, "size": 17, "font": HEAD, "color": NAVY}], anchor="m")
    box(s, LM, 5.27, CW, 1.55, fill=NAVY, radius=0.08)
    text(s, LM + 0.4, 5.33, CW - 0.8, 1.43,
         [{"t": "HOW TO UNMASK", "size": 10.5, "bold": True, "color": mix(GOLD, WHITE, 0.4), "gap": 5},
          {"t": "Take away the obstacle they named, and ask again.", "size": 19, "color": WHITE, "bold": True, "gap": 4},
          {"t": "“Suppose the account work were done. Would you ask on Thursday?”", "size": 17, "font": HEAD,
           "italic": True, "color": mix(NAVY, WHITE, 0.85)}], anchor="m")

    # 24 — tree
    s = d.content("Module 6  ·  Why the higher levels win", "One identity. A thousand situations.",
                  source="Robert Dilts, A Brief History of Logical Levels",
                  notes=("Dilts' rule: 'The function of each level is to synthesize, organize and direct the "
                         "interactions on the level below it. Changing something on an upper level would necessarily "
                         "radiate downward, precipitating change on the lower levels. Changing something on a lower "
                         "level could, but would not necessarily, affect the upper levels.'\n\nThe tree, in his "
                         "words: 'a single identity is shaped by, and reflected in, a particular group of beliefs and "
                         "values. Each belief and value, in turn, is related to a particular group of capabilities. "
                         "The capabilities relate to specific groupings of behaviors, and the behaviors ultimately "
                         "relate to particular clusters of environmental conditions.'\n\nThis is why Randy's one "
                         "question did what a month of 'use the 5-Layer' could not."))
    tx, tw_ = LM, 6.7
    rows_ = [("idn", 1, 2.3, 0.5, "One identity"), ("bel", 3, 1.35, 0.42, "A handful of beliefs"),
             ("cap", 6, 0.9, 0.36, "A dozen capabilities"), ("beh", 12, 0.44, 0.3, "A hundred behaviors"),
             ("env", 30, 0.14, 0.14, "A thousand situations")]
    ys = [TOP + 0.05, TOP + 1.1, TOP + 2.1, TOP + 3.05, TOP + 3.95]
    centers = []
    for (key, n, bw, bh_, lab), yy in zip(rows_, ys):
        step = tw_ / n
        row = [(tx + step * (j + 0.5), yy) for j in range(n)]
        centers.append((row, bh_))
    for li in range(len(centers) - 1):
        (parents, ph), (kids, _) = centers[li], centers[li + 1]
        per = len(kids) // len(parents)
        for pi, (px_, py_) in enumerate(parents):
            for kx, ky in kids[pi * per:(pi + 1) * per]:
                line(s, px_, py_ + ph, kx, ky, color=mix(MUTE, WHITE, 0.55), lw=0.75)
    for ((key, n, bw, bh_, lab), (row, _)) in zip(rows_, centers):
        col = LEVELS[key][2]
        for cx_, cy_ in row:
            box(s, cx_ - bw / 2, cy_, bw, bh_, fill=col, radius=min(0.07, bh_ / 2),
                shape=MSO_SHAPE.OVAL if key == "env" else None)
    for (key, n, bw, bh_, lab), yy in zip(rows_, ys):
        text(s, tx + tw_ + 0.1, yy - 0.06, 2.25, bh_ + 0.12, lab, size=13, bold=True, color=LEVELS[key][2], anchor="m", fit=False)
    text(s, tx, TOP + 4.3, tw_, 0.75,
         "Change one behavior and you have changed one behavior. Change one belief and everything hanging from it moves.",
         size=15.5, color=NAVY, bold=True, anchor="m", align="c")
    box(s, 9.95, TOP, 0.05, BOT - TOP, fill=GOLD)
    text(s, 10.2, TOP, W - LM - 10.2, BOT - TOP,
         [{"t": "DILTS’ RULE", "size": 10.5, "bold": True, "color": GOLD, "gap": 8},
          {"t": "“Changing something on an upper level would necessarily ‘radiate’ downward…", "font": HEAD,
           "italic": True, "gap": 10},
          {"t": "Changing something on a lower level could, but would not necessarily, affect the upper levels.”",
           "font": HEAD, "italic": True}], size=16, anchor="m", ls=1.22)

    # 25 — the rope
    s = d.content("Module 6  ·  Pushing from below", "You can put a body in a chair",
                  source="Robert Dilts, A Brief History of Logical Levels",
                  notes=("Dilts' second example from the same passage: it is 'much more expedient to teach a person to "
                         "spell by providing an effective strategy for spelling rather than to simply punish them "
                         "whenever they misspelled a word.' A producer made to sit in a call block he doesn't believe "
                         "in spends the hour planning how to get out of it."))
    box(s, LM, TOP, 6.1, BOT - TOP, fill=NAVY, radius=0.08)
    text(s, LM + 0.4, TOP + 0.3, 5.3, BOT - TOP - 0.6,
         [{"t": "“Tying someone up could stop that person from physically taking revenge, but could not keep him or "
                "her from continuing to plan revenge; in fact, it will often encourage it.”", "font": HEAD,
           "italic": True, "size": 22, "color": WHITE, "gap": 12},
          {"t": "Robert Dilts", "size": 12, "bold": True, "color": mix(GOLD, WHITE, 0.4)}], anchor="m", ls=1.22)
    rx = LM + 6.5
    rw = W - LM - rx
    label(s, rx, TOP, rw, "The agency’s ropes")
    ropes = ["The mandated call block", "The activity dashboard", "The contest", "The performance plan"]
    for i, r in enumerate(ropes):
        yy = TOP + 0.38 + i * 0.8
        card(s, rx, yy, rw, 0.68)
        box(s, rx, yy, 0.07, 0.68, fill=LEVELS["beh"][2])
        text(s, rx + 0.28, yy, rw - 0.4, 0.68, r, size=18, anchor="m", fit=False)
    text(s, rx, TOP + 3.7, rw, BOT - TOP - 3.7,
         [{"t": "Each can put a body in a chair.", "bold": True, "color": NAVY, "size": 19, "gap": 6},
          {"t": "None of them reaches the belief. And he spends the hour planning how to get out of it."}],
         size=16.5, anchor="m", ls=1.18)

    # the spell checker
    d.quote("Module 6  ·  Dilts’ spell checker", SPELL_CHECKER,
            "Robert Dilts, A Brief History of Logical Levels",
            kicker="A script fixes scripts. If the problem is a belief, you are running the spell checker on a "
                   "spreadsheet.",
            notes=("Dilts' computer analogy for the sizes of change. Data sitting in a computer is no change. "
                   "'Running a spell checking program on that data would be like Learning I. A spell check program "
                   "makes corrective changes in a particular set of data.' If the data is numbers, 'the user would "
                   "have to switch to a spread sheet or some type of accounting software. Getting out of the box of "
                   "one program and switching to another is like Learning II.' Sometimes you have to 'switch "
                   "computers altogether, or change operating systems. This would be like Learning III.'\n\nThe "
                   "agency version: another script for the producer who says cold call doesn't work. Nothing is "
                   "wrong with the spell checker. It is the wrong program for that data."), qsize=30)

    # five sizes of change
    s = d.content("Module 6  ·  Five sizes of change", "How big a change does this producer need?",
                  source="Dilts’ summary of Gregory Bateson’s levels of learning",
                  notes=("Dilts built his levels on Gregory Bateson's levels of learning, and summarizes them as "
                         "five sizes of change. The quotes are his. His figure places each one between two levels: "
                         "Learning I is 'adjustment or enrichment of behaviors due to refinement of internal "
                         "representation' (behavior and capability). Learning II is 'shifts in the overall "
                         "behavioral approach due to a reinterpretation of the context' (capability and beliefs). "
                         "Learning III is 'changes in an entire system of beliefs and values or a shift to another "
                         "system' (beliefs and identity). Learning IV is 'getting outside the system into the larger "
                         "system of systems.'\n\nRandy's 5-Layer question is a textbook Learning II: a "
                         "reinterpretation of the context. Nothing about the tool changed. What it meant changed. "
                         "The agency examples in the right-hand column are ours. Workbook page 4."))
    sizes_table(s)

    # question first, proof second
    s = d.content("Module 6  ·  The order that works", "Question first. Proof second. Then build down.",
                  source="Alignment: Robert Dilts, Logical Level Alignment",
                  notes=("The honest half of Dilts' rule: a lower-level change 'could, but would not necessarily' "
                         "travel up. One booked appointment can change a belief, but only if the belief is open to "
                         "it. Dilts' teacher had the evidence in front of her and discounted it. Randy's story ran in "
                         "this order: question, yes, then behavior. Then build down: Dilts' alignment process carries "
                         "the shift into every level. 'Notice how even the most insignificant seeming behaviors are "
                         "reflections and manifestations of all of the higher levels within you.'\n\nRule for this "
                         "course: find the highest level that is really stuck, shift it there, then build every "
                         "level beneath it."))
    steps = [("1", "Open it with a question", LEVELS["bel"][2],
              "Randy’s: “Would this help you be seen and heard…?” Wait for the yes.",
              "Evidence bounces off a closed belief. Dilts’ teacher spelled the word and still didn’t count it."),
             ("2", "Get the proof inside 48 hours", GOLD,
              "One 5-Layer sequence sent. One call returned.",
              "A lower-level change “could, but would not necessarily” travel up. It travels while the belief is open."),
             ("3", "Build every level under it", LEVELS["cap"][2],
              "The skill, the call block, the list, the door.",
              "A new belief with no call block under it is a nice conversation.")]
    for i, (num, ttl, col, a, b) in enumerate(steps):
        x = LM + i * (tw + 0.3)
        card(s, x, TOP, tw, BOT - TOP)
        box(s, x, TOP, tw, 0.1, fill=col)
        text(s, x + 0.3, TOP + 0.3, 1.0, 0.9, num, size=48, font=HEAD, color=col, fit=False)
        text(s, x + 0.3, TOP + 1.3, tw - 0.6, 0.95, ttl, size=22, font=HEAD, color=NAVY, bold=True, ls=1.05)
        text(s, x + 0.3, TOP + 2.35, tw - 0.6, 2.55, [{"t": a, "gap": 12}, {"t": b, "color": MUTE}], size=17, ls=1.2)

    # 27 — ego and soul
    s = d.content("Module 7  ·  Ambition and mission", "The two halves of a producer",
                  source="Robert Dilts, Success Factor Modeling",
                  notes=("Dilts: 'The ego is oriented toward survival, recognition and ambition. The soul is oriented "
                         "toward purpose, contribution and mission. Charisma, passion and presence emerge naturally "
                         "when these two forces are aligned.' Also: 'The bigger your vision, the more ambition you "
                         "need in order to reach it.'\n\nOur mapping to the 7 Steps: Step 1 Goals is where ambition "
                         "gets specific. Step 2 Differentiation is where mission gets specific. Step 1 without Step 2 "
                         "is all ambition; Step 2 without Step 1 is all mission.\n\nThe agency has both sides too: "
                         "the owners' concern with profitability is the ego; 'the value it provides for customers' "
                         "is the soul."))
    pairs = [("pur", "Ambition", "Vision"), ("idn", "Role", "Mission"), ("bel", "Permission", "Motivation"),
             ("cap", "Strategy", "Energy"), ("beh", "Reactions", "Actions"), ("env", "Constraints", "Opportunities")]
    tw2 = 6.9
    c1 = (tw2 - 1.95 - 0.16) / 2
    text(s, LM + 2.03, TOP - 0.06, c1, 0.34, "EGO SIDE", size=10.5, bold=True, color=MUTE, anchor="m", align="c", fit=False)
    text(s, LM + 2.11 + c1, TOP - 0.06, c1, 0.34, "SOUL SIDE", size=10.5, bold=True, color=GOLD, anchor="m", align="c", fit=False)
    rh = (BOT - TOP - 0.34 - 0.07 * 5) / 6
    for i, (key, ego, soul) in enumerate(pairs):
        yy = TOP + 0.3 + i * (rh + 0.07)
        chip(s, LM, yy, 1.95, rh, key, size=12.5)
        card(s, LM + 2.03, yy, c1, rh)
        text(s, LM + 2.03, yy, c1, rh, ego, size=17, anchor="m", align="c", color=INK, fit=False)
        card(s, LM + 2.11 + c1, yy, c1, rh, edge=mix(GOLD, WHITE, 0.4))
        text(s, LM + 2.11 + c1, yy, c1, rh, soul, size=17, anchor="m", align="c", color=NAVY, bold=True, fit=False)
    qx = LM + tw2 + 0.4
    box(s, qx, TOP, W - LM - qx, BOT - TOP, fill=NAVY, radius=0.08)
    text(s, qx + 0.35, TOP + 0.25, W - LM - qx - 0.7, BOT - TOP - 0.5,
         [{"t": "“Ego without soul creates ‘blind ambition.’", "font": HEAD, "italic": True, "size": 23, "color": WHITE, "gap": 12},
          {"t": "Soul without ego can lead to impotence and ‘burnout.’”", "font": HEAD, "italic": True, "size": 23,
           "color": WHITE, "gap": 14},
          {"t": "Robert Dilts", "size": 12, "bold": True, "color": mix(GOLD, WHITE, 0.4)}], anchor="m", ls=1.2)

    # 28 — three producers
    s = d.content("Module 7  ·  Three producers every agency has", "All ambition. All mission. Both.",
                  tag="Composite types",
                  notes=("Composite types, not real people. Close the module with the two questions and give the room "
                         "thirty seconds of silence to write."))
    trio = [("All ambition", MUTE, "Knows his number to the dollar. Prospects can feel that they are a commission.",
             "Plateaus the year the lifestyle is covered. Nothing else was ever pulling."),
            ("All mission", LEVELS["bel"][2], "“I just love taking care of my clients.” Never asks for an introduction. "
             "Answers email at 9 p.m.", "The book is flat, and she is tired."),
            ("Both", GOLD, "Wants the seven-figure book.",
             "And can name the kind of business owner who is worse off this year because she hasn’t called yet.")]
    for i, (ttl, col, a, b) in enumerate(trio):
        x = LM + i * (tw + 0.3)
        card(s, x, TOP, tw, 3.2)
        box(s, x, TOP, tw, 0.1, fill=col)
        text(s, x + 0.3, TOP + 0.3, tw - 0.6, 0.55, ttl, size=24, font=HEAD, color=col if col != MUTE else NAVY, bold=True, fit=False)
        text(s, x + 0.3, TOP + 0.95, tw - 0.6, 2.15, [{"t": a, "gap": 9}, {"t": b, "bold": True, "color": NAVY}], size=15.5, ls=1.18)
    box(s, LM, 5.12, CW, 1.7, fill=NAVY, radius=0.08)
    text(s, LM + 0.4, 5.2, CW - 0.8, 1.55,
         [{"t": "TWO QUESTIONS", "size": 10.5, "bold": True, "color": mix(GOLD, WHITE, 0.4), "gap": 6},
          {"t": "What’s your number, and what is it for?", "font": HEAD, "size": 22, "color": WHITE, "gap": 5},
          {"t": "Who is worse off this year because you didn’t call them?", "font": HEAD, "size": 22, "color": WHITE}],
         anchor="m")

    # 29 — Part B
    d.section("Part B", "Diagnose and lead",
              "Six producers and three leaders you already know. A five-minute self-diagnostic. "
              "Then the six kinds of help a leader can give, one for each level.",
              notes="Part B is about 55 minutes. Modules 8–11 in the outline. Pick three or four cases to run live.")

    # 30–35 cases
    case_slide(d, 1, "The Renewal Farmer",
               "Sixteen years in. Book around $850K, flat for four years. Clients love him.",
               "No new business to speak of.", "A new CRM. An activity standard. A new-business bonus.",
               ["“I’ve got 140 accounts to take care of.”", "“My clients expect me to pick up the phone.”"],
               "What he says", ["env", "beh"], "idn",
               "He is “the guy who takes care of his clients.” Every level under that is in order, and lined up "
               "around keeping what he has. Prospecting takes time from the thing that makes him who he is.",
               "Don’t attack it. Raise it. Taking care of your best 25 means a written service plan, not a fast "
               "callback. Taking care of 140 means nobody gets your best. Then build down to the calendar.",
               "Two lists: the accounts that are his, the accounts that go to the team. One written service plan.",
               "Run it as a vote: read the left side, ask the room for the level, then reveal. Why the fixes failed: "
               "the activity standard was Dilts' rope; he complied for a month. The stack is perfectly aligned, "
               "around the wrong thing. Build down: belief (my best clients stay for what I do before they call), "
               "capability (written plan, introduction ask), behavior (plans for top ten, small accounts to the "
               "service team), environment (the calendar that results). Asset: Step 7, written service plans.")
    case_slide(d, 2, "The Script Reader",
               "Second year, on validation. Works hard.",
               "Sixty dials a week. One appointment a month.", "“Great activity. Keep going.” Then more dials.",
               ["“I’m doing everything you told me.”", "“They all say they’re happy with their agent.”"],
               "What he says", ["env"], "cap",
               "Behavior without a map. Dilts’ word for it is ritual. He can press the key. The first time a prospect "
               "leaves the script, he has nowhere to go.",
               "Teach before you coach. Why an incumbent relationship holds, and where it is thin. Then BSAS drilled "
               "against five different stalls, not one.",
               "Five recorded role-plays, five different stalls.",
               "The test: role-play with a different title and a different stall. It collapses. If this is missed: "
               "Dilts notes that activity at one level influences the level above it. Six more months and it becomes "
               "a belief ('cold call doesn't work'), then an identity ('I'm not cut out for this'). Unfixed lower "
               "levels climb.")
    case_slide(d, 3, "The Quoter",
               "Six years in. The busiest person in the office.",
               "A pipeline full of quotes. Closes about one in six.", "More markets. Faster turnaround. More quotes.",
               ["“At the end of the day they buy on price.”", "“The incumbent matched us.”"],
               "What she says", ["env", "cap"], "bel",
               "She believes buyers buy on price. So she runs a price process, gets treated as a price check, and "
               "reads every loss as proof.",
               "Ask: “The last three times the incumbent matched your number and kept the account, what did the buyer "
               "actually choose?” Then pre-call strategy and the Wedge Sales Call.",
               "One account pulled out of the quote queue and into pre-call strategy.",
               "Dilts: 'Values and beliefs determine how events are given meaning.' The answer to the question: they "
               "paid the same price and chose not to change. Price was not the decision. Build down: Step 5 pre-call "
               "strategy, Step 6 the Wedge Sales Call. Randy's line for Step 6: stop quoting, start winning.")
    case_slide(d, 4, "The Networker",
               "Good with people. Known around town. Won’t prospect.",
               "No outbound. Pipeline is whoever walks in.", "A BSAS script. A mandatory Tuesday call block.",
               ["“Hey man, this is just not me. I’m more of a networker.”"],
               "What he says  ·  Randy’s field notes", ["beh", "cap"], "idn",
               "“I am.” A script is a capability fix. A call block is a behavior fix. He sat in the block for three "
               "weeks. Then it quietly died.",
               "Don’t argue with “networker.” Ask what a networker is for: being known. 200 prospects who “don’t know "
               "you from Adam” is not networking yet. The 5-Layer is how they learn who you are and what you stand for.",
               "A 5-Layer sequence to the twenty names he would most like to know.",
               "The quote is verbatim from Randy's field notes (Step 3). The situation around it is a composite. The "
               "bridge from 'networker' to the 5-Layer is a suggested move built from Randy's own 5-Layer language; "
               "Randy to confirm it rings true in his voice.",
               tag="Randy’s line  ·  composite situation")

    # 34 — the one who won't ask (custom)
    s = d.content("Case file 5", "The One Who Won’t Ask", tag="Randy’s lines  ·  composite situation",
                  notes=("All four lines are verbatim from Randy's field notes on warm introductions (Step 4). One "
                         "producer can say all four in the same conversation. Sort by testing the lowest first because "
                         "it is cheap: build the who-they-know map together in fifteen minutes. If the ask still "
                         "doesn't happen, capability was a mask. The mentor move uses Dilts' phrase 'validating his "
                         "or her positive intentions.'" + _size_note("Case file", 5)))
    four_lines(s)

    case_slide(d, 6, "The Coasting Top Producer",
               "Fifty-two. A $1.7M book. Hits the number without trying.",
               "No meaningful new account in two years.", "A bigger goal. A new comp tier. A leaderboard.",
               ["“I’ve done this for 25 years.”", "“What’s another hundred grand going to change?”"],
               "What he says", ["beh"], "pur",
               "The ambition has been met, and there is no “for whom, for what” beyond it. More money and more rank "
               "is the wrong level.",
               "Widen the system he is part of. The young producers who could learn from him. His clients’ next "
               "generation. The agency after him.",
               "He takes one young producer on his next two first calls.",
               "Dilts: 'Ego without soul creates blind ambition.' When the ambition is satisfied, nothing is left "
               "pulling. Dilts' role for this level is the awakener, who 'puts other people in touch with their own "
               "missions and visions by being in full contact with his or her own.'")

    # 36 — self-diagnostic
    s = d.content("Module 9  ·  Workbook", "The five-minute self-diagnostic",
                  source="Our tool. A conversation starter, not a validated test",
                  notes=("Workbook pages 8–10. One stuck outcome at a time. Score 24 statements 0, 1 or 2. Total each "
                         "level. Lowest level is the first suspect. If two tie, test the lower one first because it "
                         "is cheap to rule out; if the stall survives that fix, the higher one is real. Say plainly: "
                         "this is a structured way to hear yourself, not a psychometric instrument."))
    lw = 8.1
    label(s, LM, TOP - 0.06, lw, "One sample statement per level (four each in the workbook)", color=MUTE)
    rh = (BOT - TOP - 0.3 - 0.08 * 5) / 6
    sample_idx = {"pur": 0, "idn": 2, "bel": 1, "cap": 0, "beh": 0, "env": 0}
    for i, key in enumerate(TOP_DOWN):
        yy = TOP + 0.3 + i * (rh + 0.08)
        chip(s, LM, yy, 1.75, rh, key, size=11.5)
        card(s, LM + 1.83, yy, lw - 1.83 - 1.35, rh)
        text(s, LM + 1.98, yy + 0.02, lw - 1.83 - 1.65, rh - 0.04, DIAGNOSTIC[key][sample_idx[key]].replace("'", "’"),
             size=13.5, anchor="m", ls=1.08)
        for j in range(3):
            bx = LM + lw - 1.25 + j * 0.42
            box(s, bx, yy + (rh - 0.34) / 2, 0.34, 0.34, fill=WHITE, line=MUTE, radius=0.05)
            text(s, bx, yy + (rh - 0.34) / 2, 0.34, 0.34, str(j), size=11, color=MUTE, anchor="m", align="c", fit=False)
    rx = LM + lw + 0.4
    rw = W - LM - rx
    box(s, rx, TOP, rw, BOT - TOP, fill=NAVY, radius=0.08)
    text(s, rx + 0.3, TOP + 0.2, rw - 0.6, BOT - TOP - 0.4,
         [{"t": "HOW IT WORKS", "size": 10.5, "bold": True, "color": mix(GOLD, WHITE, 0.4), "gap": 8},
          {"t": "**1.**  Name one thing you are not doing.", "gap": 8},
          {"t": "**2.**  Score 24 statements: 2 true, 1 sometimes, 0 not true.", "gap": 8},
          {"t": "**3.**  Total each level. The lowest is your first suspect.", "gap": 8},
          {"t": "**4.**  Confirm it with one question.", "gap": 8},
          {"t": "**5.**  Name the wrong fix you’ve been using. Pick the right help.", "gap": 0}],
         size=15.5, color=WHITE, anchor="m", ls=1.18)

    # 37 — confirm
    s = d.content("Module 9  ·  Confirm the level", "One question for each level",
                  notes=("These are the same tests that sit on each level slide. If two levels tie, test the lower "
                         "one first. If the stall survives that fix, the higher level is the real one."))
    level_table(s, LM, TOP, CW, BOT - TOP, TOP_DOWN, [("", 1.0)],
                {k: [{"t": "“" + CONFIRM[k].replace("'", "’") + "”", "font": HEAD, "italic": True, "size": 18}] for k in TOP_DOWN},
                head_h=0, chip_w=2.6)

    # 38 — six kinds of help
    s = d.content("Module 10  ·  Leading at every level", "Six kinds of help, one for each level",
                  source="Robert Dilts, From Coach to Awakener",
                  notes=("Dilts: leaders are people 'committed to creating a world to which people want to belong.' "
                         "Behavior is 'influencing people's actions', capability is 'influencing people's minds', "
                         "beliefs and values is 'influencing people's hearts.' The wrong-role mistakes: coaching "
                         "(tips) someone who needs a sponsor; sponsoring (encouragement) someone who needs a teacher; "
                         "guiding (clearing the calendar) for someone whose belief will fill it right back up."))
    level_table(s, LM, TOP - 0.08, CW, BOT - TOP + 0.08, TOP_DOWN,
                [("Role", 0.16), ("In Dilts’ words", 0.42), ("In an agency", 0.42)],
                {k: [{"t": SUPPORT[k][0], "font": HEAD, "bold": True, "size": 17, "color": LEVELS[k][2]},
                     {"t": SUPPORT_SHORT[k][0], "size": 14, "font": HEAD, "italic": True},
                     {"t": SUPPORT_SHORT[k][1], "size": 14}] for k in TOP_DOWN},
                chip_w=1.75, chip_sub=False)

    # 39 — six questions
    s = d.content("Module 10  ·  The ten-minute one-on-one", "Six questions. Stop when the answer changes register.",
                  notes=("Ask from the bottom up. You are listening for the register to change: from logistics, to "
                         "'I don't know how', to 'should' and 'doesn't work', to 'I'm not'. Write down the level "
                         "before you prescribe anything."))
    level_table(s, LM, TOP, CW, BOT - TOP, BOTTOM_UP, [("", 1.0)],
                {k: [{"t": "“" + ONE_ON_ONE[k].replace("'", "’") + "”", "font": HEAD, "italic": True, "size": 17.5}] for k in BOTTOM_UP},
                head_h=0, chip_w=2.6,
                chip_labels={k: f"{i + 1}.  {LEVELS[k][0]}" for i, k in enumerate(BOTTOM_UP)})

    # 40 — producing principal
    case_slide(d, 1, "The Producing Principal",
               "The owner. Still the top producer. The sales meeting is his war stories.",
               "His producers stay small.", "Hired a sales coach. Bought a CRM. Set producer goals.",
               ["“It’s faster if I do it myself.”", "“I’m a salesman, not a manager.”"],
               "What he says", ["beh", "cap"], "idn",
               "His identity, not theirs. Dilts: “A person in the formal role of a leader may or may not possess "
               "leadership skills and be capable of leading.”",
               "His identity before their behavior. From the best producer in the building to the reason there are "
               "five of them. Then down: weekly one-on-ones, joint calls where he does not take over, his own small "
               "accounts handed off.",
               "One joint call this week where he says nothing for the first ten minutes.",
               "'Looks like' refers to how he reads his producers: a behavior or skill problem in them. The stuck "
               "level is his own identity. Dilts separates leader (a role), leadership (skill and influence) and "
               "leading (the result).",
               kind="Leader case", is_label="WHAT IT IS:  HIS OWN IDENTITY")

    # 41 — scoreboard manager
    s = d.content("Leader case 2", "The Scoreboard Manager", tag="Composite case",
                  source="Robert Dilts, The New Leadership Paradigm (macro questions after Nicholls)",
                  notes=("Dilts on micro leadership: it addresses environment, behavior and capability. Macro "
                         "leadership addresses beliefs, values and role identity. Meta leadership addresses identity "
                         "and spirit. 'Much of the focus of leadership has traditionally been on the level of "
                         "behavior.' 'Simply prescribing behaviors does not insure that tasks will be accomplished "
                         "and goals reached.' The five questions are quoted by Dilts from Nicholls (1988)."))
    lw = 5.3
    label(s, LM, TOP - 0.04, lw, "Monday, 8:00", color=MUTE)
    text(s, LM, TOP + 0.24, lw, 1.3,
         "Pipeline on the screen. “You need to get your activity up.” Meeting over. Same sentence next Monday.",
         size=16.5, ls=1.18)
    label(s, LM, TOP + 1.62, lw, "Where he leads")
    lv = [("Meta", ["idn", "pur"], False), ("Macro", ["bel", "idn"], False), ("Micro", ["env", "beh", "cap"], True)]
    for i, (nm, ks, on) in enumerate(lv):
        yy = TOP + 1.95 + i * 0.72
        card(s, LM, yy, lw, 0.62, fill=NAVY if on else WHITE, edge=NAVY if on else RULE)
        text(s, LM + 0.2, yy, 1.1, 0.62, nm, size=17, font=HEAD, bold=True, color=WHITE if on else MUTE, anchor="m", fit=False)
        text(s, LM + 1.3, yy, lw - 1.45, 0.62, "  ·  ".join(LEVELS[k][0] for k in ks), size=13,
             color=mix(NAVY, WHITE, 0.8) if on else MUTE, anchor="m", fit=False)
    text(s, LM, TOP + 4.15, lw, BOT - TOP - 4.15,
         "Producers stuck at behavior improve. The others don’t move.", size=15, color=NAVY, bold=True, anchor="m")
    rx = LM + lw + 0.4
    rw = W - LM - rx
    box(s, rx, TOP, rw, BOT - TOP, fill=NAVY, radius=0.08)
    text(s, rx + 0.35, TOP + 0.2, rw - 0.7, BOT - TOP - 0.4,
         [{"t": "WHAT EVERY PRODUCER IS SILENTLY ASKING", "size": 10.5, "bold": True, "color": mix(GOLD, WHITE, 0.4), "gap": 9},
          {"t": "What is this organization all about?", "gap": 6}, {"t": "Where do I fit in?", "gap": 6},
          {"t": "How am I valued and judged?", "gap": 6}, {"t": "What is expected of me?", "gap": 6},
          {"t": "Why should I commit myself?", "gap": 12},
          {"t": "Keep the scoreboard. Add one question a week, per producer, from a level above behavior.",
           "font": BODY, "size": 14.5, "italic": False, "color": mix(NAVY, WHITE, 0.82)}],
         size=20, font=HEAD, italic=True, color=WHITE, anchor="m", ls=1.15)

    # 42 — kickoff speech / agency stack
    s = d.content("Leader case 3", "“We’re becoming a sales organization.” By March, nothing has changed.",
                  tag="Composite case", source="Organizational levels: Robert Dilts",
                  notes=("An announced identity is not a changed identity. You know an upper level has really "
                         "changed when the lower levels start rearranging themselves. Dilts applies the levels to "
                         "organizations: behaviors are procedures; capabilities are 'the infrastructures available to "
                         "support communication, innovation, planning and decision making.' The move: walk it down "
                         "one level at a time, and say out loud what the agency will stop doing."
                         + _size_note("Leader case", 3)))
    agency = {
        "pur": ["“Take care of our clients.”", "A reason growth matters to someone besides the owners."],
        "idn": ["“We’re a service agency.”", "Said and believed by the people who are not producers."],
        "bel": ["Praised: retention, responsiveness, no complaints.", "New business praised in the same breath."],
        "cap": ["Strong service procedures.", "Pre-call strategy sessions. A way to hand off service. A prospect database."],
        "beh": ["Renewals worked. Certificates issued.", "Call blocks kept. First calls run. Introductions asked for."],
        "env": ["Producers sit with their service work.", "Calendars and desks that make selling possible."],
    }
    level_table(s, LM, TOP - 0.08, CW, BOT - TOP + 0.08, TOP_DOWN,
                [("The agency today", 0.42), ("What “sales organization” would require", 0.58)],
                {k: [{"t": v[0], "size": 14.5, "color": MUTE}, {"t": v[1], "size": 14.5, "color": NAVY, "bold": True}]
                 for k, v in agency.items()}, chip_w=1.85, chip_sub=False)

    # 43 — alignment walk
    s = d.content("Module 11  ·  Align", "Fill it in from the bottom. Read it from the top.",
                  source="Prompts: Robert Dilts, Logical Level Alignment", tag="Example. Replace with your own",
                  notes=("Adapted from Dilts' Level Alignment worksheet. His prompts in full: 'When and where do I "
                         "want to act in a more aligned manner?' 'What will I do?' 'How will I carry out those "
                         "behaviors?' 'Why? What values are important to me? What beliefs guide me?' 'Who am I? What "
                         "kind of person am I being called to be or become?' 'Who else am I serving? What is the "
                         "vision I am pursuing or representing?' The right-hand column is an example to replace."))
    walk = {
        "pur": ["Who else am I serving?", "My family’s freedom. Owners and their people, better protected because I showed up."],
        "idn": ["Who am I being called to become?", "A producer building a seven-figure book of clients who would fight to keep me."],
        "bel": ["Why? What do I value and believe?", "Owners deserve to know what they are not getting. Being known is how I earn the call."],
        "cap": ["How will I carry it out?", "Hear “we’re happy” and open a conversation about what isn’t getting done."],
        "beh": ["What will I do?", "Run the 5-Layer sequence and make the follow-up calls."],
        "env": ["When and where?", "Tuesday and Thursday, 8:00–9:30. Door closed. Forty names loaded Monday night."],
    }
    level_table(s, LM, TOP - 0.08, CW, BOT - TOP + 0.08, TOP_DOWN,
                [("Dilts’ prompt", 0.32), ("A producer’s answer", 0.68)],
                {k: [{"t": v[0], "size": 14.5, "bold": True, "color": LEVELS[k][2]}, {"t": v[1], "size": 15, "font": HEAD}]
                 for k, v in walk.items()}, chip_w=1.85, chip_sub=False)

    # 44 — close
    s = d.slide(bg=NAVY, notes=(
        "Homework for producers: the self-diagnostic on one stuck outcome, the alignment walk for it, one 48-hour "
        "proof. For leaders: run the six questions with one producer this week, and write down the level before "
        "you prescribe anything."))
    text(s, LM, 0.6, CW, 0.3, "CLOSE", size=11, bold=True, color=GOLD, fit=False)
    text(s, LM, 0.95, CW, 0.9, "See the level. Hear the level. Help at the level.", size=38, font=HEAD, color=WHITE, anchor="m")
    cols3 = [("See", "A producer who isn’t doing it has one of six problems, not one."),
             ("Hear", "The words tell you which. The first answer is usually lower than the real one."),
             ("Help", "Guide, coach, teach, mentor, sponsor or awaken. Then build every level underneath.")]
    for i, (ttl, body) in enumerate(cols3):
        x = LM + i * (tw + 0.3)
        box(s, x, 2.25, tw, 1.95, fill=mix(NAVY, WHITE, 0.08), line=mix(NAVY, WHITE, 0.25), radius=0.08)
        text(s, x + 0.3, 2.4, tw - 0.6, 0.55, ttl, size=26, font=HEAD, color=mix(GOLD, WHITE, 0.35), bold=True, fit=False)
        text(s, x + 0.3, 3.0, tw - 0.6, 1.1, body, size=15.5, color=mix(NAVY, WHITE, 0.88), ls=1.18)
    box(s, LM, 4.55, CW, 2.1, fill=WHITE, radius=0.08)
    text(s, LM + 0.4, 4.7, 5.7, 1.8,
         [{"t": "PRODUCERS, THIS WEEK", "size": 10.5, "bold": True, "color": GOLD, "gap": 6},
          {"t": "Run the self-diagnostic on one thing you are not doing.", "bullet": True, "gap": 4},
          {"t": "Do the alignment walk for it.", "bullet": True, "gap": 4},
          {"t": "One proof inside 48 hours.", "bullet": True}], size=15.5, anchor="m")
    text(s, LM + 6.4, 4.7, 5.4, 1.8,
         [{"t": "LEADERS, THIS WEEK", "size": 10.5, "bold": True, "color": GOLD, "gap": 6},
          {"t": "Ask the six questions with one producer.", "bullet": True, "gap": 4},
          {"t": "Write down the level before you prescribe anything.", "bullet": True, "gap": 4},
          {"t": "Give the kind of help that level needs.", "bullet": True}], size=15.5, anchor="m")
    d.footer(s, dark=True)

    # 45 — sources
    s = d.content("Sources", "Where the Dilts material comes from",
                  notes=("Every Dilts quote in this deck was checked against these pages on Dec 6 and 7, 2026. Ours, not "
                         "Dilts': 'Correct low, recognize high'; the four boxes; the 24-statement self-diagnostic; "
                         "all agency examples. 'I can't do that here' is a trainer's device, not a Dilts quote. Cases "
                         "marked Composite are teaching composites and should be replaced with real ones."))
    srcs = [("A Brief History of Logical Levels", "nlpu.com/Articles/LevelsSummary.htm",
             "His explanation of each level, sizes of change, the tree, the rope"),
            ("Levels of Learning and Change (NLPU 100 booklet)", "nlpu.com",
             "The rule, the piano, the speed limit, the spelling test, listening cues"),
            ("Logical Level Alignment", "nlpu.com/Articles/LevelsAlignment.htm", "The alignment walk"),
            ("From Coach to Awakener", "nlpu.com (reprint)", "Six kinds of help"),
            ("The New Leadership Paradigm", "nlpu.com/Articles/article8.htm", "Micro, macro and meta leadership"),
            ("Success Factor Modeling", "diltsstrategygroup.com/DSG/SFM.html", "Ambition and mission"),
            ("Beliefs: Pathways to Health & Well-Being (Dilts, Hallbom, Smith)", "Crown House",
             "The teacher who “couldn’t spell”; the two smokers")]
    rh = (BOT - TOP - 0.62 - 0.06 * 6) / 7
    for i, (ttl, where, what) in enumerate(srcs):
        yy = TOP + i * (rh + 0.06)
        card(s, LM, yy, CW, rh)
        text(s, LM + 0.2, yy, 5.6, rh, [("Robert Dilts, ", {"color": MUTE}), (ttl, {"bold": True, "color": NAVY})], size=13, anchor="m")
        text(s, LM + 5.9, yy, 3.0, rh, where, size=11.5, color=MUTE, anchor="m")
        text(s, LM + 9.0, yy, CW - 9.2, rh, what, size=12, anchor="m")
    text(s, LM + 0.05, BOT - 0.55, CW, 0.55,
         "Ours, not Dilts’: “Correct low, recognize high,” the four boxes, the self-diagnostic, and every agency example. "
         "Cases marked Composite are teaching composites, not real people.", size=11.5, color=MUTE, anchor="m")

    for p in paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        d.save(p)
        print("wrote", p, d.n, "slides")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    default = [os.path.join(os.path.dirname(here), "Logical-Levels-Mini-Course.pptx")]
    build(sys.argv[1:] or default)
