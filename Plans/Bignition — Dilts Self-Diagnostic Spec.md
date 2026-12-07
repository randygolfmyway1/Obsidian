# Bignition — Logical Levels Self-Diagnostic Spec (v2)

**Product:** Online self-diagnostic for commercial producers  
**Home (recommended):** Learning Center entry, plus a soft entry from the Dashboard when a Step KPI is off  
**Engine:** The same one the Monday Mastermind and the mini-course workbook use. Pick the stuck Step → say why in your own words → score 24 statements → confirm the level with one question → get the kind of help that level needs → one 48-hour proof.  
**Model:** Robert Dilts' six levels: Environment → Behavior → Capability → Beliefs & Values → Identity → Purpose. See [[Logical Levels Mini-Course — Outline]] and [[Logical Levels — Dilts Sources]].

The Mastermind ships first to harden the language. This spec is the productization path.

**What changed from v1 of this spec**

| v1 | v2 |
|---|---|
| Four levels | Six levels. Environment and Purpose added |
| Level guessed from free-text cues | Level scored from 24 statements. Free text is kept as evidence and as a mask check |
| "Wrong fix / right fix" | Wrong fix, plus one of Dilts' six kinds of help, matched to the level |
| "Never drop down" | Find the highest level that is really stuck, shift it there, then build every level beneath it |
| Result named the level and stopped (v2.0) | v2.1: the result explains the level, in Dilts' words and in one plain sentence, says what the level supplies, and tells the producer what size of change it is. Copy is in "Level explanations" below |

---

## User stories

As a producer, when I'm stuck on a 7 Steps action, I can open Bignition, run a five-minute self-diagnostic, and get a clear Step + level + next actions that match that level, without waiting for a coaching call.

As a leader, I can see that my producer diagnosed "Step 3 · Identity," so I stop sending more scripts and give the kind of help that level needs.

---

## Flow

### Screen 1 — Pick the Step
"Which of the 7 Steps are you stuck on right now?"

1. Goals  
2. Differentiation (Wedge services)  
3. Prospecting & appointments  
4. Warm introductions (RHI)  
5. Pre-call strategy  
6. Selling with The Wedge  
7. Retention / written service plan  

Optional: show the last KPI hint ("Call activity is low. That is often Step 3").

### Screen 2 — In your own words
- Text area: "In your own words, why isn't this happening?"
- Optional: "What have you already tried?"

Stored verbatim. Used for the evidence quote on the result, the mask check, and the language bank.

### Screen 3 — The 24 statements
Header: "Score each statement about **[Step name]**. Go with your first answer."

- Response scale: **2 = true · 1 = sometimes · 0 = not true**
- One level per screen, four statements each, six short screens. Order: Environment, Behavior, Capability, Beliefs & Values, Identity, Purpose (bottom up, easiest to answer first).
- Do not show level names as headers while scoring. Show "1 of 6," "2 of 6." Naming the level invites people to score the level they think they should have.
- "This" in every statement means the Step chosen on Screen 1.

**The statements (locked wording).** Source of truth: `DIAGNOSTIC` in `Plans/Mastermind Assets/build/ll_common.py`. The workbook, the worksheet and this spec must match it word for word.

