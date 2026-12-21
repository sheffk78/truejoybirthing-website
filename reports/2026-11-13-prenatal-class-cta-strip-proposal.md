# Prenatal-Class CTA Strip — Research & Proposal (TJB)

**Date:** 2026-11-13 · **Author:** Kit (research lane) · **Status:** PROPOSAL ONLY
**Constraint honored:** research/analysis only — no files in the site repo changed, no assets generated, nothing published. No logo/brand-mark work touched.

---

## 1. Current-state audit (verified, not assumed)

- **TJB has no prenatal-class page or cohort product.** Live sitemap (`sitemap-pages.xml`, 2026-11-13) lists ~40 main pages; zero class/enrollment pages. "Classes" appears only inside city-guide content (describing local providers) and pricing copy.
- **The class-analog offers that already exist:**
  1. **Birth Plan Confidence Session** — $250, 60–75 min live Zoom with Shelbi Kohler, pre-session intake, honest capacity framing ("5–8 sessions/month, because Shelbi reviews your plan before the call"), embedded 4-step scheduler (booking-truejoybirthing-production.up.railway.app).
  2. **Guided Birth Plan Walkthrough** — free, email-gated, ~60 min of short videos (positioned on the session page as "not a course — this is your plan").
  3. Homepage "What You Get" 3-card grid (PDF → Walkthrough → Session) with quiet text links, not buttons.
- **Existing CTA surfaces:** homepage hero (free PDF primary + "Or try the free app" secondary); mobile-only dismissible sticky app CTA (StickyAppCta.astro, birth-plan-template page only, shows at 40% scroll, hides over the PDF block, GA4+PostHog events); three-path ladder at the bottom of the session page.
- **Key metric (from brand INDEX §8):** site→app conversion = **1.18%** (Oct 2026).
- **Doctrine in force (tjb-city-conversion-module):** "The page earns the download by helping first. The app is the next practical step, not an interruption… avoid intrusive or generic CTA blocks."
- **Approved identity constraints:** cream `#FAF8F5`, lavender `#B9B7D4`/`#6E6C99`, rose `#D8A0C4`/`#B87AA0`/`#9A5E84`, sage `#A8B5A0`; serif Cormorant Garamond headings; watercolor illustrations only; rounded-xl cards; big-sister voice; no cartoony or pushy urgency.

**Conclusion of audit:** the "prenatal class" CTA strip should promote the *existing* ladder — the paid 1:1 session as the "class with a person" and the free walkthrough as the "class at your own pace" — rather than inventing a new product.

---

## 2. Market research — how competitors present class CTAs

| Source | Placement | Format | Urgency device | Price shown in CTA | Trust markers |
|---|---|---|---|---|---|
| Evidence Based Birth class (intuitivebirtheducation.com) | Repeated mid-page after benefits | Inline text-CTA "Register Here" repeated 4× down the page | Cohort dates + registration deadlines ("Registration Deadline: January 13") | Yes, $335/$355 tiers next to CTA | Instructor name + "Certified EBB Instructor", 6-families-per-class cap, HSA/FSA accepted, testimonial quotes at end |
| Saratoga Hospital course (coursestorm.com) | Dedicated class page, date cards | Session cards with per-session buttons ("Register") + waitlist links | Live seat counts per session ("only 1 seat left", "ONLY 5 AVAILABLE SEATS") | Yes, $45.00 at top | Instructor name, exact dates/times, hospital venue line |
| Mama Natural Birth Course (shop.mamanatural.com) | Course sales page | Product card + price + ratings up top | Social proof: 5.0, 805 reviews | Yes, $264 with installments | Instructor credentials on comparison page (CNM, IBCLC), 8 classes/10 hours structure |
| Babylist Health Classes | Help-center registration page | Class list w/ durations, single "register" path per class | None (free pilot) | Free | IBCLC-led, duration + outcome framing ("feel prepared and confident before your baby arrives") |
| Mum's the Word (boutique Lamaze-inspired) | Service page | Descriptive class section + contact CTA | None | Not shown | Named midwife-instructor, in-person format detail |

**Cross-cutting takeaways (ordered by fit to TJB):**

1. **Specific dates/capacity read as care, not pressure** — EBB's "6 families per class" and Coursestorm's live seat counts perform urgency honestly because the number is real and explains the limit. TJB already owns this fact ("5–8 sessions/month because Shelbi reviews your plan first") and it is currently buried three screens deep.
2. **Price inside the CTA area raises qualified clicks** — every paid-offer competitor shows price adjacent to the register button. Hiding $250 until the scheduler invites sticker-shock abandonment.
3. **The teacher's name is the trust asset** — EBB names the certified instructor; Coursestorm names the teacher under the title. TJB's version is stronger: Shelbi + "500+ families supported," already vetted copy on /about.
4. **Free-first ladders are the standard** — Babylist (free classes) and EBB (portal access tiers) both give a no-commitment step before payment. TJB's walkthrough is exactly this and should be the strip's secondary link.
5. **Repetition down the page, one consistent block** — EBB repeats one CTA style 4×; nobody scatters different formats. One strip, multiple placements is the pattern.

