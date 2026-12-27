# lease-lookout journal

notes from building LeaseLookout (originally LeaseLocker), a connecticut and northeast tenant-rights tool.

## 2026-12-27

### nobody wants to photograph their walls on move-in day

asked whether a renter would actually do the walkthrough and the answer was mostly no. it's homework on the worst day for homework, for a problem that might show up a year later, and a phone already dates your photos.

so the redesign plan is about the other end now: your deposit is late, or they kept some of it, what do you do? a few questions in, one date and one next step out. no account, no AI.

looked at what's already out there too. Suffolk's LIT Lab has a guided demand letter for Massachusetts and CTLawHelp has a sample one for Connecticut, plus a pile of small letter apps. so no letter from us, we send people to the good ones. what might be missing is the bit before the letter, like connecticut's 15-day clock not starting until the landlord has your new address in writing.

"might" is doing a lot of work there :/ nobody has talked to a renter yet, so nothing gets built until five interviews are done. the plan says what would make us stop.

## 2026-12-26

### threw out the ink drawings, the page is a room now

the outlined rooms looked awful, honestly. like a CAD file with a pink sticker on it. and it was the wrong idea anyway: this whole thing is about photos of real wear, so why was the sample a cartoon with no wear in it?

so the home page is now one photo-like render of an old apartment, sage wall, beat up oak floor, sun coming in sideways, and the headline just sits on the wall. dark mode is the same room at night with a streetlight outside, which might be my favourite bit :)

the tape is real too. every shot gets rendered twice, bare and taped, and each strip on the page is a cutting from the taped one, so the shadows line up for free.

`unit2.py` and `public/tour/` are dead now but still in the repo.

### cut the redesign way down

the tape walk plan was doing too much: a five-room practice tour of a fake apartment sitting in front of the real walkthrough, which already had five jobs on its first screen. now it's one sample room on the home page, one button, then the camera. everything else gets its own page or waits (list in `docs/redesign-tape-walk.md`).

also found out why the rooms looked so clunky. blender multiplies the scene line thickness by the line style's thickness, so 3.5 px lines were coming out around 12 px. set it once and re-rendered everything, and suddenly it looks like a living room :)

small honesty fix too: the copy says "we never store your photos" instead of "your photos stay on your phone", since photos can go to gemini when the phone can't describe them itself.

## 2026-11-28

### evidence-first landing page

redesigned the landing flow so visitors see the concrete proof up front (the deduction timeline, statutory notice windows, and real clause citations) instead of generic marketing cards before getting to what the tool actually checks.

## 2026-11-27

### private deduction-letter review + floor-plan walkthrough

kept deduction-letter review client-side / masked by default so tenant PII stays out of server logs when checking itemized charges.

also shifted the 3D Blender walkthrough away from abstract hero props toward a real apartment floor plan so users move room to room logging move-in condition.

## 2026-11-26

### hybrid move-in walkthrough (`#BuildHybridAI`)

built out the hybrid walkthrough pairing Chrome on-device AI for fast local room notes with Firebase Spark Gemini fallback where browser support isn't present yet.

## 2026-11-25

### open source under agpl-3.0 + deposit recovery pivot

pivoted the core wedge from general pre-signing lease reading toward security deposit recovery (21 days in CT under § 47a-21, 30 days in MA), because renters facing an unreturned deposit have an immediate financial reason to act right now rather than skimming a 40-page lease weeks after moving in.

also opened up the repo under `AGPL-3.0` + `CC BY 4.0` with a clean single-commit public history so old private alpha artifacts don't leak forward.

## 2026-08-29

### runtime ping-pong & mailgun -> plunk migration

moved transactional email off Mailgun over to Plunk after getting tired of Mailgun's send gating and SMTP friction, and pinned Vercel deployment runtime back to Node 24 after trying Node 26 caused avoidable runtime drift (Node 24 matches local `.node-version` and Turbopack stability).

also locked down which git branches trigger live Vercel deployments so stray feature branches stop spawning preview builds.

## 2026-06-20

### three failed ct legal-aid outreaches & generalizing packets

three separate attempts reaching out to Connecticut legal-services orgs ended the same way: cold emails get routed through automated client-intake triage as if I'm a tenant seeking representation, never reaching someone who can review a statutory ruleset. warm personal intros are clearly the only path that works.

on the tooling side, noticed our attorney review-packet generators were hardcoded to Connecticut, so I generalized them across all 7 Northeast states and kicked off a verified-citation expansion adding 70 draft rules across the 5 remaining New England states.

## 2026-06-19

### neobrutalist house+watchtower mark & safe supabase email deploy

redrew the brand mark into a chunky neobrutalist house+watchtower that sits comfortably next to the zine palette, and swapped every email template over to the same ink/paper/emerald colors.

dodged a nasty footgun pushing Supabase auth email templates: `supabase config push` would have wiped live production Mailgun SMTP credentials, so I wrote `deploy-email-templates.mjs` to patch just the templates surgically.

## 2026-06-17

### new york rules (`rules/ny/`) + institutional housing scoping

shipped New York as our second state with a jurisdiction picker and verified rules against `nysenate.gov`.

running a real New York lease surfaced a sneaky bug immediately: the engine handed back a calm "all clear" on an out-of-state / university-housing lease instead of flagging that our rules didn't cover it! added `scope.py` to detect venue and institutional-housing limits up front so out-of-scope leases get clear scope warnings rather than false peace of mind.

## 2026-06-16

### "lease-as-a-bet" positioning

settled on the "Lease-as-a-Bet" product framing after a judge panel clicked with the framing: landlords price in illegal/questionable boilerplate knowing most renters won't check or push back, so surfacing exact citations flips that asymmetry.

