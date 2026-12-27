# Redesign plan: when the deposit doesn't come back

LeaseLookout helps renters in Connecticut and Massachusetts who have moved out and haven't got their security deposit back, or got only part of it. They answer a few questions. The site shows the date the money was due, what the landlord had to send by then, and the next thing to do.

This replaces the move-in walkthrough plan from November and December 2026, which is still in the Git history. Nothing here gets built until five renters have been interviewed ([renter-interviews.md](renter-interviews.md)). Their answers can change this plan or end it.

## Why the plan changed

The old plan asked people to photograph every room on move-in day, against a problem that might come up a year later. Few would do it, and it wouldn't help them much:

- In Zillow's 2023 survey, only 36% of renters took photos or video to document their unit.
- Of those who did, 56% got their whole deposit back, against 40% of those who didn't. In the 2024 report the gap was smaller: 76% against 70% got at least some of it back. Careful renters may also be likelier to take photos in the first place.
- A phone already dates its photos. The walkthrough kept them in one browser with no way to send them on.

A renter whose deposit is late has a reason to act today. That was the point of the 25 November pivot, and the redesign drifted away from it.

## What renters can already use

| Tool | What it does | What it leaves open |
|---|---|---|
| [Court Forms Online](https://courtformsonline.org/ma/forms/security-deposit-demand-letter-for-tenants-moving-out), from Suffolk University's LIT Lab | walks a Massachusetts renter through writing a demand letter | starts once you know you need a letter, at least 30 days after you leave |
| [CTLawHelp](https://ctlawhelp.org/tenants-rights-security-deposits) | explains Connecticut's rules, with a sample letter to fill in | you work out your own dates from the text |
| Connecticut Department of Banking | investigates complaints, and since 1 October 2026 can fine landlords | can't act when the landlord claims damage in good faith and itemized it in writing |
| Letter apps such as RenterShield, DepositGenie and DepositBack | write a letter, some for a fee | quality is unknown; no independent reviews turned up |

Letters are covered, so LeaseLookout won't write one. The open question is whether renters get stuck before the letter: they don't know if the landlord is late, whether the list they got is good enough, or who to go to. That is the gap this plan is for, and the interviews have to show that it's real.

## What the site does

One short check, with no account and nothing to upload.

1. Where was the apartment? Connecticut or Massachusetts.
2. When did the lease end? In Connecticut, also whether and when they gave the landlord a new address in writing.
3. What came back? Nothing, or part of it with or without a list of charges.
4. If there was a list: two or three yes or no questions about what was in it.

The answer is one page: the due date, what the law says the landlord had to send, and one next step with a link to the official form or legal-aid tool. A renter can copy it or save the date to their calendar.

### The law behind each answer

Read from the statutes on 27 December 2026. None of it has been reviewed by a lawyer.

| | Connecticut | Massachusetts |
|---|---|---|
| Due | 21 days after the tenancy ends, or 15 days after the landlord gets your new address in writing, whichever is later | 30 days after the tenancy ends |
| If they keep some for damage | a written statement listing the damage and the amounts | an itemized list sworn under penalty of perjury, with evidence of the cost such as bills or estimates |
| If they don't comply | liable for twice the deposit | lose the right to keep any of it if the list isn't provided in time; three times what's owed if they fail to return it |
| Not allowed | charges beyond unpaid rent or utilities, lock changes in some cases, and damage the tenant is responsible for | charges for reasonable wear and tear, or for damage already on the signed move-in statement |
| Source | [§ 47a-21(d)](https://www.cga.ct.gov/current/pub/chap_831.htm#sec_47a-21) | [c. 186, § 15B(2), (4), (6), (7)](https://malegislature.gov/Laws/GeneralLaws/PartII/TitleI/Chapter186/Section15B) |

### Next steps the page can give

| Situation | Next step |
|---|---|
| Connecticut, no new address sent in writing | send it today by certified mail and keep the receipt; the 15 days start when the landlord gets it |
| Not due yet | the due date, and a calendar reminder |
| Overdue, Massachusetts | the Court Forms Online letter |
| Overdue, Connecticut | the CTLawHelp sample letter, then a Department of Banking complaint, which needs proof you mailed your new address |
| Charged for something, list incomplete | what the list had to include, then the same letter |
| Charged for something, list complete | old photos to look for on your phone, then the letter or legal aid |
| Letter ignored | the state's small claims page |

### Limits

- The page gives dates and quotes the law. It never says "you will win" or "your landlord broke the law".
- The answers come from fixed rules in `rules/`. No AI, so the landlord's letter never leaves the renter's phone.
- Every answer shows its statute and the line that this is not legal advice.
- Two states only. Someone from anywhere else is told so on the first question.

## Move-in is one small page

It takes about a minute to read and needs no app:

1. Take photos of anything worn or broken, and email them to your landlord today. The email dates them, and the landlord has a copy.
2. In Connecticut, ask for the walk-through. The landlord has to offer one, and can't keep deposit money for anything noted on the checklist ([§ 47a-7c](https://www.cga.ct.gov/current/pub/chap_830.htm#sec_47a-7c)).
3. In Massachusetts, a landlord who takes a deposit has to give you a signed statement of the unit's condition. If it's wrong, send back your own signed list within 15 days.

## What goes away

- The room-by-room walkthrough, its 3D apartment and its AI photo descriptions. Anyone with a saved record gets a way to download it before the pages close.
- The AI comparison of a landlord's letter.
- Plans for a demand letter and a small claims packet.
- The Connecticut lease check leaves the home page. It keeps running for people already invited.

## Structure

| Page | Its one job |
|---|---|
| `/` | the first question, on the wall of the room |
| `/check` | the other questions and the answer |
| `/moving-in` | the three move-in steps |
| `/privacy`, `/login` | plain pages in the same style |

## Look

The photo of the room stays, and now has a better reason to be there: it's the empty apartment on the day you left.

- **The question is the headline.** "Your landlord kept your deposit. Start with the day your lease ended." The state and date fields sit under it on the bare wall.
- **The answer is a strip of tape.** The due date is written on it in marker and it lands on the wall, with the same rendered tape as the wordmark and button. Pink stays the renter's color.
- **The scuff, the bare outlet and the stain stay.** They're the kind of thing that turns up on a landlord's list. The "tape every flaw" game goes.
- **Light and dark** are still day and night in the same room.
- **Type:** Archivo for reading and headlines, Shantell Sans only on tape.
- **No drawn chrome:** no outlined boxes, hard shadows or cards.

Colors below the photo: ground `#FFFFFF` or `#0F1714`, text `#14201A` or `#F1F6F2`, secondary text `#4C5A52` or `#A9B8B0`.

`scripts/blender/room.py` renders the room and `scripts/blender/room_pack.py` prepares the files in `public/room/`. The older drawings (`unit2.py`, `scripts/blender/marks/`, `design/tape-walk/2d/`, `public/tour/`) aren't used by any page.

### Voice

Write like a calm friend who has done this before. Short sentences, dates before rules, and no promise about the outcome.

- "It was due on June 21. That was 12 days ago."
- "You haven't sent your new address yet. Do that first."
- "They charged you for paint. Here's what their list had to include."

## Build order

| Step | Work | Needs |
|---|---|---|
| 1 | Five renter interviews | nothing |
| 2 | Decide: build, change or stop | step 1 |
| 3 | Add the missing rules: Connecticut's address clock and double liability; Massachusetts' forfeiture, triple damages and move-in statement | step 2 |
| 4 | Legal-aid review of the deposit rules and next steps, both states | step 3 |
| 5 | The check, then the home page around its first question | step 3 |
| 6 | The move-in page; retire the walkthrough; update the README and roadmap | step 5 |
| 7 | Accessibility and copy review | steps 5 and 6 |
| 8 | Launch before the May move-outs | steps 4 and 7 |

Step 4 blocks launch. The deposit rules are still marked `draft-unverified`.

## Open questions

- How do renters in this spot look for help: a search, a campus office, friends, a chatbot? The interviews ask.
- Would campus housing offices and legal-aid groups link to the check? That may matter more than anything on the page.
- Would it be better to offer the date check to CTLawHelp or the LIT Lab than to run a separate site?

## Sources

- Zillow Research, "Rental conditions, inspections, neighborhoods, and plans to move" (Apr 2023): https://www.zillow.com/research/rental-conditions-inspections-neighborhoods-and-plans-to-move/
- Zillow Research, Consumer Housing Trends Report 2024, renters: https://www.zillow.com/research/renters-housing-trends-report-2024-34387/
- Connecticut Public Act 26-79, section 3 (fines for deposit violations): https://www.cga.ct.gov/2026/ACT/PA/PDF/2026PA-00079-R00SB-00218-PA.PDF
- CTLawHelp, Security Deposits pamphlet (Oct 2025): https://ctlawhelp.org/files/pamphlets/housing/security-deposits-EN-ltr.pdf
- MassLegalHelp, getting your security deposit back: https://www.masslegalhelp.org/housing-apartments-shelter/security-deposits/getting-your-security-deposit-back
