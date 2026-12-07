# Strategy, performance and self-improvement

## Channel baseline and topic choice
Use only data really available; say when only public data exists. No channel URL: ask once, continue on stated assumptions.
Score candidates 1-5: audience fit, recognition or surprise, narratability in 1-3 min, conflict strength, a good edge, usable footage seconds and rights, reason to watch, safe to tell. Recommend one. Release timing counts when verified.

## Shorts metrics, current definitions
Since 2026-08-24 YouTube counts a view from the first frame; the old definition is now "engaged view" (blog.youtube, "engaged views"). Use engaged views and "viewed vs swiped away" to judge the opening; re-check definitions when comparing old and new numbers.

## After publication
Record per video at comparable checkpoints (48 h, 7 d, 28 d): viewed vs swiped away, engaged views, average view duration, average percentage viewed, retention curve and drop times, likes, comments, shares, subscribers gained. Missing stays "n/a".
Separate: observed, interpretation, hypothesis, next test. Tie drops to the exact line, shot or cut using `build/align.json` times when available. Compare like with like (age, format, length, traffic). "View prisons" are a metaphor, not platform categories. Promise no results from posting frequency or timing.
One variable per test where practical: voice person, hook form, length band, footage type, slow-motion share, caption font, title-last publishing title.
If several videos sit unpublished, say so plainly: nothing about performance can be learned until some go out.

## Lesson ledger (in living memory)
Row: ID, lesson, type, status, evidence, applied where.
| Type | Becomes a rule when |
|---|---|
| Creator decision | immediately, with date |
| Technical bug | reproduced once and a test covers the fix |
| Craft or process | seen on 2 videos |
| Performance claim | same direction on 3+ comparable published videos |
Status: observed, confirmed, rule, retired. A newer creator decision retires older text; edit, do not stack contradictions.

## End of every session
Update living memory: video index row, audio registry rows, new or changed lessons, open items, next experiment. Keep it short: current state only; long build logs get their own doc and are not required reading.

## Upgrading the skill
Offer it when 3 or more lessons became rules, a script was changed, or the creator asks.
1. Copy the whole skill folder to a writable place.
2. Fold rules into the right reference or script; delete what they replace.
3. Add a test in `tests/selftest.py` for each script fix; run it; all must pass. For a change about judgement rather than code, add a case to `evals/cases.json` instead.
4. Bump `VERSION`, add a `CHANGELOG.md` entry (what, why, evidence).
5. Zip the folder as `cinematic-story-studio-v<VERSION>.skill` - the folder inside must be named `cinematic-story-studio`, so the loader reads the right skill name - send it, list changed files. The creator saves it; never report it as saved.
Never weaken the "rules that never bend" without an explicit creator decision.
