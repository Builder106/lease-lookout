# Redesign plan: the tape walk

A plan for a full neobrutalist redesign of leaselookout.com for college students renting off campus, from the day they sign a lease to the day the deposit comes back. Cut down on 26 Dec 2026: the first version did too much, with a five-room practice tour in front of the real walkthrough and a list of extra features behind it. Sections 5, 6, 9 and 10 describe the shorter version. The research, the art direction and the apartment model still stand.

The one-room home page is built on the topic branch. The Concept Card and System below replace the floor plan sections of `DESIGN.md` when the walkthrough itself is restyled.

## 1. What the site is for

LeaseLookout helps renters get their security deposit back. The working path today:

1. **Move in:** the public walkthrough (`/walkthrough`) records each room with dated photos, described on the device when the browser can, in the cloud otherwise. Nothing is stored on our servers.
2. **Know the deadline:** Connecticut gives the landlord 21 days after move-out, Massachusetts 30 days plus a sworn itemized list (`rules/`, still draft-unverified).
3. **Check a deduction:** paste a cleaned copy of the landlord's letter and compare each charge with the rooms already recorded.
4. **Lease check:** Connecticut only, invite-only, every flag tied to a statute.

Demand letters and the small claims packet are planned but blocked on legal-aid review, so the site must not promise them.

The site has two jobs, at two moments in a student's lease year:

1. **Signing (fall to spring):** help a student understand what they are about to sign before they sign it: who pays if a roommate stops paying, how long they pay for, when the renewal notice is due, what a parent guarantor is agreeing to, and which clauses won't hold up anyway. Then get the showing's promises and the unit's condition in writing.
2. **Moving in (August):** get the student to start a move-in record on their phone before their stuff covers the floor, and make that record easy to keep, share with roommates, and use months later when a deduction letter arrives.

Signing is probably when students first go looking for help, so it is likely how most of them will find LeaseLookout (an assumption to check against real traffic). Move-in is where the product does its most valuable work. The site has to carry a student from the first moment to the second. Privacy, legal notes and source code are supporting material.

The audience is off-campus college renters in New England, mostly 18 to 22, often on a first lease, often splitting one deposit with roommates on a joint lease. At signing they are in a group chat, comparing listings, under pressure to commit early. At move-in they are standing in an empty unit with patchy Wi-Fi. Parents are a likely second audience, since they often co-sign or guarantee the lease and pay the deposit (an assumption to test with users).

The 2026-11-25 pivot moved the product away from lease reading because tenants rarely have leverage at signing. This plan keeps that lesson. At signing the site doesn't offer negotiation tactics. It explains what the student is agreeing to, tells them some clauses are void whatever the lease says, and tells them they don't have to rush.

## 2. Review of the current site (28 Nov 2026)

What works:

- The promise is clear and honest. "Before you unpack, make a record" names the moment and the action.
- No account needed, records stay in the browser, the code is public. Those are real trust signals for a generation that assumes apps sell their data.
- The walkthrough is already an emergent structure: rooms are the navigation and every photo pins to a room.
- One owned color (Lookout Pink) with ink and paper is a sound base.

What holds it back with this audience:

- The homepage is the default skeleton: navbar, hero, five stacked sections, footer. The 01 to 04 numbered steps and three identical boxed clause cards are template parts.
- It explains instead of showing. The hero image is an abstract stack of grey sheets. A student never sees an apartment, a scuff, or their own phone until they click through.
- The neobrutalism is timid: 2 px lines, 4 px shadows, small grey body copy. It reads as careful SaaS with a pink accent, not as a brand with a point of view.
- The Connecticut lease invite appears twice. For a student in Massachusetts it is noise, and it pulls focus from the walkthrough.
- A student about to sign gets very little. The lease check is invite-only and Connecticut-only, and three clause cards on the homepage are the only public help before signing.
- Nothing is social. There is no way to bring roommates or a co-signing parent in, though the lease and the deposit are usually shared.
- The walkthrough opens on a deposit form beside a dollhouse model seen from above. On move-in day a phone shows one wall at a time, and the walkthrough should match that.

## 3. Research

### Deposits and renters