| ID | Level | Statement |
|---|---|---|
| ENV-1 | Environment | There is a specific, recurring time for this on my calendar, and it survives a normal week. |
| ENV-2 | Environment | Everything I need is ready before I start. I don't spend the time getting ready. |
| ENV-3 | Environment | Service work has somewhere else to go during that time. |
| ENV-4 | Environment | The people around me make this easier, not harder. |
| BEH-1 | Behavior | In the last two weeks I actually did it, and I can show the record. |
| BEH-2 | Behavior | I know exactly what the first physical action is. |
| BEH-3 | Behavior | When I miss, I can name what I did instead. |
| BEH-4 | Behavior | Nobody has to remind me. |
| CAP-1 | Capability | I can do this well when the situation changes: a different buyer, an objection I haven't heard. |
| CAP-2 | Capability | I know what to do in the first twenty seconds after they push back. |
| CAP-3 | Capability | I could teach a new producer why it works. |
| CAP-4 | Capability | My results per attempt are getting better. |
| BEL-1 | Beliefs & Values | I believe this works, for someone like me, in my market, now. |
| BEL-2 | Beliefs & Values | I believe the person on the other end is better off because I did it. |
| BEL-3 | Beliefs & Values | When it doesn't work, I treat it as information, not as proof. |
| BEL-4 | Beliefs & Values | Doing it does not cost me something I value more. |
| IDN-1 | Identity | Doing this feels like me. |
| IDN-2 | Identity | I would be comfortable if my best client watched me do it. |
| IDN-3 | Identity | I think of myself as someone who is building something, not someone protecting something. |
| IDN-4 | Identity | If I succeeded at this I would still be someone I recognize and like. |
| PUR-1 | Purpose | I can name who, besides me, is better off if I get this done. |
| PUR-2 | Purpose | The number I'm chasing is for something specific. |
| PUR-3 | Purpose | This would still matter to me in a bad month. |
| PUR-4 | Purpose | My ambition and my contribution point the same way. |

All statements are worded so that **true is healthy**. A low total marks the suspect level. No reverse-scored items.

### Scoring

1. **Level total** = sum of its four statements. Range 0–8.
2. **First suspect** = the level with the lowest total.
3. **Ties:** take the *lower* level first (Environment is lowest, Purpose is highest). It is cheap to rule out. If the confirm question rules it out, move to the tied higher level.
4. **Bands (provisional, tune after the first 50 results):** 0–3 stuck · 4–5 soft · 6–8 clear.
5. **Nothing flagged:** if every level is 6 or higher, do not invent a diagnosis. Show: "Nothing stands out. Either this Step is working, or the first answers were generous." Then ask the unmask question from Screen 4 once.

### Screen 4 — Confirm with one question
Ask the confirm question for the first suspect. One question, one screen. These are the workbook's confirm questions, put in the second person.

| Suspect level | Confirm question | Answer that confirms it | If not confirmed |
|---|---|---|---|
| Environment | "If that were fixed by Friday, would you do it Monday?" | Yes | Go to the next-lowest scored level |
| Behavior | "You know how, you believe in it, it feels like you, and you still don't?" | Yes to all three | The part that got a "no" names the level: *know how* → Capability · *believe in it* → Beliefs & Values · *feels like me* → Identity |
| Capability | "Does it hold up when the situation changes?" | No | Go to the next-lowest scored level |
| Beliefs & Values | "You can. What makes it not worth it?" (short text) | They name a cost | Go to the next-lowest scored level |
| Identity | "If you did this every week, who would you be? Do you want to be that person?" | No, or not sure | Go to the next-lowest scored level |
| Purpose | "If you hit the number, then what? For whom?" | No clear answer | Go to the next-lowest scored level |

At most two confirm questions per run. If the second does not confirm, show both levels on the result and recommend a coaching conversation.