---

## 3. Refero design references (selected + rationale, auditable)

**Styles (visual direction):**

- **Radial — "sunlit ripples of reassurance"** (style id `56f19cef-b570-4d8e-8e6b-e0b08a739f73`, meetradial.com) — buttercream `#fefbed` + lilac `#ddc8e2` panels with calm, soft shadows; the palette is a near-twin of TJB cream/lavender. Take: soft full-warm panel with a single strong button, nothing neon.
- **Luffu — "technology in human light"** (style id `ebac7d63-37f9-43cd-8a50-96581c6ec223`, luffu.com) — stone-canvas + sage interactions, humanist serif display (ABC Arizona Flare) over quiet sans body. Take: warm serif headline over sans body copy, sage as the third accent — matches TJB's Cormorant-over-sans hierarchy.
- Rejected: OLIPOP / Mana (retail-loud, food-brand energy), Hims / Headspace (clinical-playful, off the watercolor register), Recess (periwinkle/neon, wrong temperature).

**Screens (strip patterns):**

- **Cycle get-started** (screen `75e3b43b-1d61-4444-a62c-b117a00ee11f`) — booking intent screen: centered, one prominent booking button + secondary help links, generous whitespace, no imagery clutter. Take: single clear action + escape-valve link.
- **Cal experts booking profile** (screen `9120c031-cb01-408d-8a1c-5de4c5f7d5d9`) — event-style card that puts host identity + session length + action on one surface. Take: "who you'll meet" belongs in the strip.
- **The Leap creator product card** (screen `c3ffb6d9-4c53-4867-b885-3a8f9a164c92`) — creator-led product CTA card: personal face, one promise, one button. Take: person-first conversion block.
- **Awwwards Academy course page** (screen `a9d8537c-2547-43eb-b6d0-d1a78b0b4acd`) — course detail with curriculum table and enroll zone; structural reference for the walkthrough/session ladder, palette-transfer needed.
- Palette-fit note: all screen patterns are neutral/white templates — the *pattern* transfers to TJB cream with lavender-600 primary button and rose-100 eyebrow; no pattern requires new imagery.

---

## 4. UX critique of current CTA surfaces (Nielsen heuristics, severity-tagged)

1. **HIGH — no strip surface on content pages.** Guide pages (what-is-a-doula, doula-cost, birth-support cities) carry zero class/session CTA; the only class analog is reachable via homepage card 3 or the session page. (Match between system and the real world / user intent peak missed.)
2. **HIGH — desktop sticky gap.** StickyAppCta is `md:hidden` (mobile only, birth-plan-template page only). City-guide traffic (131 guides, long-form, research mode) skews desktop and gets no persistent conversion surface. (Consistency and standards across breakpoints.)
3. **MED — price + capacity absent everywhere except deep on the session page.** Both are honest motivators; hiding them costs qualified clicks. (Visibility of system status / specificity.)
4. **MED — quiet text links on "What You Get" cards.** Underline links have low affordance vs. the site's established btn-primary/btn-accent roles; the most valuable card (03, session) has the weakest CTA treatment. (Recognition over recall; affordance.)
5. **MED — homepage hero leads with the PDF only.** The ladder's free→paid midpoint ("live help from a doula") is invisible on first paint; moms in the "I need a person" frame must self-discover it. (Flexibility: multiple need states not served.)
6. **LOW — trust row is app-centric** ("131+ city guides · Free app on iOS · 100% doula-founded") — doula-founded is the strongest item; the other two sell volume, not care.

---

## 5. RECOMMENDED STRIP (one design, three copy variants)

**Component:** `PrenatalClassCta.astro` (proposed name) — a full-width inline band.

**Where it goes (3 placements, one component):**
1. Homepage — directly below the "What You Get" grid (replaces nothing, adds the human-ladder).
2. Birth-plan-template page — above the walkthrough section.
3. High-traffic guides (what-is-a-doula, doula-cost, birth-support/[city]) — after the H2 answer block, roughly 60% scroll. NOT on the session page itself (already in buying context) and NOT inside FAQ (doctrine: no interruption CTA blocks).

**Structure (left → right):**