- Zillow's 2023 renter survey: 43% of renters who moved out of a previous rental got their whole deposit back and 22% got none. Of those who took move-in photos or video, 56% got it all back, against 40% of those who didn't. Taking photos was the most common way to document a unit, but only 36% did it. [Zillow Research, Apr 2023]
- Zillow's 2024 report found a smaller gap: 76% of photo-takers got at least some money back, against 70%. Documentation helps; it is not a guarantee, and the site should say so. [Zillow CHTR 2024]
- UK students, 2025: 15% of those who paid a deposit struggled to get it back, and many were charged for damage that predated their tenancy. [Save the Student 2025]
- On a joint lease, the landlord holds one deposit for the whole unit, can deduct for damage no matter which roommate caused it, and usually returns one check after the last person leaves. Roommates split it among themselves. [cohabby, valapoint, tenant-rights.com]
- Deposit stories spread on TikTok. One renter's warning to "ALWAYS take pics" after a $40.96 check on a $500 deposit drew more than 5.3 million views. "Receipts" is how this audience already talks about proof. [Daily Dot]

### How Gen Z rents

- Listing sites still dominate the search (85% of renters), but the youngest renters use Instagram, YouTube and TikTok more than anyone. Gen Z renters are 32% more likely to lease sight unseen and 42% want unit-specific 3D tours. [Apartments.com, Q4 2025]
- 86% of Gen Z and millennial renters have delayed a milestone because of housing costs. For them, a lost deposit is real money. [Apartment List, State of Renting 2026]
- Six in ten Gen Z and millennial renters say the "vibe" of a listing matters. [Multifamily Dive]

### Signing season

- In many college towns, signing starts in the fall for the following August. UW-Madison students reported landlords setting re-signing dates as early as October. [Badger Herald]
- Preleasing near major universities reached 58.6% by February for the 2026-27 year, about six months before most leases began, which pushes students to commit after one tour. [GradGuard]
- WVU's Student Legal Services attorney: "The biggest misstep I see students making is jumping into a lease too early." His advice is that there is no rush. [WVU Today, Oct 2024]
- Traps that recur in student leases (from tenant guides, not surveys):
  - a 12-month lease for a 9-month school year
  - joint liability, so each roommate owes the whole rent and the whole damage bill
  - an auto-renewal whose notice is due 60 to 90 days before the lease ends, often over summer break
  - a parent's guaranty that covers the whole unit's rent, or extends through renewals

  [readyourlease.ai, Blueground citing Redfin]
- The repo's rules already cover the money questions a student meets at signing: the deposit cap, non-refundable deposits, move-in and application fees, late fees, and in Connecticut the walk-through right (`rules/ct/`, `rules/ma/`, all draft-unverified). Joint liability, auto-renewal, lease length and guarantor scope are not in the rules, because they are usually legal. The site can explain them in plain words as things to read for, but it can't call them illegal or cite a statute for them.

### Real estate already has the ritual

Buyers of new homes do a **blue-tape walkthrough** before closing: they walk every room, stick blue painter's tape on each flaw, photograph each one, and write a punch list. If a flaw is out of reach, they tear the tape into an arrow. At the final walk they pull each strip and check the spot. [Homes.com, Clever Real Estate]

Renters rarely get this ritual, even though their money depends on the same evidence. In Connecticut, the first market, it is already a right: since January 2024 a landlord must offer a walk-through before the tenant moves in, and may not keep any part of the deposit for a condition noted on its checklist (Conn. Gen. Stat. § 47a-7c, in `rules/ct/inspection.json`, still draft-unverified). Students may not know to ask for it. The concept below gives every renter that walk, whatever their state requires.

### Neobrutalism in 2026

- Defined by high contrast, blocky layouts, flat bold color, thick borders, hard unblurred shadows and type as the focal point. NN/g's guidance: limit the palette to two or three bold colors, check contrast, keep generous whitespace, signal interaction plainly, and keep hierarchy through size. [NN/g]
- It has narrowed to challenger brands, creator products, events and developer tools. Figma dropped its outlines in 2024, and Gumroad's homepage no longer uses the hard shadows it is famous for. Feastables still does. [Gleam Studio, ThePlusAddons]
- FlowFest 2025 won an Awwwards Site of the Day (7.36) with sticker-style type and tilted labels, on a cream ground this brand can't use. [coroboros award research]
- Live references checked: FlowFest (tilted sticker labels, outlined display type) and Feastables (chunky outlines, and an email modal on arrival that a trust product should never copy). Screenshots are in `docs/inspiration/neobrutal/`, which git ignores.

