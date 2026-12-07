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

# ---------------------------------------------------------------- Dilts' explanation of each level

# From Robert Dilts, "A Brief History of Logical Levels". Text inside “ ” is verbatim (… marks a cut);
# check_quotes.py tests it against the source. Everything else is our translation for producers and agencies.
#   letter, first : Dilts' first-person name for the level (his summary table and "ABC's")
#   supplies      : what the level supplies (his figures)
#   quote, more   : his explanation
#   short         : the same thing in one plain sentence
#   person, org   : (his words, what that is for a producer / for an agency)
#   depth         : (his words, how much of you the level takes)
#   change        : (his words, what changing it looks like)
EXPLAIN = {
    "env": {
        "letter": "E", "first": "My Environment", "first_sub": "External context",
        "supplies": "Constraints & Opportunities",
        "quote": "“The most fundamental level of influence on our relationships and interactions is the shared "
                 "environment… Environmental factors determine the context and constraints under which people operate.”",
        "short": "Everything outside you that you have to work with, and work around.",
        "person": ("“…external setting, weather conditions, food, noise level, etc., that surround an individual or group.”",
                   "Your calendar, your list, your desk, the size of your book, the market you are selling into this year."),
        "org": ("“…the geographical locations of its operations, the buildings and facilities which define the "
                "‘work place,’ office and factory design.”",
                "Where producers sit. Who handles service. The systems, the markets, the renewal calendar."),
        "depth": ("“To experience the environment, a person can passively adjust his or her sense organs.”",
                  "The least of you. You can take it in without lifting a finger."),
        "change": ("Dilts also looks at “the influence and impact that people… have upon their environment.”",
                   "The fastest, cheapest level to change, and it runs both ways. A book of 140 small accounts is an "
                   "environment a producer built."),
        "more": ["“…when and where the operations and relationships within a system or organization take place.”"],
    },
    "beh": {
        "letter": "D", "first": "What I Do or have Done", "first_sub": "Specific behaviors",
        "supplies": "Actions & Reactions",
        "quote": "“Behavior relates to the specific physical actions and reactions through which we interact with "
                 "the people and environment around us.” His question for it: “What are the particular patterns of "
                 "work, interaction or communication?”",
        "short": "What a camera would catch you doing. Including what you did instead.",
        "person": ("“…specific work routines, working habits or job related activities.”",
                   "What happened between 8:00 and 9:30 on Tuesday. The dial. The 5-Layer sent. Or the email answered."),
        "org": ("“On an organizational level, behaviors may be defined in terms of general procedures.”",
                "How a renewal gets worked. What actually happens in the Monday sales meeting."),
        "depth": ("“To take action in a particular environment, a person needs to mobilize more of his or her "
                  "nervous system.”",
                  "Your hands and your voice. He files it under conscious actions."),
        "change": ("“A particular behavioral reaction to a particular environmental stimulus is essentially a "
                   "reflex or habit.”",
                   "An action is chosen. A reaction is pulled out of you: the email dings, you answer. A week of "
                   "reactions is what he calls a rut."),
        "more": ["“…what the person or organization does within the environment.”"],
    },
    "cap": {
        "letter": "C", "first": "My Capabilities", "first_sub": "Strategies and states",
        "supplies": "Maps & Plans",
        "quote": "“Capabilities have to do with the mental strategies and maps people develop to guide their "
                 "specific behaviors… ‘capability’ involves mastery over an entire class of behavior—i.e., knowing "
                 "how to do something within a variety of conditions.”",
        "short": "The map in your head that picks the right move when the situation changes.",
        "person": ("“…cognitive strategies and skills such as learning, memory, decision-making and creativity.”",
                   "Knowing where to go when the CFO says “we’re happy.” Running the first call in your head "
                   "before you are in the room."),
        "org": ("“…the infrastructures available to support communication, innovation, planning and "
                "decision-making.”",
                "Pre-call strategy sessions. A way to hand off service. A prospect database people use."),
        "depth": ("“This is a level of experience that goes beyond our perceptions of the immediate environment. "
                  "You can make pictures of things that do not relate to the particular room you are in.”",
                  "Your head. It works on rooms you are not in yet, which is what pre-call strategy is."),
        "change": ("“…gradual, incremental change… corrections and adaptations… still ‘within the box.’”",
                   "Teaching and practice. Better and better inside the same way of working. This is what "
                   "training is built for."),
        "more": ["“…how they generate and guide their behaviors within a particular context.”",
                 "“At the level of capability we are able to select, alter and adapt a class of behaviors to a "
                 "wider set of external situations.”"],
    },
    "bel": {
        "letter": "B", "first": "My Belief system", "first_sub": "Values and meanings",
        "supplies": "Permission & Motivation",
        "quote": "“Our values and beliefs provide the reinforcement (motivation and permission) that supports or "
                 "inhibits particular capabilities and behaviors. Values and beliefs determine how events are given "
                 "meaning, and are at the core of judgment and culture.”",
        "short": "What you hold true and what matters most. They switch your skills on or off, and decide what a "
                 "lost account means.",
        "person": ("“…a certain belief could either function as motivation or interference…”",
                   "“Buyers buy on price.” “You don’t ask clients for favors.” Each one decides which skills you "
                   "are allowed to use."),
        "org": ("“…at the core of judgment and culture.”",
                "What gets praised in the hallway: retention and no complaints, or new business in the same breath."),
        "depth": ("“…it makes our ‘heart pound,’ our ‘blood boil,’ or our ‘skin tingle’ (all effects that we "
                  "cannot typically produce voluntarily).”",
                  "Your heart and gut. You cannot fake it, which is why the stomach is the tell."),
        "change": ("“…rapid, discontinuous change… the switch from one type of ‘box’ to another—e.g., change in "
                   "policies, values or priorities.”",
                   "Not gradual. A switch. Randy’s “seen and heard” question is a change of this size."),
        "more": ["“…why people do things the way they do them in a particular time and place.”",
                 "“…they were not simply another type of strategy. Instead, they often tended to operate upon "
                 "particular strategies.”"],
    },
    "idn": {
        "letter": "A", "first": "Who I Am", "first_sub": "Identity",
        "supplies": "Role & Mission",
        "quote": "“…the who behind the why, how, what, where and when.” “It is our perception of our identity that "
                 "organizes our beliefs, capabilities and behaviors into a single system.”",
        "short": "Who you take yourself to be at work. Every other level is organized around it.",
        "person": ("“…a mission is defined in terms of the service performed by people in a particular role with "
                   "respect to others…”",
                   "Role: “the relationship guy,” “a networker,” “a producer.” Mission: what owners get because "
                   "you are in that role."),
        "org": ("“…the individual’s or organization’s sense of identity…”",
                "“We’re a service agency.” “We’re a sales organization.” As said by the people who are not producers."),
        "depth": ("“A sense of self arises from a total mobilization of the nervous system at all of the other levels.”",
                  "All of you. Which is why “maybe you’re not a producer” is still there at 2 a.m."),
        "change": ("“…not only are they outside the ‘box,’ they are outside of the ‘building’—e.g., transition of "
                   "role, brand or identity.”",
                   "From account manager with a producer’s title to producer. From the best producer in the "
                   "building to the one who leads five."),
        "more": ["“Identity level processes involve people’s sense of role and mission with respect to their "
                 "vision and the larger systems of which they are members.”",
                 "“A particular identity or role is expressed in terms of several key values and beliefs, which "
                 "determine the priorities to be followed by individuals within the role.”"],
    },
    "pur": {
        "letter": "", "first": "Spiritual", "first_sub": "Taught here as Purpose",
        "supplies": "Vision & Purpose",
        "quote": "“This level has to do with people’s perceptions of the larger systems to which they belong and "
                 "within which they participate… for whom or for what their actions are directed, providing a "
                 "sense of vision, meaning and purpose for their actions, capabilities, beliefs and role identity.”",
        "short": "What you are part of that is bigger than you, and who is better off because you did the work.",
        "person": ("His figure names the rings: Family, Profession, Community, Planet.",
                   "Your family. The owners you protect and the people on their payroll. The town those "
                   "businesses keep going."),
        "org": ("“…a group ‘mind,’ a group ‘spirit’…”",
                "What people mean by team spirit: a room that is for something besides the owners’ number."),
        "depth": ("“…our sense of being part of something, on a very deep level, that is beyond ourselves.”",
                  "More than you. It is the one level you cannot reach by looking harder at yourself."),
        "change": ("“…awakening to something completely new, unique and transformative.”",
                   "The big version is rare. Most weeks it is one honest answer to “for whom?”"),
        "more": ["“We, as individuals, are a subsystem of this larger system.”",
                 "“It comes from asking the questions: ‘For whom?’ and ‘For what?’”",
                 "“…we could call this level one of ‘trans-mission.’”"],
    },
}

