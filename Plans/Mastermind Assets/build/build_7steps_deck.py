#!/usr/bin/env python3
"""Builds 7-Steps-Stop-Fixing-the-Wrong-Problem.pptx, the applied Mastermind session.

Same model, look and diagnostic as the Logical Levels mini-course (build_deck.py).
Run-of-show: Plans/Monday Mastermind — Dilts Stuck Diagnostic.md
Usage: python3 build_7steps_deck.py [output.pptx ...]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_deck import BOT, CW, HEAD, LM, TOP, W, Deck, box, card, chip, four_boxes, four_lines, level_table, text
from ll_common import (CONFIRM, EXPLAIN, GOLD, INK, LEVELS, MUTE, NAVY, PROOFS, QUICK_REF, RULE, SOFT,
                       SPELL_CHECKER, STEPS, TOP_DOWN, WHITE, mix)

FOOT = "7 Steps  ·  Stop Fixing the Wrong Problem  ·  The Wedge Group"


def q(s_):
    return {"t": s_, "font": HEAD, "italic": True}


def build(paths):
    d = Deck(footer_text=FOOT)
    tw = (CW - 0.6) / 3

    # 1 — title
    s = d.slide(bg=NAVY, notes=(
        "This is the applied session. It uses the same six levels, the same rule and the same self-diagnostic "
        "as the Logical Levels mini-course, pointed at one question: which of the 7 Steps is stuck, and at "
        "which level?\n\nIt runs on its own in about 50 minutes, or as the third session after Parts A and B "
        "of the course. If the room has had the course, move quickly through slides 5 to 10."))
    text(s, LM, 1.15, 7.2, 0.35, "7 STEPS TO 7 FIGURES", size=14, bold=True, color=GOLD, fit=False)
    text(s, LM, 1.6, 7.3, 2.6, "Stop Fixing the Wrong Problem", size=58, font=HEAD, color=WHITE, ls=1.02)
    box(s, LM + 0.05, 4.3, 0.9, 0.05, fill=GOLD)
    text(s, LM, 4.5, 6.9, 1.2, "Which Step is stuck, and at which level", size=21, color=mix(NAVY, WHITE, 0.8), ls=1.2)
    text(s, LM, 6.25, 7.0, 0.6, [{"t": "Randy Schwantz  ·  The Wedge Group", "size": 14, "bold": True, "color": WHITE, "gap": 3},
                                  {"t": "Monday Mastermind  ·  Built on Robert Dilts’ Neuro-Logical Levels", "size": 12,
                                   "color": mix(NAVY, WHITE, 0.6)}], fit=False)
    sx, sw, sy, bh, g = 8.55, 4.15, 1.2, 0.78, 0.12
    for i, key in enumerate(TOP_DOWN):
        name, qu, col = LEVELS[key]
        yy = sy + i * (bh + g)
        box(s, sx, yy, sw, bh, fill=col, radius=0.08)
        text(s, sx + 0.25, yy, 2.4, bh, name, size=17, bold=True, color=WHITE, anchor="m", fit=False)
        text(s, sx + 2.0, yy, sw - 2.2, bh, qu, size=13, color=mix(col, WHITE, 0.85), anchor="m", align="r", fit=False)

    # 2 — hook: Randy's 5-Layer story
    s = d.content("The hook", "A Step 3 tool. A belief problem.", source="Randy Schwantz, 5-Layer story",
                  notes=(
        "Your story, in your words. The 5-Layer Voicemail & Email stacks problems one on top of the other to "
        "position you as a problem solver, so when they have a problem, they think of you. Without it you have "
        "200 cold prospects in your database who don't know you from Adam. We were stuck with this producer at "
        "the behavior level: use the 5-Layer.\n\nThen read the question on the right slowly. It is word for word "
        "from your notes. They said yes. That was the belief change.\n\nLand it: we had the right Step and the "
        "right tool. We were coaching the wrong level."))
    lw = 5.7
    card(s, LM, TOP, lw, 3.85)
    box(s, LM, TOP, lw, 0.5, fill=LEVELS["beh"][2], radius=0.07)
    text(s, LM + 0.25, TOP, lw - 0.5, 0.5, "WHERE WE WERE COACHING: BEHAVIOR", size=12, bold=True, color=WHITE, anchor="m", fit=False)
    text(s, LM + 0.3, TOP + 0.65, lw - 0.6, 3.1,
         ["A producer with 200 cold prospects in the database who “don’t know you from Adam.”",
          "The 5-Layer Voicemail & Email is already in Bignition.",
          {"t": "The coaching: “Use the 5-Layer.”", "font": HEAD, "italic": True, "size": 21, "gap": 10},
          "It doesn’t happen."], size=18, gap=10, ls=1.15, anchor="m")
    rx = LM + lw + 0.4
    rw = W - LM - rx
    col = LEVELS["bel"][2]
    box(s, rx, TOP, rw, 3.85, fill=col, radius=0.08)
    text(s, rx + 0.3, TOP + 0.15, rw - 0.6, 0.4, "WHERE IT WAS STUCK: BELIEF", size=12, bold=True, color=mix(col, WHITE, 0.8), fit=False)
    text(s, rx + 0.3, TOP + 0.6, rw - 0.6, 2.4,
         "“Would this help you be seen and heard, and increase the likelihood someone will email you back or take "
         "your call, because they now know who you are and what you stand for?”",
         size=20, font=HEAD, italic=True, color=WHITE, anchor="m", ls=1.18)
    text(s, rx + 0.3, TOP + 3.05, rw - 0.6, 0.7, "They said yes. That was the belief change.", size=17, bold=True,
         color=WHITE, anchor="m")
    box(s, LM, 5.8, CW, 1.0, fill=NAVY, radius=0.08)
    text(s, LM + 0.3, 5.8, CW - 0.6, 1.0,
         [("The Step was right. The tool was right.  ", {"bold": True, "color": WHITE}),
          ("The level was wrong.", {"color": mix(GOLD, WHITE, 0.45), "bold": True})],
         size=24, font=HEAD, anchor="m", align="c")

    # 3 — how this fits
    s = d.content("How this fits", "Two layers. One system.",
                  notes=("The 7 Steps are not changing. They are the operating system. The levels sit on top and "
                         "answer one question the Steps cannot: when a producer knows the Step and still isn't "
                         "doing it, why? Bignition is where the proof shows up."))
    parts = [("7 Steps to 7 Figures", NAVY, "WHAT to do", "The actions that build a million-dollar book."),
             ("Logical Levels", LEVELS["bel"][2], "WHY a Step is stuck", "Six levels. A stuck Step is stuck at one of them."),
             ("Bignition", GOLD, "WHERE the proof shows up", "The call block kept, the plan written, the introduction asked for.")]
    for i, (ttl, colr, big, body) in enumerate(parts):
        x = LM + i * (tw + 0.3)
        card(s, x, TOP, tw, 3.75)
        box(s, x, TOP, tw, 0.1, fill=colr)
        text(s, x + 0.3, TOP + 0.35, tw - 0.6, 0.5, ttl.upper(), size=12, bold=True, color=colr, fit=False)
        text(s, x + 0.3, TOP + 0.85, tw - 0.6, 1.3, big, size=30, font=HEAD, color=NAVY, ls=1.05)
        text(s, x + 0.3, TOP + 2.25, tw - 0.6, 1.4, body, size=18, ls=1.2)
    box(s, LM, 5.72, CW, 1.1, fill=NAVY, radius=0.08)
    text(s, LM + 0.3, 5.72, CW - 0.6, 1.1,
         [("The Steps don’t change.  ", {"bold": True, "color": WHITE}),
          ("The levels explain why a Step you already know isn’t happening.", {"color": mix(GOLD, WHITE, 0.45), "bold": True})],
         size=22, font=HEAD, anchor="m", align="c")

    # 4 — the 7 Steps
    s = d.content("The operating system", "7 Steps to 7 Figures",
                  notes=("Quick pass. Everyone in the room knows these. Ask each person to pick the one Step they "
                         "know they should be doing and are not. That Step is their thread for the session. Today's "
                         "live examples come from Steps 1, 3 and 4, where the language bank is deepest."))
    g = 0.07
    rh = (5.72 - TOP - g * 6) / 7
    for i, (num, name, short, what) in enumerate(STEPS):
        yy = TOP + i * (rh + g)
        live = num in (1, 3, 4)
        box(s, LM, yy, 0.7, rh, fill=GOLD if live else MUTE, radius=0.07)
        text(s, LM, yy, 0.7, rh, str(num), size=20, font=HEAD, bold=True, color=WHITE, anchor="m", align="c", fit=False)
        card(s, LM + 0.78, yy, CW - 0.78, rh, edge=GOLD if live else RULE)
        text(s, LM + 1.0, yy, 4.1, rh, name, size=18, font=HEAD, bold=True, color=NAVY, anchor="m", fit=False)
        text(s, LM + 5.2, yy, CW - 5.4, rh, what, size=15, color=INK, anchor="m")
    box(s, LM, 5.85, CW, 0.95, fill=SOFT, radius=0.07)
    text(s, LM + 0.3, 5.85, CW - 0.6, 0.95,
         [("Pick one Step you know you should be doing and are not.  ", {"bold": True}),
          ("Keep it for the whole session. Today’s live examples: Steps 1, 3 and 4.", {})], size=17, anchor="m")

    # 5 — six problems
    s = d.content("The big idea", "A stuck Step is one of six problems",
                  source="Levels, questions and what each supplies: Robert Dilts  ·  Lines marked R: Randy’s field notes",
                  notes=("Robert Dilts' six levels, each with its question and what it supplies. Walk it from the "
                         "bottom. Environment supplies the constraints and opportunities. Behavior is the actions "
                         "and reactions. Capability supplies the maps and plans. Beliefs and values supply "
                         "permission and motivation, which is why a producer can know the script and not be allowed "
                         "by his own beliefs to use it. Identity supplies role and mission. Purpose supplies the "
                         "vision: for whom, for what.\n\nThe lines for "
                         "Behavior, Capability, Beliefs and Identity are verbatim from Randy's field notes. The "
                         "Environment and Purpose lines are typical, not quotes.\n\nSecond idea to plant: a stuck "
                         "producer is not broken. Their levels are lined up around something other than the goal, "
                         "usually protecting what they already have."))
    rh, g = 0.74, 0.1
    for i, key in enumerate(TOP_DOWN):
        name, qu, col = LEVELS[key]
        cue, line_, randy, _, _ = QUICK_REF[key]
        yy = TOP + i * (rh + g)
        box(s, LM, yy, 2.7, rh, fill=col, radius=0.08)
        text(s, LM + 0.22, yy, 2.4, rh, name, size=18, bold=True, color=WHITE, anchor="m", fit=False)
        card(s, LM + 2.8, yy, 3.5, rh)
        text(s, LM + 2.98, yy, 3.2, rh,
             [{"t": qu, "size": 15.5, "color": col, "bold": True, "gap": 1},
              {"t": "Supplies " + EXPLAIN[key]["supplies"].lower().replace("&", "and"), "size": 12, "color": MUTE}],
             anchor="m", ls=1.0, fit=False)
        card(s, LM + 6.4, yy, CW - 6.4, rh)
        text(s, LM + 6.6, yy, CW - 7.4, rh, line_, size=16.5, font=HEAD, italic=True, anchor="m")
        if randy:
            text(s, LM + CW - 0.6, yy, 0.45, rh, "R", size=12, bold=True, color=GOLD, anchor="m", align="c", fit=False)

    # 6 — the rule
    s = d.slide(bg=NAVY, notes=(
        "This replaces the old golden rule. The old version said never drop down. That overstated it. Dilts' "
        "own alignment process carries a shift at the top down through every level, so you do go down, on "
        "purpose, after the stuck level has moved.\n\nThe Dilts quote is from Levels of Learning and Change. "
        "Note the honest half: a lower-level change could travel up, but would not necessarily. That is why a "
        "call block sometimes fixes a belief and usually doesn't."))
    text(s, LM, 0.6, CW, 0.3, "THE RULE", size=11, bold=True, color=GOLD, fit=False)
    text(s, LM, 1.1, CW - 1.0, 2.9,
         [{"t": "Find the highest level that is really stuck.", "gap": 8},
          {"t": "Shift it there.", "gap": 8},
          {"t": "Then build every level beneath it.", "color": mix(GOLD, WHITE, 0.45)}],
         size=40, font=HEAD, color=WHITE, anchor="m", ls=1.1)
    box(s, LM, 4.35, CW, 0.02, fill=mix(NAVY, WHITE, 0.25))
    text(s, LM, 4.55, CW - 1.5, 1.7,
         [{"t": "“Changing something on an upper level would necessarily ‘radiate’ downward, precipitating change "
                "on the lower levels. Changing something on a lower level could, but would not necessarily, affect "
                "the upper levels.”", "font": HEAD, "italic": True, "size": 19, "color": mix(NAVY, WHITE, 0.88), "gap": 8},
          {"t": "Robert Dilts", "size": 12, "bold": True, "color": mix(NAVY, WHITE, 0.6)}], anchor="t", ls=1.2)
    d.footer(s, dark=True)

    # 7 — the spell checker
    d.quote("Why another script doesn’t fix it", SPELL_CHECKER, "Robert Dilts, A Brief History of Logical Levels",
            kicker="Training delivers “better in the same box.” A stuck belief needs a different box.",
            notes=("Dilts' computer analogy. A spell checker 'makes corrective changes in a particular set of data.' "
                   "If the data is numbers, you 'have to switch to a spread sheet.' He uses it to explain Gregory "
                   "Bateson's sizes of change: gradual improvement 'within the box' (a tighter script, more "
                   "role-plays), then the 'rapid, discontinuous' switch to a different box, 'e.g., change in "
                   "policies, values or priorities.'\n\nRandy's 5-Layer question was a different box. Nothing about "
                   "the tool changed. What it meant changed. Nothing is wrong with the spell checker. It is the "
                   "wrong program for that data."), qsize=30)

    # 8 — how you use it
    s = d.content("How you use it", "Four moves",
                  notes=("1. The Step keeps it concrete. 2. Write down their exact words before you interpret them. "
                         "3. People report the safest level first: 'I got slammed' costs nothing to say. So rule out "
                         "the cheap level, then take away the obstacle they named and ask again. Stop when the "
                         "answer changes register: from logistics, to 'should', to 'I'm not'. 4. Question first, "
                         "proof inside 48 hours, then build every level under it."))
    moves = [("1", "Pick the Step", NAVY, "Which of the 7 Steps is not happening?"),
             ("2", "Hear the level", LEVELS["cap"][2], "Their exact words tell you where to look."),
             ("3", "Test low, then climb", LEVELS["bel"][2],
              "The first answer is usually lower than the real one. Rule out the cheap level. Take away the "
              "obstacle they named and ask again."),
             ("4", "Shift it, then build down", GOLD,
              "Question first. Proof inside 48 hours. Then every level beneath it.")]
    mw = (CW - 0.25 * 3) / 4
    for i, (num, ttl, colr, body) in enumerate(moves):
        x = LM + i * (mw + 0.25)
        card(s, x, TOP, mw, 3.85)
        box(s, x, TOP, mw, 0.1, fill=colr)
        text(s, x + 0.25, TOP + 0.2, 1.0, 0.9, num, size=44, font=HEAD, color=colr, fit=False)
        text(s, x + 0.25, TOP + 1.05, mw - 0.5, 0.85, ttl, size=21, font=HEAD, color=NAVY, bold=True, ls=1.05)
        text(s, x + 0.25, TOP + 1.95, mw - 0.5, 1.8, body, size=15.5, ls=1.18)
    box(s, LM, 5.8, CW, 1.02, fill=SOFT, radius=0.07)
    text(s, LM + 0.3, 5.8, CW - 0.6, 1.02,
         [("Stop climbing when the answer changes register:  ", {"bold": True}),
          ("from logistics, to “should,” to “I’m not.”", {"font": HEAD, "italic": True})], size=18, anchor="m")

    # 9 — quick reference
    s = d.content("Quick reference", "Hear the level. Match the help.",
                  source="Listening cues and six kinds of help: Robert Dilts",
                  notes=("The middle column is where most coaching goes wrong: the right effort at the wrong level. "
                         "The right-hand column uses Dilts' six kinds of support from From Coach to Awakener: guide, "
                         "coach, teacher, mentor, sponsor, awakener. One for each level."))
    level_table(s, LM, TOP - 0.1, CW, BOT - TOP + 0.1, TOP_DOWN,
                [("Listen for", 0.27), ("The fix that fails", 0.30), ("The help that fits", 0.43)],
                {k: [{"t": QUICK_REF[k][0], "bold": True, "color": LEVELS[k][2]}, QUICK_REF[k][3], QUICK_REF[k][4]]
                 for k in TOP_DOWN}, size=13.5, chip_w=1.9)

    # 10 — four boxes
    s = d.content("The one people confuse", "Are they doing it? Do they have the map?",
                  source="Our tool, built on Dilts’ behavior / capability distinction",
                  notes=("Behavior is one act you could film. Capability is the map that produces the right act when "
                         "the situation changes. Behavior is the act; capability is the range.\n\nRandy's 5-Layer "
                         "producer was in WITHHELD: could, didn't. More training was the wrong fix. RITUAL is the "
                         "box agencies miss, because the activity report looks good. Dilts' word for behavior "
                         "without a map is ritual."))
    four_boxes(s)

    # 11 — section: Step 3
    d.section("Worked example", "Step 3 · Prospecting & Appointments",
              "One Step. Six ways to be stuck. Each one needs a different kind of help.",
              notes="About 8 minutes. Two table slides, then the question slide.")

    # 12–13 — Step 3 through six levels
    step3 = {
        "env": ([q("“Nobody gave me a list.”"), {"t": "Typical", "size": 10.5, "color": MUTE}],
                "“You need to want it more.”",
                "A Perfect Day call block. The list loaded the night before. Somewhere for service work to go."),
        "beh": ([q("“I was planning to make calls, but I got slammed.”"), q("“I had a client problem I had to fix.”"),
                 {"t": "Randy’s field notes", "size": 10.5, "color": GOLD, "bold": True}],
                "Mindset coaching.",
                "If they know how, believe in it and it feels like them: structure and accountability. If any of "
                "those is a no, look higher."),
        "cap": ([q("“They all say they’re happy with their agent.”"), {"t": "Typical", "size": 10.5, "color": MUTE}],
                "“Great activity. Keep going.”",
                "Teach why an incumbent relationship holds and where it is thin. Then BSAS against five "
                "different stalls."),
        "bel": ([q("“Cold call doesn’t work.”"), q("“I just want to send an email… before I call so they’re ready.”"),
                 {"t": "Randy’s field notes", "size": 10.5, "color": GOLD, "bold": True}],
                "Another script.",
                "Randy’s question: “Would this help you be seen and heard…?” Wait for the yes. Then one 5-Layer "
                "sequence inside 48 hours."),
        "idn": ([q("“Hey man, this is just not me. I’m more of a networker.”"),
                 {"t": "Randy’s field notes", "size": 10.5, "color": GOLD, "bold": True}],
                "A BSAS script and a mandatory call block.",
                "Don’t argue with “networker.” Ask what a networker is for: being known. 200 prospects who “don’t "
                "know you from Adam” is the gap."),
        "pur": ([q("“What’s another hundred grand going to change?”"), {"t": "Typical", "size": 10.5, "color": MUTE}],
                "A leaderboard. A bigger goal.",
                "“Who is worse off this year because you didn’t call them?”"),
    }
    cols = [("What you hear", 0.36), ("The fix that fails", 0.24), ("What helps", 0.40)]
    s = d.content("Step 3  ·  The lower three", "Where it shows up",
                  source="Behavior lines: Randy’s field notes",
                  notes=("Every stuck Step shows up as behavior: the calls didn't get made. That is why most coaching "
                         "aims here. Environment problems are real, common and cheap to fix, and they are also the "
                         "most respectable cover story on the stack. Test: 'If that were fixed by Friday, would you "
                         "do it Monday?'\n\nCapability: sixty dials and no appointments is a capability problem "
                         "wearing a good activity report."))
    level_table(s, LM, TOP - 0.1, CW, BOT - TOP + 0.1, ["cap", "beh", "env"], cols,
                {k: list(step3[k]) for k in ("cap", "beh", "env")}, size=15, chip_w=2.1)
    s = d.content("Step 3  ·  The upper three", "Where it usually lives",
                  source="Belief and identity lines: Randy’s field notes",
                  notes=("The email-first line sounds like method. Randy's notes flag that it may mask a belief: "
                         "calling uninvited is an intrusion.\n\nThe networker bridge is a suggestion built from "
                         "Randy's own 5-Layer point. Confirm it rings true before teaching it.\n\nPurpose rarely "
                         "sounds like an objection. It sounds flat."))
    level_table(s, LM, TOP - 0.1, CW, BOT - TOP + 0.1, ["pur", "idn", "bel"], cols,
                {k: list(step3[k]) for k in ("pur", "idn", "bel")}, size=15, chip_w=2.1)

    # 14 — the question
    s = d.slide(bg=NAVY, notes=(
        "Let the room answer. What they will say: he complies for a few weeks, the calls sound like a man "
        "waiting for the hour to end, and the block quietly dies. A script is a capability fix. A call block is "
        "a behavior fix. Neither one touches who he says he is."))
    text(s, LM, 0.6, CW, 0.3, "ASK THE ROOM", size=11, bold=True, color=GOLD, fit=False)
    text(s, LM + 0.4, 1.5, CW - 0.8, 3.6,
         [{"t": "If you give", "gap": 6},
          {"t": "“I’m more of a networker”", "italic": True, "color": mix(GOLD, WHITE, 0.45), "gap": 6},
          {"t": "another Bold Statement script, what happens?"}],
         size=44, font=HEAD, color=WHITE, anchor="m", align="c", ls=1.12)
    text(s, LM, 5.5, CW, 0.6, "Right Step. Right tool. Wrong level.", size=20, color=mix(NAVY, WHITE, 0.75), align="c")
    d.footer(s, dark=True)

    # 15 — Step 1 Goals
    s = d.content("Lightning example", "Step 1 · Goals", source="All lines: Randy’s field notes",
                  notes=("All of these lines are verbatim from Randy's notes. The Step 1 bank has no belief or "
                         "identity lines yet. Listen for them on this call and write them down.\n\nWatch: 'This is "
                         "too complicated' may be a real capability gap, and it may be covering 'this won't be worth "
                         "the effort', which is a belief. Test low first: give them the simple method. If the goals "
                         "still don't get done, move up."))
    lw = 7.6
    rows = [("beh", ["“I’m too busy.”", "“I’ll do it when I can.”"], "Thirty minutes blocked for My Goals today."),
            ("cap", ["“This is complicated.”", "“I don’t know what my average size account is.”"],
             "A guided walk-through: average account to activity math.")]
    rh = 1.55
    for i, (key, lines, helps) in enumerate(rows):
        yy = TOP + i * (rh + 0.12)
        chip(s, LM, yy, 1.8, rh, key, size=13)
        card(s, LM + 1.9, yy, lw - 1.9, rh, fill=SOFT, edge=SOFT)
        text(s, LM + 2.1, yy + 0.04, lw - 2.3, rh - 0.08,
             [{"t": ln, "font": HEAD, "italic": True, "size": 17, "gap": 4} for ln in lines]
             + [{"t": "What helps: " + helps, "size": 13.5, "color": NAVY, "bold": True}], anchor="m")
    yy = TOP + 2 * (rh + 0.12)
    box(s, LM, yy, lw, BOT - yy, fill=WHITE, line=GOLD, radius=0.07)
    text(s, LM + 0.25, yy + 0.05, lw - 0.5, BOT - yy - 0.1,
         [{"t": "ALSO FROM RANDY’S NOTES", "size": 10.5, "bold": True, "color": GOLD, "gap": 4},
          {"t": "“How am I supposed to know what it’s gonna cost to pay for my kids’ cars and universities and "
                "weddings and how much money I need for retirement?”", "font": HEAD, "italic": True, "size": 15}],
         anchor="m", ls=1.15)
    rx = LM + lw + 0.4
    rw = W - LM - rx
    box(s, rx, TOP, rw, BOT - TOP, fill=NAVY, radius=0.08)
    text(s, rx + 0.3, TOP + 0.2, rw - 0.6, BOT - TOP - 0.4,
         [{"t": "LISTEN HIGHER", "size": 10.5, "bold": True, "color": mix(GOLD, WHITE, 0.4), "gap": 8},
          {"t": "“Too complicated” can cover “this won’t be worth the effort.” That is a belief.", "gap": 12},
          {"t": "Step 1 is where ambition gets specific. If the number isn’t for something, the form never gets "
                "finished.", "gap": 12},
          {"t": "Ask: “What’s your number, and what is it for?”", "font": HEAD, "italic": True, "size": 19,
           "color": mix(GOLD, WHITE, 0.45)}], size=16.5, color=WHITE, anchor="m", ls=1.2)

    # 16 — Step 4 RHI
    s = d.content("Lightning example", "Step 4 · Red Hot Introductions", tag="All four lines: Randy’s field notes",
                  notes=("All four lines are verbatim from Randy's field notes on warm introductions. One producer "
                         "can say all four in the same conversation. Sort by testing the lowest first because it is "
                         "cheap: build the who-they-know map together in fifteen minutes. If the ask still doesn't "
                         "happen, capability was a mask.\n\nThe mentor move uses Dilts' phrase 'validating his or her "
                         "positive intentions.' The wording of the move on the right is ours, not a Randy quote."))
    four_lines(s)

    # 17 — your turn
    s = d.content("Your turn", "The worksheet · 15 minutes",
                  notes=("Hand out or screen-share the two-page worksheet. Page 1 is the Step, their own words, and "
                         "the listening cues. Page 2 is the 24 statements and the lock. The 24 statements take about "
                         "five minutes. Say plainly: this is a structured way to hear yourself, not a psychometric "
                         "test.\n\nThen diagnose two or three producers live, using their own words."))
    steps_ = [("1", "Circle the Step", "One of the 7. Steps 1, 3 or 4 if you can’t decide."),
              ("2", "Write why", "Two or three sentences, in the words you would actually say."),
              ("3", "Hear the level", "Underline anything that sounds like one of the six."),
              ("4", "Unmask it", "Suppose that obstacle were handled. Would you do it Thursday?"),
              ("5", "Score it", "24 statements. 2 true, 1 sometimes, 0 not true. Total each level."),
              ("6", "Lock it", "Level. Wrong fix. Right help. One 48-hour proof.")]
    fw = (CW - 0.16 * 5) / 6
    for i, (num, ttl, body) in enumerate(steps_):
        x = LM + i * (fw + 0.16)
        card(s, x, TOP, fw, 3.6)
        text(s, x + 0.18, TOP + 0.15, 1.0, 0.9, num, size=40, font=HEAD, color=GOLD, fit=False)
        text(s, x + 0.18, TOP + 1.0, fw - 0.36, 0.9, ttl, size=18, font=HEAD, color=NAVY, bold=True, ls=1.05)
        text(s, x + 0.18, TOP + 1.9, fw - 0.36, 1.6, body, size=14, ls=1.18)
    box(s, LM, 5.55, CW, 1.27, fill=SOFT, radius=0.07)
    text(s, LM + 0.3, 5.6, CW - 0.6, 1.17,
         [{"t": "IF TWO LEVELS TIE", "size": 10.5, "bold": True, "color": GOLD, "gap": 5},
          {"t": "Test the lower one first. It is cheap to rule out. If the stall survives that fix, the higher "
                "one is the real one."}], size=16, anchor="m", ls=1.16)

    # 18 — confirm
    s = d.content("Confirm the level", "One question for each level",
                  notes=("If two levels tie, test the lower one first. The behavior question is the useful one to "
                         "slow down on: whichever part of it gets a 'no' names the real level. 'I don't know how' is "
                         "capability. 'I don't believe in it' is belief. 'It doesn't feel like me' is identity."))
    level_table(s, LM, TOP, CW, BOT - TOP, TOP_DOWN, [("", 1.0)],
                {k: [{"t": "“" + CONFIRM[k].replace("'", "’") + "”", "font": HEAD, "italic": True, "size": 18}] for k in TOP_DOWN},
                head_h=0, chip_w=2.6)

    # 19 — proofs
    s = d.content("Lock it", "One proof inside 48 hours, at the level you named",
                  source="Examples. Write your own for your Step",
                  notes=("Question first, proof second, then build down. A proof at the wrong level proves nothing: "
                         "a kept call block does not change 'this is not me.' After the proof, build every level "
                         "beneath it: the skill, the block, the list, the door. A new belief with no call block "
                         "under it is a nice conversation."))
    level_table(s, LM, TOP, CW, BOT - TOP, TOP_DOWN, [("", 1.0)],
                {k: [{"t": PROOFS[k], "size": 16.5}] for k in TOP_DOWN}, head_h=0, chip_w=2.6)

    # 20 — close
    s = d.slide(bg=NAVY, notes=(
        "Producers: the proof goes on the calendar or into Bignition before they leave the call. Reply in the "
        "Mastermind thread with Step, Level, Proof.\n\nLeaders: before you prescribe anything this week, write "
        "down the level.\n\nAfter the call: collect new lines from the chat into the language bank, especially "
        "Step 1 belief and identity lines and anything on Steps 2, 5, 6 and 7."))
    text(s, LM, 0.6, CW, 0.3, "CLOSE", size=11, bold=True, color=GOLD, fit=False)
    text(s, LM, 0.95, CW, 1.3,
         [("Stop fixing the wrong problem.  ", {"color": WHITE}), ("Find the level.", {"color": mix(GOLD, WHITE, 0.45)})],
         size=40, font=HEAD, anchor="m")
    box(s, LM, 2.6, CW, 2.35, fill=WHITE, radius=0.08)
    text(s, LM + 0.4, 2.9, 5.7, 1.95,
         [{"t": "PRODUCERS, BEFORE YOU LEAVE", "size": 10.5, "bold": True, "color": GOLD, "gap": 6},
          {"t": "Put the proof on your calendar or in Bignition today.", "bullet": True, "gap": 5},
          {"t": "Reply in the Mastermind thread: Step · Level · Proof.", "bullet": True, "gap": 5},
          {"t": "Then build every level beneath it.", "bullet": True}], size=16.5, anchor="t")
    text(s, LM + 6.4, 2.9, 5.4, 1.95,
         [{"t": "LEADERS, THIS WEEK", "size": 10.5, "bold": True, "color": GOLD, "gap": 6},
          {"t": "Write down the level before you prescribe anything.", "bullet": True, "gap": 5},
          {"t": "Give the kind of help that level needs.", "bullet": True, "gap": 5},
          {"t": "Send us the exact words you hear.", "bullet": True}], size=16.5, anchor="t")
    text(s, LM, 5.3, CW, 0.5, "Coming next: the same diagnostic as a self-serve tool inside Bignition.", size=18,
         color=mix(NAVY, WHITE, 0.85))
    text(s, LM, 5.95, CW, 0.7,
         "Model: Robert Dilts’ Neuro-Logical Levels (nlpu.com). Producer lines marked as Randy’s are verbatim from "
         "his field notes. Lines marked typical are illustrations, not quotes.", size=11, color=mix(NAVY, WHITE, 0.55))
    d.footer(s, dark=True)

    for p in paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        d.save(p)
        print("wrote", p, d.n, "slides")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    default = [os.path.join(os.path.dirname(here), "7-Steps-Stop-Fixing-the-Wrong-Problem.pptx")]
    build(sys.argv[1:] or default)