For LeaseLookout, the style works where its rawness stands for something physical: the renter's rough, hand-placed evidence against a landlord's tidy spreadsheet. Every thick line and hard shadow below has to stand for a real thing in the apartment.

## 4. Concepts

| | A. The tape walk | B. The house group chat | C. Two dates |
|---|---|---|---|
| Territory | real estate practice | student culture | formal system |
| Idea | Renters get the tape real estate already uses: pink tabs on the lease before they sign, pink tape on every scuff when they move in | The site is the roommates' group chat for one lease year, from signing to splitting the deposit check | The page is split by one hard seam: move-in day on the left, the return deadline on the right |
| Anchor | the "sign here" flags stuck to closing papers, and the blue-tape walkthrough buyers do before closing | joint leases hold one deposit for the whole unit | deposit law turns on two dates (move-in, deadline) |
| Signature | tap a clause or a scuff: tape slaps on and smooths flat | messages arrive as you scroll; the landlord's letter lands in the chat | drag the seam to walk a room from August to May |
| Structure | the site is one student unit with its lease on the kitchen counter; you move from the lease to each wall; one unit is a lease tab or a room | one chat thread; scroll through months; one unit is a message | one split screen; drag or scroll the seam; one unit is a room pair |
| O / F / Fe / P / S / Warmth | 4 / 5 / 4 / 3 / 5 / 4 | 3 / 4 / 4 / 4 / 4 / 5 | 3 / 4 / 5 / 3 / 4 / 2 |

Portability is scored lower-is-better. Warmth is added because this is a mission product.

**Pick A.** It comes from real estate's own world, gives the neobrutal style a physical reason (tape is flat, bright, rough-edged and casts a hard shadow), and turns the product's core action into the signature. B is warmer but chat-bubble landing pages are common enough to fail the swap test. C is cheap to build but cold, and close to the "clock" idea already set aside.

**How signing fits.** Real estate uses tape at both ends of a deal. Closing papers usually come with "sign here" flags stuck to their edges, and buyers tape the house before they close. LeaseLookout puts pink tape at both ends of a student's lease year, with one gesture. Before signing, pink tabs stick out of the lease, each pointing at a clause to read before the signature line. At move-in, the same tape goes on the walls. The tab is shaped like the arrow buyers tear from tape for flaws they can't reach, so the lease and the walls share one mark.

**Taken from the runners-up:** B's group chat becomes the share step: send a lease tab to roommates and whoever is co-signing, and send the move-in walk at the front door. C's two dates (move-in day, return deadline) become the door's two numbers.

**Swap tests.**
- Genre: a home inspection company could use tape. The twist only LeaseLookout owns is the renter's version of a buyer's ritual, in the renter's color, tied to the deposit statute. Portability 3, honestly scored.
- Owner's other sites: Piano Tool circles notes in pencil. To keep the two apart, the tape walk never uses hand-drawn circles, scribbles or underlines; every mark is a physical strip of tape. No textile or patchwork ideas (MicroMatch). The old LeaseLookout map pins are replaced by tape.

## 5. Concept card

```
Idea:        Home buyers put tape on every flaw before they close. LeaseLookout
             gives renters the same roll of tape on move-in day.
Signature:   tap a flaw and a strip of pink tape slaps on beside it.
Emotion:     "Ten minutes, and they can't pin it on me."
Motion verb: slap: a fast landing with a small overshoot.
Screenshot:  an empty living room in ink, one pink strip by a scuff, two dashed
             outlines waiting.
Rule:        one job per screen, and one button that moves you on.
```

## 6. Structure

| Route | The one job | What is on it |
|---|---|---|
| `/` | show the idea | one sample room with three flaws, one taped already; one sentence; one button into the real walk. The lease check invite folds away in the footer |
| `/walkthrough` | pick a room | the room list with what is done. No 3D apartment, no deposit form, no letter box |
| `/walkthrough/[room]` | record a room | take a photo, tap each flaw to tape it, go to the next room. The note is optional. The law text and the photo processing details sit behind one link |
| `/walkthrough/done` | keep the record | the deposit amount and the two dates, asked for once there is something worth protecting |
| `/letter` | check a charge | paste the landlord's letter and compare it with the record |
| `/privacy`, `/login` | plain pages | the same type and colors |

The sample room is not a place to visit. It has no address of its own, no tabs and no next room.