# Dilts' summary of Bateson's levels of learning: five sizes of change. Keyed by the level each one reaches.
#   (our name for the size, Bateson's label, Dilts' description, what it is in an agency)
SIZES = {
    "pur": ("A new world", "Learning IV",
            "“…revolutionary change… awakening to something completely new, unique and transformative.”",
            "Rare. A new answer to “for whom?” that reorganizes everything under it."),
    "idn": ("Out of the building", "Learning III",
            "“…evolutionary change… outside of the ‘building’—e.g., transition of role, brand or identity.”",
            "From account manager with a producer’s title to producer. From a service agency to a sales organization."),
    "bel": ("A different box", "Learning II",
            "“…rapid, discontinuous change… the switch from one type of ‘box’ to another—e.g., change in "
            "policies, values or priorities.”",
            "Stop quoting, start winning. Same producer, same skills, a different game."),
    "cap": ("Better in the same box", "Learning I",
            "“…gradual, incremental change… still ‘within the box’—e.g., establishing and refining new "
            "procedures and capabilities.”",
            "A tighter script. A cleaner voicemail. More role-plays. This is the size training delivers."),
    "beh": ("No change", "Learning 0",
            "“…stuck in a rut or trapped ‘inside the box’—e.g., habits, resistance, inertia.”",
            "The same week again. Renewals, service, the same forty clients."),
}
SIZE_ORDER = ["pur", "idn", "bel", "cap", "beh"]

