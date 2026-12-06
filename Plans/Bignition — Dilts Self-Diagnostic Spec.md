# Bignition — Dilts Self-Diagnostic Spec

**Product:** Online self-diagnostic for commercial producers  
**Home (recommended):** Learning Center entry + soft entry from Dashboard when a Step KPI is off  
**Engine:** Same as Monday Mastermind — 7 Steps situation → Dilts language diagnose → Step-level intervention → 48-hour proof  

Mastermind ships first to harden language. This spec is the productization path.

---

## User story

As a producer, when I’m stuck on a 7 Steps action, I can open Bignition, run a short self-diagnostic, and get a clear Step + Dilts level + next actions that match that level — without waiting for a coaching call.

As a leader, I can see that my producer diagnosed “Step 3 · Identity” so I stop sending more scripts and coach identity + proof instead.

---

## Flow (v1)

### Screen 1 — Pick the Step
“Which of the 7 Steps are you stuck on right now?”

1. Goals  
2. Differentiation (Wedges)  
3. Prospecting & appointments  
4. Warm introductions (RHI)  
5. Pre-call strategy  
6. Selling with The Wedge  
7. Retention / written service plan  

Optional: show last KPI hint (“Call activity is low — often Step 3”).

### Screen 2 — Raw language
Text area: “In your own words, why isn’t this happening?”  
Optional: “What have you already tried?”

### Screen 3 — Confirm (adaptive, 1–2 questions)
System cue-scores Behavior / Capability / Beliefs / Identity from language, then asks the diagnostic question for the top candidate(s), bottom-up.

Examples:
- Behavior candidate → “Do you already know how to do this, and believe it works?”  
- Capability candidate → “If you had a proven playbook and drilled it, would you do it this week?”  
- Beliefs candidate → “What would have to be true for this to be worth it?”  
- Identity candidate → “Who would you have to become for this to feel natural?”

### Screen 4 — Result
- **Stuck Step**  
- **Dilts level**  
- **Evidence quote** (snippet of their language)  
- **Wrong fix warning** (e.g. “More scripts won’t fix Identity”)  
- **Right-fix pack** (≤3 actions) with deep links into Bignition assets for that Step  
- **48-hour proof** checkbox / calendar / task create  

### Screen 5 — Save + share
- Save to producer profile / journal  
- Optional: notify leader  
- “Reply to Monday Mastermind with Step · Level · Proof” (while Mastermind is the launch channel)

---

## Intervention routing (v1 — Steps 1, 3, 4 only)

| Step × Level | Route to |
|---|---|
| 1 · Behavior | Block 30 min for My Goals today; accountability check |
| 1 · Capability | Guided My Goals walkthrough (avg account → activity math) |
| 1 · Beliefs | Evidence: producers who completed Goals → activity lift |
| 1 · Identity | Reframe: “I’m building a 7-figure book” + first Goals win |
| 3 · Behavior | Perfect Day call block + remove-choice triggers |
| 3 · Capability | BSAS / 5-Layer training + role-play assignment |
| 3 · Beliefs | Booked-appointment evidence + reframe cold outreach |
| 3 · Identity | “Trusted advisor who initiates” + one booked meeting proof |
| 4 · Behavior | Schedule 3 RHI asks this week |
| 4 · Capability | Who-they-know map tool + ask script |
| 4 · Beliefs | “Impose” reframe + RHI success stories |
| 4 · Identity | Comfort = identity; redefine + one ask proof |

Steps 2, 5, 6, 7: show “coming soon” diagnosis with generic level fix until bank is filled.

---

## Placement options (decide at build time)

| Option | Pros |
|---|---|
| Learning Center → “Stuck Diagnostic” | Clear training home; matches Mastermind tease |
| Dashboard widget when KPI soft | Catches stuck in the moment |
| My Goals / Opportunity empty states | Contextual to Step 1 / pipeline |

**Recommendation:** Learning Center v1 + Dashboard soft-prompt v1.1.

---

## Data to capture

- Producer ID, timestamp  
- Step selected  
- Raw text  
- Diagnosed level + confidence  
- Actions assigned  
- Proof completed Y/N at 48h  

Use anonymized phrases to grow the language bank.

---

## Build sequence

1. Mastermind episode runs; collect more quotes  
2. Static decision tree validated  
3. Bignition clickable prototype (Screens 1–4) for Steps 1·3·4  
4. Wire deep links to existing Learning Center assets  
5. Leader visibility + proof tracking  

---

## Related

- [[Dilts Self-Diagnostic Build Plan]]
- [[Monday Mastermind — Dilts Stuck Diagnostic]]