Photo processing has to be described exactly. LeaseLookout never stores photos, but when a phone can't describe a photo itself, the photo goes to Google's Gemini API. So the site can say "We never store your photos" and can't say "Your photos stay on your phone".

## 7. Art direction system

### Palette

| Role | Light | Dark | Meaning |
|---|---|---|---|
| Wall | `#FFFFFF` | `#111111` | the ground: rental white |
| Ink | `#0E0E0E` | `#F2F2F2` | text, borders, hard shadows, the landlord's charges |
| Tape pink | `#FF2E88` | `#FF4D9E` | the renter's marks: tape, primary buttons, recorded rooms |
| Concrete | `#EBEBEB` | `#1E1E1E` | floors, quiet surfaces, untaped room labels |
| Graphite | `#5E5E5E` | `#A8A8A8` | secondary text |
| Stamp orange | `#FF7A00` | `#FF8A1F` | camera date stamps, inside photos only |

Pink is kept because the concept now gives it a reason: fluorescent pink tape is a real product, and pink still means "the renter's side". Contrast (AA): ink on pink is 5.5:1, so small text on tape is fine. Pink text on white is 3.5:1, so pink is used for text only at large bold sizes. Stamps are decorative copies of a date that also appears as real text.

No blue (pink with baby blue reads as a gender reveal), no cream, no gradients.

### Type

| Role | Face | Setting |
|---|---|---|
| Display and body | Archivo (Google, variable width and weight) | headlines at width 125, weight 900, tracking -0.03em, leading 0.9; body at width 100, weight 400, 17 to 18 px, leading 1.5 |
| Writing on tape | Shantell Sans (Google, marker handwriting) | labels and tape notes only, weight 600, 15 to 20 px |
| Date stamps | DSEG7 Classic (OFL, self-hosted) | stamps inside photos only, always backed by a real date in text |

One family does the reading. The marker face appears only on tape, so it always means "the renter wrote this". This replaces Bricolage Grotesque and JetBrains Mono.

### Shape and material

- Square corners everywhere. Borders are 3 px ink.
- Hard shadows fall 6 px down and right with no blur.
- Tape is the only thing with a rough edge: torn ends drawn in Glaxnimate, 92% opacity so the wall shows through like real tape, rotated -5 to 5 degrees from a seed per item so the angles never change between visits.
- Pressing a button collapses its shadow as the button moves into it. That is tape being smoothed down, and it is the one press treatment across the site.
- A bordered box appears only around a physical thing: a photo, a charge slip, a note.

### Grid and rhythm

12 columns on desktop, 4 on phones, with the gutter as the outer margin. Two strong lines: column 1 (photos) and column 8 (text). Each room is a full viewport on desktop and a full screen on phones. The door is the one room that breaks the rhythm: it is taller and carries the dates, the payoff and the share step.

### Motion

GSAP only, on its ticker. The old `motion` dependency goes with the old hero.

| Moment | Ease | Duration |
|---|---|---|
| tape slap | `back.out(1.6)` | 0.28 s |
| smoothing flat (shadow collapse) | `power2.out` | 0.18 s |
| peel (moving out, pulling tape) | `power3.inOut` | 0.5 s |
| next wall | `power3.out`, horizontal push | 0.6 s |
| stamp print | `steps(4)` | 0.24 s |

Stagger is 40 ms. Idle: one torn tape end lifts and settles by about two degrees, slowly, on the visible room only, and stops off screen. Motion plays for every visitor.

### Voice

Write like an older friend who has done this before: short, direct and on the renter's side. Skip borrowed slang and emoji in the interface, and never promise an outcome.

- Lease entry: "Before you sign here, read here." / "Five tabs to read before the signature line. There's no rush: lots of students sign too early and regret it."
- Lease tabs, as marker notes on the tape (plain words; tabs without a rule never call a clause illegal):
  - joint liability: "If one roommate stops paying, the landlord can ask any of you for all of it."
  - lease length: "Twelve months of rent for nine months of school. Read the sublet clause."
  - renewal: "Renewal notice due 60 days before the end. That lands during finals or summer."
  - guarantor: "Whoever co-signs may be covering the whole unit. Send them this page."
  - deposit and fees: the state's cap and fee rules, quoted from `rules/` with the statute
  - the showing: "Promised a fix on the tour? Get it written into the lease before you sign."