SPELL_CHECKER = ("If the data being checked… is not text but numbers and financial figures that need to be "
                 "updated, no amount of running the spell checker will be able to make the proper corrections.")

WHY_LEVELS = ("“…the ‘profitability’ of a company is at a different level than the machinery used by that company.”")

# The size of change each case file needs (speaker notes and the Outline). Phrases in single quotes are Dilts'.
CASE_SIZES = {
    ("Case file", 1): "Out of the building (Learning III). Dilts' own example of this size is a 'transition of role, "
                      "brand or identity.' The CRM and the activity standard were same-box fixes.",
    ("Case file", 2): "Better in the same box (Learning I). This is the one case where teaching is the right size. "
                      "The mistake was more dials, which is no change.",
    ("Case file", 3): "A different box (Learning II). More markets and faster turnaround made her better inside "
                      "the price box.",
    ("Case file", 4): "The snag is at identity, but the move is a different box, not a new building. He stays a "
                      "networker. What changes is what the 5-Layer means to a networker: Dilts' 'reinterpretation "
                      "of the context.'",
    ("Case file", 5): "A different box (Learning II). Building the who-they-know map is a same-box fix, which is "
                      "why it is the cheap test and not the cure.",
    ("Case file", 6): "The top of Dilts' ladder, 'a new world.' Here it starts small and concrete: one honest "
                      "answer to 'for whom?' A bigger goal and a new comp tier were more of the same box.",
    ("Leader case", 1): "Out of the building (Learning III), a 'transition of role.' The coach and the CRM were "
                        "same-box fixes aimed at his producers.",
    ("Leader case", 3): "Service agency to sales organization is out of the building (Learning III): 'transition of "
                        "role, brand or identity.' The speech by itself was no change.",
}
