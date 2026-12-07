"""Shared palette and level definitions for the Logical Levels deck and workbook."""

NAVY = "0B1F33"
GOLD = "B8860B"
PAPER = "FAF8F4"
INK = "1D2733"
MUTE = "5F6B78"
RULE = "DDD6C8"
SOFT = "F1EDE4"
WHITE = "FFFFFF"

# key -> (name, Dilts' question, color)
LEVELS = {
    "pur": ("Purpose", "For whom? For what?", "A87A0A"),
    "idn": ("Identity", "Who?", "8C3B2E"),
    "bel": ("Beliefs & Values", "Why?", "2F6F6A"),
    "cap": ("Capability", "How?", "2B5C8A"),
    "beh": ("Behavior", "What?", "56657A"),
    "env": ("Environment", "Where? When?", "7C828C"),
}
TOP_DOWN = ["pur", "idn", "bel", "cap", "beh", "env"]
BOTTOM_UP = list(reversed(TOP_DOWN))


def mix(hex_a, hex_b="FFFFFF", t=0.5):
    """Blend hex_a toward hex_b by t (0 = a, 1 = b)."""
    a = [int(hex_a[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(hex_b[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


# 24-statement self-diagnostic, four per level, asked bottom-up.
DIAGNOSTIC = {
    "env": [
        "There is a specific, recurring time for this on my calendar, and it survives a normal week.",
        "Everything I need is ready before I start. I don't spend the time getting ready.",
        "Service work has somewhere else to go during that time.",
        "The people around me make this easier, not harder.",
    ],
    "beh": [
        "In the last two weeks I actually did it, and I can show the record.",
        "I know exactly what the first physical action is.",
        "When I miss, I can name what I did instead.",
        "Nobody has to remind me.",
    ],
    "cap": [
        "I can do this well when the situation changes: a different buyer, an objection I haven't heard.",
        "I know what to do in the first twenty seconds after they push back.",
        "I could teach a new producer why it works.",
        "My results per attempt are getting better.",
    ],
    "bel": [
        "I believe this works, for someone like me, in my market, now.",
        "I believe the person on the other end is better off because I did it.",
        "When it doesn't work, I treat it as information, not as proof.",
        "Doing it does not cost me something I value more.",
    ],
    "idn": [
        "Doing this feels like me.",
        "I would be comfortable if my best client watched me do it.",
        "I think of myself as someone who is building something, not someone protecting something.",
        "If I succeeded at this I would still be someone I recognize and like.",
    ],
    "pur": [
        "I can name who, besides me, is better off if I get this done.",
        "The number I'm chasing is for something specific.",
        "This would still matter to me in a bad month.",
        "My ambition and my contribution point the same way.",
    ],
}

CONFIRM = {
    "env": "If that were fixed by Friday, would I do it Monday?",
    "beh": "I know how, I believe in it, it feels like me, and I still don't?",
    "cap": "Does it hold up when the situation changes?",
    "bel": "I can. What makes it not worth it? (Notice your stomach.)",
    "idn": "If I did this every week, who would I be? Do I want to be that person?",
    "pur": "If I hit the number, then what? For whom?",
}

# Dilts' six kinds of support (From Coach to Awakener), with the agency translation.
SUPPORT = {
    "env": ("Guide / caretaker",
            "Makes sure “what is needed is available, and that there are no unnecessary distractions or interferences from the outside.”",
            "Protect the call block. Move small accounts to the service team. Put the list in their hands."),
    "beh": ("Coach",
            "“Observes a person’s behavior and gives him or her tips and guidance about how to improve in specific contexts and situations.”",
            "Listen to the call. Ride along. One specific observation, one specific change."),
    "cap": ("Teacher",
            "“Helps a person to develop new strategies for thinking and acting.”",
            "Teach how an incumbent relationship works before drilling the script. BSAS, 5-Layer, the Wedge Sales Call."),
    "bel": ("Mentor",
            "“Believing in the person and validating his or her positive intentions,” often “through the mentor’s own example.”",
            "Honor the reason for the resistance. Ask the question that reopens the belief."),
    "idn": ("Sponsor",
            "“I see you. You are valuable… You belong here. You have something to contribute.”",
            "The second-year producer wondering if he belongs. The veteran becoming something new."),
    "pur": ("Awakener",
            "Puts people “in touch with their own missions and visions by being in full contact with his or her own vision and mission.”",
            "You cannot wake up a purpose in someone else that you have lost yourself."),
}

# Slide-length versions of SUPPORT: (Dilts' words, in an agency).
SUPPORT_SHORT = {
    "env": ("“A safe and supportive environment… no unnecessary distractions or interferences from the outside.”",
            "Protect the call block. Move small accounts to the service team."),
    "beh": ("“Observes a person’s behavior and gives… tips and guidance about how to improve.”",
            "Listen to the call. One specific observation, one specific change."),
    "cap": ("“Helps a person to develop new strategies for thinking and acting.”",
            "Teach how an incumbent relationship works before drilling the script."),
    "bel": ("“Believing in the person and validating his or her positive intentions.”",
            "Honor the reason for the resistance. Ask the question that reopens the belief."),
    "idn": ("“I see you… You belong here. You have something to contribute.”",
            "The second-year producer wondering if he belongs."),
    "pur": ("“Puts other people in touch with their own missions and visions.”",
            "You cannot wake up a purpose in someone else that you have lost yourself."),
}

ONE_ON_ONE = {
    "env": "Where and when is this supposed to happen? What is in that slot now?",
    "beh": "Walk me through the last time you did it. What exactly did you do?",
    "cap": "When they said that, what were your options? What went through your head?",
    "bel": "What do you believe happens on the other end when you do this? What does it cost you?",
    "idn": "When you picture doing this every week, is that you?",
    "pur": "If this works, who is better off besides you?",
}

# ---------------------------------------------------------------- 7 Steps session

# Randy's 7 Steps to 7 Figures: (number, name, short name, what it is for).
STEPS = [
    (1, "Goals", "Goals", "Wealth-building connected to daily activity. My Goals, Perfect Day."),
    (2, "Differentiation", "Differentiation", "Wedge services, so you beat the incumbent."),
    (3, "Prospecting & Appointments", "Prospecting", "Coveted middle-market appointments. BSAS, 5-Layer."),
    (4, "Warm Introductions", "RHI", "Red Hot Introductions from existing clients."),
    (5, "Pre-call Strategy", "Pre-call", "Prepare to beat the incumbent before the first call."),
    (6, "Selling with The Wedge", "Wedge sale", "Stop quoting, start winning."),
    (7, "Retention", "Service plan", "Written service plans that insulate your best clients."),
]

# Per level: (Dilts' listening cue, an example line, True if the line is Randy's own,
#             the fix that fails, the help that fits).
QUICK_REF = {
    "env": ("Places, times, things, people",
            "“It’s 1/1 renewals.”", False,
            "A pep talk. A lecture on priorities.",
            "**Guide.** Protect the call block. Move the small accounts. Load the list."),
    "beh": ("Specific actions: “do,” “act,” “say”",
            "“I was planning to make calls, but I got slammed.”", True,
            "More training. Mindset work.",
            "**Coach.** One specific observation, one specific change. Only when every level above checks out."),
    "cap": ("“know,” “how,” “am able,” “think”",
            "“I don’t know who they know.”", True,
            "More dials. “Great activity, keep going.”",
            "**Teacher.** Teach the map first. Then drill it against different situations."),
    "bel": ("“if… then…,” “one should…,” “we have to…”",
            "“Cold call doesn’t work.”", True,
            "Another script. More accountability.",
            "**Mentor.** Honor the reason. Ask the question that reopens it. Then proof inside 48 hours."),
    "idn": ("“I am a…”  “I’m not a…”",
            "“Hey man, this is just not me. I’m more of a networker.”", True,
            "Call blocks and quotas. You get the body, not the person.",
            "**Sponsor.** Don’t attack the identity. Raise it, so the Step becomes part of it."),
    "pur": ("A flatness, not an objection",
            "“What’s another hundred grand going to change?”", False,
            "A bigger number. A new comp tier. A leaderboard.",
            "**Awakener.** For whom, for what. Widen the system they are part of."),
}

# One example of a 48-hour proof at each level.
PROOFS = {
    "env": "The block is on the calendar, the list is loaded the night before, and service work has somewhere to go.",
    "beh": "One block kept this week, with the record to show for it.",
    "cap": "Five recorded role-plays against five different stalls.",
    "bel": "One 5-Layer sequence sent. One call returned.",
    "idn": "A 5-Layer sequence to the twenty names you would most like to know.",
    "pur": "Name three owners who are worse off because you haven’t called. Call one.",
}