- Move-in entry: "Buyers tape every scuff before they close. You get the same walk." / "Pink tape on every scuff, stain and wobbly handle. A dated photo of each. Ten minutes, before the boxes come in."
- On a strip: "scuff, already here"
- Door: "Your deposit: $1,450. Connecticut gives your landlord 21 days to return it." / "One lease, one deposit, four of you. Send the walk to the group chat."
- Always visible near the start button: "Not a lawyer. Your photos stay on your phone."

## 8. Assets

Blender runs on the Mac with Metal, from scripts in `scripts/blender/` so every asset can be rebuilt. Glaxnimate handles every 2D piece.

| Asset | Route | Notes |
|---|---|---|
| Unit 2, one still per room, light and dark | Blender | see section 8a |
| Flaw coordinates | Blender | each flaw is an empty projected with `world_to_camera_view` into JSON, so tape anchors line up with the render at every crop |
| Tape roll | Blender | for the OG image and the 404 |
| Tape strips (6 tear shapes) and a torn tape arrow | Glaxnimate | the arrow is the buyers' trick for out-of-reach flaws; used on ceilings |
| Charge slips | Glaxnimate | the landlord's May charges for the door payoff, drawn in ink |
| Wordmark and icons | Glaxnimate | "LeaseLookout" with a strip of pink tape across "Lookout". Replaces the watchtower everywhere: header, favicon, Apple touch icon, email logo. The compact icon is the tape strip alone |
| Sample lease on the counter | Blender | a stapled lease on Unit 2's laminate counter, closed and open; only the paper and counter are rendered, the clause text on screen is real HTML set in the type system |
| Arrow tabs | Glaxnimate | the "sign here" flag shape cut from tape, for the lease edge; the same arrow marks out-of-reach flaws on walls |
| OG images | Blender + type | two: the lease with its tabs (signing season) and the entry wall with tape on the scuff (move-in) |

## 8a. The apartment model

**Line weight fix (26 Dec).** Blender multiplies the scene's line thickness by the line style's, so the first renders drew lines meant to be 3.5 px at about 12 px, and wide shots at about 21 px. The script now sets the weight once: 6 px in portrait and 5 px in landscape. All five rooms were rendered again. The living room is the sample room; the others are kept as small pictures for the room list.

Decision (28 Nov): rebuild on `scripts/blender/apartment.py`, improve it, and draw it in the site's own style so it can't pass for stock 3D.

What the current script is: a generic one-bedroom built from boxes (sofa, TV, plant, rug), a white card-model look with grey furniture, a soft sun, low cut-away walls, and one isometric camera. The units, the per-room floor and anchor naming, and the GLB export are worth keeping. The layout, furniture and lighting are not.

**A real student unit.** Unit 2 becomes the second floor of a New England triple-decker, a house type common in New England cities and college towns:

- a long floor plan: the front parlor with the three-sided bay window over the street, a hallway, three bedrooms (three names on one joint lease), one bathroom, and the kitchen at the back with the door to the stacked rear porch
- old-house parts students actually meet: cast-iron radiators under double-hung windows, tall baseboards, strip oak floors, a pedestal sink and subway tile, a laminate counter and an old gas range
- a furnished student unit: the landlord's bed frames, desks and dressers in each bedroom, because those are on the deposit too. No tenant belongings; it is move-in day
- the flaws are modelled on purpose and named: a scuffed hallway wall, nail holes in bedroom 2, cracked grout by the tub, a chipped counter edge, a stain on the parlor floor, a dented door frame, a hanging cabinet door, a missing outlet cover, and a ceiling water stain that needs the torn tape arrow

**The site's style, in 3D:**

- *One palette.* Every material uses a site token: wall `#FFFFFF`, concrete `#EBEBEB`, graphite `#5E5E5E`, ink `#0E0E0E`. Surfaces differ by value and by ink pattern (floor strips, tile joints, sash bars), never by hue. Pink never appears in a render: the tape is added live in the browser, so it can animate and so the only pink on screen is the renter's.
- *Ink lines.* Line Art draws every edge in ink at a weight that comes out at the UI's 3 px border in the delivered image size.
- *The UI's shadow.* One sharp sun, placed so every shadow falls down and to the right at the same angle as the 6 px button shadow. Shading is flat: a lit tone and one shadow tone per material, no gradients. The room and the buttons look lit by the same light.
- *Flaws as ink marks.* Scuffs, cracks and stains are drawn in Glaxnimate as ink and graphite marks and applied as decals, so they read at phone size and share the line quality of the 2D art.
- *A phone's view.* Room stills use eye height (1.5 m), a 26 mm phone lens with straight verticals, and 4:5 and 16:9 crops. The date stamp and tape are added on the page.
- *Night version.* Each room also renders with the dark tokens (walls `#1E1E1E`, lines `#F2F2F2`) for dark mode.