## 2026-06-15

### declining ct referrals

both the fair-housing nonprofit and the law-school legal clinic passed on formal ruleset review (one misread what we were asking), so I pulled their named organizational referrals from the footer disclaimer rather than implying an endorsement we don't have.

## 2026-06-12

### zine rollout & visual passes

wrapped up converting every page to the new zine aesthetic, pulled the pink flag from the asymmetry render to keep the redline focus sharper, switched the asymmetry artwork into a labeled side-by-side face-off, and replaced `lottie-react` with a lighter animated WebP Middletown flag (also ran into Next 16 choking on local query-string image paths along the way).

## 2026-06-11

### know your rights zine, ci fixture & mailgun mx bounce

pivoted visual identity away from clean legal-SaaS sterility into a gritty "Know Your Rights" zine style, added our first CI gate backed by `sample-ct-lease.pdf`, and put BIMI/CMC brand logos on pause (~mid-2027 wait due to trademark prior-use timelines).

also caught a live signup bounce: `mg.leaselookout.com` was missing an MX record for bounces, and simplified Supabase auth emails into a clean "typeset letter" look (keeping the single flagged clause header specimen without noisy decoration).

## 2026-06-10

### mailgun delivery, workspace routing & `/privacy`

published `https://www.leaselookout.com/privacy` to clear Mailgun business verification (wrote the privacy policy tightly around actual facts: RLS on Supabase us-east-1, deterministic local matching with zero third-party AI training on leases, 30-day manual deletion).

realized just in time that setting up Cloudflare Email Routing for `privacy@leaselookout.com` would have broken Google Workspace (`smtp.google.com` MX!), so I added `privacy@` as a Workspace alias instead.

wired `/invite-request` (kept outside `/api` because Vercel reserves `/api` for the Python analyzer `api/analyze.py`) using `MAILGUN_SENDING_KEY` + honeypot field, and watched real emails deliver end-to-end. also closed out trademark clearance for LeaseLookout through the UConn IP&E clinic :)

## 2026-06-09

### "the lens reads the lease" hero, node 24 & watchtower logo

two earlier hero drafts died fast: CSS keyframes looked "way too simple," and generic Motion.dev spring bobs could fit literally any landing page ("PLAN OUT SOMETHING SPECIFIC").

the click came from making the hero demonstrate the headline literally: inside the magnifying lens, blurry legalese resolves into plain truth. tracked projected coordinates straight out of Blender (`world_to_camera_view`) into Motion values so the cropped loupe reads line by line, snaps onto the hold-harmless clause, ignites the redline across the page, and follows the reader's cursor snapped to text rails (plus hovering the verdict card zooms the lens right back to the offending line).

earlier same day: debugged a baffling Turbopack FATAL panic (`Next.js package not found`, version `0.0.0`) that turned out to be Node v26 incompatibility rather than Google Drive FUSE, pinned `.node-version` to `24`, and went back to the classic line-art watchtower logo (`icon.svg` + warm-paper `apple-icon.png` because no green icon backgrounds!).

## 2026-06-08

### rebrand: leaselocker -> leaselookout

USPTO/whois diligence surfaced LeaseLock, Inc. (~$63.7M rental insurtech with "LeaseLock Shield"), way too close to "LeaseLocker" + "Shield". cleared `leaselookout.com` with zero USPTO hits and renamed everything to LeaseLookout (`LookoutReport`). older notes below keep "LeaseLocker" as history.

## 2026-06-05

### curated 23 rules + "annotated lease" + no accent stripes

deepened the CT § 47a ruleset from 17 to 23 rules with verbatim quotes straight from `cga.ct.gov` (catching real statutory changes from P.A. 23-207 on late fees and § 47a-4d move-in fees).

killed every left-edge accent stripe on report cards immediately ("It reeks of AI web design"), relying purely on typography + severity pills, and rebuilt the landing page around the annotated-lease motif.

## 2026-06-04

### vercel ui, supabase proxy & private alpha

wired Supabase auth (`proxy.ts` in Next 16 + `supabase.auth.getClaims()` rather than unverified `getSession()`) and RLS-backed `analyses` history. kept deployment private behind Vercel Auth ("NEVER MAKE IT PUBLIC. It's a startup.").

hit a classic macOS-works/Vercel-fails typecheck break because the gitignored `project/` Figma export got uploaded by CLI deploy until `.vercelignore` and `tsconfig.json` excluded it.

## 2026-06-03

### genesis, deterministic stack & first real catches

hunted for a genuine painkiller around Wesleyan off-campus housing: landlords use Yardi/AppFolio while students get dumped a 50-page PDF. cut roommate ledger fintech out of MVP scope and paired Next.js + Supabase + a Python engine (`api/analyze.py`) with a swappable matcher interface starting purely deterministic (zero metered LLM APIs, rules in `rules/` stay the only legal authority).

pretty sure this will seperate real tenant protection from generic chatbots once real CT leases go through it.

tested the initial CT ruleset on three real Connecticut leases (CT Realtors, LeaseRunner, consumer.gov) and immediately caught unenforceable clauses in real-world templates (self-help reentry under § 47a-4(a)(5), hold-harmless under § 47a-4(a)(3)).

two fun engine snags along the way:

- `cga.ct.gov` failed strict SSL chains (`curl -sk` worked) while legal mirrors bot-blocked scraping
- `pytesseract` choked on stderr UTF-8 and sandboxed `/tmp` paths, so I dropped it and piped PNG bytes straight to `tesseract` over stdin
- Turbopack panicked whenever Next routes referenced `.venv` symlinks escaping the project root, solved cleanly with `LEASELOCKER_PYTHON`