**Mask check.** The first answer is usually lower than the real one. Run a light cue scan on the Screen 2 text (Dilts' listening cues):

| Cue in their words | Points to |
|---|---|
| "I am…," "I'm not…," "not me" | Identity |
| "doesn't work," "they won't," "I don't want to…," "should," "have to" | Beliefs & Values |
| "don't know how," "don't know who," "complicated" | Capability |
| "didn't," "got slammed," "planning to" | Behavior |
| times, places, other people, season, account count | Environment |

If the words point to a higher level than the lowest score, show both and ask the unmask question: "Suppose **[the obstacle they named]** were handled. Would you do it Thursday?" A "no" moves the diagnosis to the higher level.

### Screen 5 — Result
- **Step** and **level** ("Step 3 · Beliefs & Values")
- **What this level is:** Dilts' explanation, one plain sentence, and what the level supplies ("Beliefs & Values supply permission and motivation"). Copy from "Level explanations" below. A producer who is told "it's a belief" and does not know what a belief is, in this model, has been handed a label
- **What size of change this is:** one line, from the same table ("Not gradual. A switch.")
- **Six bars**, 0–8, lowest highlighted
- **Evidence quote:** a snippet of their own words from Screen 2
- **Wrong-fix warning** for that level
- **The kind of help this level needs** (one of six)
- **Right-fix pack:** no more than three actions, deep-linked to Bignition assets for that Step
- **48-hour proof:** one action, at the diagnosed level, turned into a task or calendar entry
- **Build-down checklist:** every level beneath the diagnosed one, each with one line to fill in (the skill, the action, the time and place)

| Level | Wrong-fix warning | Kind of help (Dilts) | What that looks like |
|---|---|---|---|
| Environment | A pep talk or a lecture on priorities will not create a call block | **Guide / caretaker** | Protect the call block. Move small accounts. Load the list |
| Behavior | More training will not help. You already know how | **Coach** | One specific observation, one specific change. Only when every level above checks out |
| Capability | More dials will not help. Activity without a map is ritual | **Teacher** | Teach the map first, then drill it against different situations |
| Beliefs & Values | Another script will not help. You can already do it | **Mentor** | Honor the reason. Ask the question that reopens the belief. Proof inside 48 hours |
| Identity | Call blocks and quotas get the body, not the person | **Sponsor** | Do not attack the identity. Raise it so the Step becomes part of it |
| Purpose | A bigger number or a new comp tier is more of what already stopped working | **Awakener** | For whom, for what. Widen the system they are part of |

### Level explanations (result screen and Learning Center copy)

Source: Robert Dilts, *A Brief History of Logical Levels* (Source 1 in [[Logical Levels — Dilts Sources]]). Text in quotation marks is his, verbatim, and is tested against the article by `Plans/Mastermind Assets/build/check_quotes.py`. The plain sentence, the producer line and the wording of the size line are ours. The same copy drives the "What it is" slide for each level in the course deck and workbook page 3 (`EXPLAIN` in `ll_common.py`), so change it there first.

| Level | Dilts' name for it | It supplies | Dilts explains it | In one plain sentence | For a producer | What size of change this is |
|---|---|---|---|---|---|---|
| **Purpose** | Spiritual (shown as Purpose) | Vision & Purpose | "This level has to do with people's perceptions of the larger systems to which they belong and within which they participate… for whom or for what their actions are directed, providing a sense of vision, meaning and purpose for their actions, capabilities, beliefs and role identity." | What you are part of that is bigger than you, and who is better off because you did the work. | Your family. The owners you protect and the people on their payroll. The town those businesses keep going. | The top of Dilts' ladder. In practice it starts small: one honest answer to "for whom?" |
| **Identity** | A. Who I Am | Role & Mission | "…the who behind the why, how, what, where and when." "It is our perception of our identity that organizes our beliefs, capabilities and behaviors into a single system." | Who you take yourself to be at work. Every other level is organized around it. | Role: "the relationship guy," "a networker," "a producer." Mission: what owners get because you are in that role. | Out of the building (Learning III): a "transition of role, brand or identity." Expect it to take a sponsor and more than one conversation. |
| **Beliefs & Values** | B. My Belief system | Permission & Motivation | "Our values and beliefs provide the reinforcement (motivation and permission) that supports or inhibits particular capabilities and behaviors. Values and beliefs determine how events are given meaning, and are at the core of judgment and culture." | What you hold true and what matters most. They switch your skills on or off, and decide what a lost account means. | "Buyers buy on price." "You don't ask clients for favors." Each one decides which skills you are allowed to use. | A different box (Learning II): "rapid, discontinuous change." Not gradual. A switch, usually opened by a question and held by a proof. |
| **Capability** | C. My Capabilities | Maps & Plans | "Capabilities have to do with the mental strategies and maps people develop to guide their specific behaviors… 'capability' involves mastery over an entire class of behavior—i.e., knowing how to do something within a variety of conditions." | The map in your head that picks the right move when the situation changes. | Knowing where to go when the CFO says "we're happy." Running the first call in your head before you are in the room. | Better in the same box (Bateson's Learning I): "gradual, incremental change." Teaching and practice. This is the one level training is built for. |
| **Behavior** | D. What I Do or have Done | Actions & Reactions | "Behavior relates to the specific physical actions and reactions through which we interact with the people and environment around us." His question for it: "What are the particular patterns of work, interaction or communication?" | What a camera would catch you doing. Including what you did instead. | What happened between 8:00 and 9:30 on Tuesday. The dial. The 5-Layer sent. Or the email answered. | Dilts calls a repeated reaction "a reflex or habit," and the result "stuck in a rut." The change is one chosen action in place of a reaction, on the calendar. |
| **Environment** | E. My Environment | Constraints & Opportunities | "The most fundamental level of influence on our relationships and interactions is the shared environment… Environmental factors determine the context and constraints under which people operate." | Everything outside you that you have to work with, and work around. | Your calendar, your list, your desk, the size of your book, the market you are selling into this year. | The smallest change on the list. Nothing about you has to change. Rearrange the week. |

**Rules for this copy**

- Show the level name the course uses. The top level is "Purpose" on screen; Dilts' word "spiritual" appears only inside his quote.
- Keep his quote and our sentence visually distinct (his in italics with his name; ours in plain text).
- "It supplies" follows Dilts' figures and body text. The printed table in the article has Mission and Permission & Motivation one row out of place; see the note in [[Logical Levels — Dilts Sources]].
- Do not add the brain-anatomy mapping from the article (limbic system, immune system and so on). We do not teach it.
- **Learning Center lessons:** one short lesson per level, in the same two beats as the deck. *What it is* (this table, plus "for an agency," "how much of you it takes" and "what changing it looks like" from Module 3 of the Outline). *Spot it* (where you see it, what it sounds like, the trap, the test). The result screen deep-links to the lesson for the diagnosed level.

### Screen 6 — Save and share
- Save to the producer's profile or journal
- Optional: share with my leader (producer chooses each time)
- "Reply to Monday Mastermind with Step · Level · Proof" while the Mastermind is the launch channel
- At 48 hours: "Did you do the proof?" Y / N, plus one line: "What do you now believe about it?"

---

## Leader view

When a producer shares a result, the leader sees:

- Step · level · the producer's own words
- What that level is: Dilts' explanation and the plain sentence, from "Level explanations," so the leader and the producer are using the word the same way
- The size of change it is, so the leader does not expect a belief to move the way a skill does
- The kind of help to give, and the wrong fix to avoid
- The six one-on-one questions, bottom up, with the instruction "Stop climbing when the answer changes register"

1. Environment: "Where and when is this supposed to happen? What is in that slot now?"
2. Behavior: "Walk me through the last time you did it. What exactly did you do?"
3. Capability: "When they said that, what were your options? What went through your head?"
4. Beliefs & Values: "What do you believe happens on the other end when you do this? What does it cost you?"
5. Identity: "When you picture doing this every week, is that you?"
6. Purpose: "If this works, who is better off besides you?"

The leader does not see the 24 individual answers unless the producer shares them.

---

## Right-fix routing (v1: Steps 1, 3, 4)

Drafts. Lines in quotation marks credited to Randy are from his notes; everything else is a working suggestion to be confirmed.

| Step × Level | Route to |
|---|---|
| 1 · Environment | Thirty minutes blocked for My Goals, with the inputs gathered first (current book, average account size) |
| 1 · Behavior | Open My Goals today and complete the first section; accountability check |
| 1 · Capability | Guided My Goals walk-through: average account → activity math |
| 1 · Beliefs & Values | Connect the goal to daily activity. Evidence from producers who completed My Goals *(to be supplied)* |
| 1 · Identity | "I'm building a seven-figure book," plus the first completed Goals win |
| 1 · Purpose | "What's your number, and what is it for?" The ambition and mission page of the workbook, then My Goals |
| 3 · Environment | Perfect Day call block. List loaded the night before. Somewhere for service work to go |
| 3 · Behavior | One block kept this week, with the record; accountability |
| 3 · Capability | BSAS and 5-Layer training, then role-play against five different stalls |
| 3 · Beliefs & Values | Randy's question: "Would this help you be seen and heard, and increase the likelihood someone will email you back or take your call, because they now know who you are and what you stand for?" Then one 5-Layer sequence inside 48 hours |
| 3 · Identity | Do not argue with the identity ("I'm more of a networker"). Ask what it is for. A 5-Layer sequence to the twenty names they would most like to know *(bridge pending Randy's confirmation)* |
| 3 · Purpose | "Who is worse off this year because you didn't call them?" Name three. Call one |
| 4 · Environment | Pick the three clients with no open claim or renewal friction. Put the three asks on the calendar |
| 4 · Behavior | Three RHI asks scheduled this week |
| 4 · Capability | Who-they-know map, then the ask |
| 4 · Beliefs & Values | Honor "I don't want to impose." Then: "Who is protected by you staying quiet?" One ask, to the client most likely to say yes |
| 4 · Identity | "I'm just not comfortable asking." Sponsor first: this is part of taking care of clients, not a departure from it. One ask as proof |
| 4 · Purpose | Name the owner who would be better protected if introduced |

Steps 2, 5, 6, 7: run the full diagnostic and show the level, the wrong-fix warning and the kind of help. Show the right-fix pack as "coming soon" until the language bank and assets are mapped.

---

## Placement options (decide at build time)

| Option | Pros |
|---|---|
| Learning Center → "Stuck Diagnostic" | Clear training home. Matches the Mastermind tease |
| Dashboard widget when a KPI is soft | Catches the stall in the moment |
| My Goals / Opportunity empty states | Contextual to Step 1 and pipeline |

**Recommendation:** Learning Center first, Dashboard soft-prompt second.

---

## Data to capture

- Producer ID, timestamp
- Step selected
- Raw text (Screen 2), "already tried" text
- 24 responses by item ID (0 / 1 / 2)
- Six level totals
- First suspect, confirm question asked, confirm answer, final level
- Mask check fired Y / N, and the outcome
- Kind of help shown, actions assigned
- Shared with leader Y / N
- Proof completed Y / N at 48 hours, and the "what I now believe" line

Use anonymized phrases to grow the language bank.

---

## What this is, and is not

- **A structured way to hear yourself.** It is not a psychometric test and has not been validated. Say so on the first screen.
- **Check it against a human.** For the first cohort, compare the tool's level with the coach's own call for the same producer. Track agreement.
- **Review the items.** After the first 50 runs, look for statements almost everyone scores 2 (not earning their place) and levels that never come out lowest. Reword in `ll_common.py` first, then regenerate the workbook and worksheet so all three stay in step.

---

## Build sequence

1. Mastermind session runs with the paper worksheet (same 24 statements); collect results and new quotes
2. Compare paper results with the coach's call; adjust bands and wording
3. Bignition clickable prototype (Screens 1–5) for Steps 1, 3, 4
4. Wire deep links to existing Learning Center assets
5. Leader view and 48-hour proof tracking
6. Routing for Steps 2, 5, 6, 7 as the language bank fills

---

## Related

- [[Dilts Self-Diagnostic Build Plan]]
- [[Monday Mastermind — Dilts Stuck Diagnostic]]
- [[Logical Levels Mini-Course — Outline]] (Module 9 is the paper version of this tool)
- [[Logical Levels — Dilts Sources]]