**Outputs:**

- per-room stills, light and dark, two crops, as AVIF with WebP fallback
- `flaws.json`: each flaw's id, room, label, and position in every crop, from `world_to_camera_view`
- the lease on the kitchen counter, closed and open
- a rendered cutaway of the whole floor in the same style for the walkthrough's room picker and the punch list map, replacing the soft-lit dollhouse
- one look-dev still of the parlor goes first. Every later render is checked against it by eye, with the familiar parts (the bay window, the radiator) kept in frame

**Look-dev results (28 Nov).** `scripts/blender/unit2.py` builds the parlor; the marks come from `scripts/blender/marks/`. Renders take about 4 seconds each on the Mac. What the first passes taught:

- Thin trim pieces get two outlines and turn solid black. Windows are one frame plus a meeting rail, radiator columns are drawn lines on one block, and there is no picture rail.
- Only objects that sit in the room (the radiator, window stools) cast shadows. Shadows from walls, casings and rails crossed the floor as stray stripes.
- Tape goes beside a flaw, never over it. A photo where the tape hides the stain proves nothing, and the blue-tape practice puts the strip on or next to the flaw so it stays visible.
- Drawn lines need a color per theme. Dark mode uses graphite floor boards (white was too loud) and dark radiator grooves.
- Shading has three tones per material: lit, a form tone where the surface faces away from the sun, and a cast-shadow tone where something blocks it. In light mode the cast shadow is solid ink, so a mantel or radiator gets the same heavy bottom-right edge as a UI button.
- The sun travels along (0.5, 0.6, -0.5), so anything standing off a camera-facing wall throws its shadow down and to the right at 45 degrees, the 6 px by 6 px button offset.
- The parlor got a decorative mantel, common in triple-decker parlors, because an empty room had nothing that showed the shadow clearly.
- Holes and cast shadows stay darker than the walls in both themes. Dark mode can't use the UI's light shadow color in 3D, because a light shadow reads as a light source.
- Glass is white (daylight) in light mode and near-black in dark mode.

**All rooms (28 Nov).** `scripts/blender/unit2.py` now builds six shots as separate sets: parlor, hall with the front door, kitchen, a close-up of the lease on the kitchen counter, bathroom and bedroom 2. Each renders in both themes at 4:5 (62 degree lens) and 16:9 (80 degree lens), in about 40 seconds for all 24 frames. `flaws.json` holds every flaw (and the lease) with its position in each crop; every flaw is in frame in every crop. Lessons from this pass:

- A sun frontal enough to give walls short, button-like shadows throws long shadows across floors. Only upright surfaces take cast shadows now; floors, counters and tabletops stay clean, which also matches the UI, where shadows fall on the page you face.
- Large objects against a wall (the fridge) and door leaves don't cast shadows. Their shadows read as gaps or black slabs.
- Doors seen edge-on in the hall are flush; panelled doors there turned into ink masses. The front door keeps its panels, deadbolt, chain and peephole.
- Landscape frames use lighter lines (4.6 px at 1920) because they hold more of the room.

The 2D kit is in `design/tape-walk/2d/`: six torn tape strips, the arrow tab, the landlord's charge slip, the tape icon and a tape strip sized for the wordmark. The wordmark itself stays live text in Archivo with the strip behind "Lookout", so it needs no outlined font. The whole-floor overview is a rendered cutaway (`floor` shot in `unit2.py`) rather than a GLB: the flat ink materials are shader nodes that don't survive a glTF export, and a transparent still in both themes keeps the look identical to the room shots. `flaws.json` holds each room's center for placing labels. Not done yet: flaw positions on the plan, which need each room's offset in the shared plan.

## 9. Product changes

In this version:

1. **Tape on the photo.** After a photo, the renter taps each flaw to put tape on it. Positions are stored with the photo in IndexedDB, so the record points at something instead of "kitchen, general".
2. **Deposit and dates move to the end.**
3. **The deduction letter gets its own page.**
4. **The 3D apartment goes.**