- **Left:** eyebrow in rose-600 uppercase small-caps → `BIRTH PREP · LIVE WITH A DOULA`; serif headline (Cormorant, charcoal, ~1.75rem) → headline copy variant below; body line naming specificity: "Your plan, your hospital, your questions — 60–75 minutes with Shelbi Kohler, birth doula (500+ families supported)."
- **Right (action cluster):**
  - Primary button (existing `btn-primary` lavender-600): **"Book a Confidence Session · $250"**
  - Secondary quiet link (rose-600 underline pattern from card 2 of homepage): **"Or watch the free walkthrough first →"**
- **Sub-row (small, gray, single line):** "5–8 sessions a month, so you get her full attention · Shelbi reviews your plan before the call · Not a lecture — bring your plan."
- **Imagery:** reuse the already-approved `/images/video-call-doula.webp` as a small rounded soft-edge thumbnail on the far left (only if the band is ≥2xl viewport; collapse to a clean two-row stack on mobile). **No new imagery, no new palette.**

**Copy variants (A/B/C for later testing — one recommended):**

- **A (recommended) — specificity-first:** "Want a real person to review your birth plan? Sit down with a birth doula, walk through it line by line, and practice the hard conversations before the big day."
- **B — problem-first:** "Reading about birth isn't the same as knowing what to say in the room. Practice the conversation with a doula before you're in it."
- **C — ladder-first:** "Start with the free walkthrough. When you're ready, review your plan live with Shelbi."

**Urgency rule (honest-only):** use the existing "5–8 sessions a month" capacity line — a true number with a reason. No countdowns, no fabricated seat counts, no "only 2 left!" — the market research (#2 takeaway) shows honest capacity is the persuasive form and it's the only kind this brand will ship.

**Dual-CTA rationale:** primary = paid session (reciprocity ladder endpoint), secondary = free walkthrough (doctrine: page earns the step). Matches the three-path ladder that already exists at the bottom of the session page; consistency beats novelty.

**Trust markers in-strip (all already-approved copy):** Shelbi's name + role; 500+ families; pre-session intake line; capacity line.

**Measurement:** reuse the dataLayer/PostHog pattern from StickyAppCta — `session_strip_view`, `session_strip_primary_click`, `session_strip_secondary_click`, plus per-placement `page_type`. Success check: lift in booked-session modal opens per 1k sessions on guide pages within 30 days of placement; benchmark the 1.18% app metric context but keep the strip's KPI separate (it sells the session, not the app).

**What NOT to do (brand guard, from JEFF-DESIGN-PREFS + BRAND-VOICE):**
- No blue/playable palettes, no new art, no cartoonish illustrations, no stock-photo babies.
- No countdown timers, fake scarcity, or exclamation-point urgency.
- No "enroll now" course-speak ("Get Empowered! Register Now!" energy is EBB's trick, not ours).
- No clinical jargon: say "class"/"session," never "prenatal education module."
- No hiding the price again — it invites the wrong click then a shock.

**Phase-2 (out of scope today, noted for Jeff's call):** desktop-sticky variant of the same strip (scroll-triggered, dismissible, mirrors StickyAppCta logic) for city-guide pages.

---

## 6. Sourcing trail

- Live site + sitemap: truejoybirthing.com (homepage, /birth-plan-confidence-session/, sitemap-pages.xml) — fetched 2026-11-13.
- Competitor pages: intuitivebirtheducation.com/evidencebasedbirth; saratoga-hospital.coursestorm.com (Spinning Babies class); shop.mamanatural.com + mamanatural.com comparison; healthbabylist.zendesk.com (Babylist Health Classes); mumstheword.biz (Lamaze-inspired).
- Refero styles: Radial `56f19cef-b570-4d8e-8e6b-e0b08a739f73`; Luffu `ebac7d63-37f9-43cd-8a50-96581c6ec223`. Screens: Cycle `75e3b43b-1d61-4444-a62c-b117a00ee11f`; Cal `9120c031-cb01-408d-8a1c-5de4c5f7d5d9`; The Leap `c3ffb6d9-4c53-4867-b885-3a8f9a164c92`; Awwwards Academy `a9d8537c-2547-43eb-b6d0-d1a78b0b4acd`.
- Brand constraints: `Kit/life/brands/True Joy Birthing/JEFF-DESIGN-PREFS.md`, `Kit/life/brands/TrueJoyBirthing/BRAND-VOICE.md`, `Kit/life/brands/TrueJoyBirthing/INDEX.md` (§8 metric), `src/styles/global.css` tokens (TJB palette), `SYSTEM/DESIGN-ACTIVATION-RULE.md`.

*End of proposal. Nothing was implemented, no assets generated, nothing published.*