Parked until people using the short version ask for them: the signing-season lease pages, showing mode, calendar export, the roommate copy, the punch list export and re-shooting each spot at move-out. The sample lease also still needs legal-aid review.

## 10. Build order

| Step | Work | State |
|---|---|---|
| 1 | Apartment renders and tape art | done, lines fixed 26 Dec |
| 2 | Colors, fonts, tape and buttons | done |
| 3 | One-room home page | built 26 Dec, on the topic branch |
| 4 | Room list and room pages: camera, tape on the photo, next room | next |
| 5 | Deposit and dates at the end; the letter page | |
| 6 | Privacy and login in the same style | |
| 7 | QA on a production build, then the AA accessibility audit and copy review last | |
| 8 | `staging`, then `main` after the pre-push checks pass | |

## 11. Genericness check

- The home page is one room you can touch. No navbar, stacked sections or feature cards.
- Thick ink lines are the apartment, pink is only ever the renter's tape, and a button's shadow collapsing is tape being pressed flat.

## Decisions

1. **Apartment script** (28 Nov): reuse `scripts/blender/apartment.py`, improve it, and match the site's art style (section 8a).
2. **Mark** (28 Nov): the tape wordmark replaces the watchtower. The home page uses it now; the other pages follow in steps 4 to 6.
3. **Lease pages** (28 Nov): clause pages stay private until legal-aid review. Parked on 26 Dec.
4. **Scope** (26 Dec): one sample room, then the camera. Everything else waits or gets its own page.

## Sources

- Zillow Research, "Rental conditions, inspections, neighborhoods, and plans to move" (Apr 2023): https://www.zillow.com/research/rental-conditions-inspections-neighborhoods-and-plans-to-move/
- Zillow Research, Consumer Housing Trends Report 2024, renters: https://www.zillow.com/research/renters-housing-trends-report-2024-34387/
- Save the Student, National Student Accommodation Survey 2025: https://www.savethestudent.org/money/surveys/national-student-accommodation-survey-2025.html
- Apartments.com, renter search survey Q4 2025: https://www.apartments.com/grow/learning-center/renter-search-survey-q4-2025
- Apartment List, State of Renting 2026: https://www.apartmentlist.com/research/state-of-renting-2026-report
- Multifamily Dive, social media and renters: https://www.multifamilydive.com/spons/your-next-prospect-is-still-scrolling-3-steps-to-drive-roi-from-social-ad/829878/
- Cohabby, roommate security deposits: https://cohabby.com/blog/roommate-security-deposit/
- Daily Dot, landlord deposit stories on TikTok: https://dailydot.com/landlord-security-deposit-alleged-scam-tiktok
- Homes.com, blue-tape walkthrough: https://www.homes.com/learn/blue-tape-walkthrough/
- Clever Real Estate, new construction walkthrough checklist: https://listwithclever.com/wp-content/uploads/Final_Walkthrough_Checklist_New_Construction.pdf
- Nielsen Norman Group, Neobrutalism: https://www.nngroup.com/articles/neobrutalism/
- Gleam Studio, Neo brutalism in 2026: https://www.gleamstudio.design/blog-post/neo-brutalism
- ThePlusAddons, brutalism web design examples: https://theplusaddons.com/blog/neo-brutalism-web-design/
- coroboros, award-winning websites 2025 to 2030: https://github.com/coroboros/research/blob/main/articles/award-winning-websites-2025-2030/award-winning-websites-2025-2030.md
- Badger Herald, lease signing season at UW (Oct 2021): https://badgerherald.com/news/2021/10/05/lease-signing-season-is-already-approaching-at-uw-leaving-many-students-frustrated/
- WVU Today, "there's no rush" (Oct 2024): https://wvutoday.wvu.edu/media-center-blog/2024/10/21/expert-pitch-in-college-lease-signing-season-wvu-attorney-tells-students-there-s-no-rush
- GradGuard, questions before your first off-campus lease: https://gradguard.com/blog/15-questions-to-ask-before-signing-your-first-off-campus-lease
- readyourlease.ai, student off-campus housing rights: https://www.readyourlease.ai/guides/student-off-campus-housing-rights
- readyourlease.ai, guarantors and co-signers: https://www.readyourlease.ai/guides/lease-guarantor-and-co-signer
- Blueground, renting as a college student: https://www.theblueground.com/blog/navigate-your-lease/how-to-rent-apartment-college-student-credit-score/
