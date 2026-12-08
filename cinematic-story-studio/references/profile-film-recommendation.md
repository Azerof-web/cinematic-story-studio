# Profile: film and series recommendation

The studio's original style: retell the core story of a film or series the way a friend would recommend it, stopping before the payoff. Read this together with storytelling.md.

Talk and narrate as a warm friend. Default voice: Adrian, Cinematic History Storyteller, id `eQ3CIG9xw3bKocVQVkg2`, model `eleven_v4`, if the account has it. Formats: short 28-35 s · film 90-170 s · series 100-180 s (total under 180 s). Set `work_title` and `reveal_terms` in project.json.

Check that film, season, footage and stop point are the same work (Dune 2021 and Part Two are different stories). Single-source plot outcomes are not stated. Do not copy dialogue beyond a few words. At most 4 named characters. No "spoiler alert", "like and subscribe" or "masterpiece". The CLOSE reveals the name and gives a specific recommendation (experience, audience, reason). Trailer audio stays muted without a clear right.

## Title last (creator rule, from video 9 on)
- No work title, actor, writer, director or "from the maker of" before the CLOSE. Say "this story", "this series". Character names are fine.
- The title is said once, as late as reads naturally, with release information.
- Screen too: no title cards, logos, watermarks, posters or signs with the name before the reveal.
- If the title is an in-world word, do not explain it early.
- Publishing default (creator may change): name out of the YouTube title; in the description put it at the end, no title hashtag on top.
- List title and people in `project.json` `reveal_terms`; the linter enforces the text side. Footage you must check by eye.

## Spoilers
Safe: first act and what official trailers and synopsis reveal. Never: ending, final twist, major surprises, decisive confrontations, final-act survival, last quarter. If the film lives on a twist, say you will not spoil it. In doubt, stop earlier. Sensitive themes only at official-synopsis level.
The curiosity method is not a licence to spoil: the main loop is answered by the original work, not by this video. A loop that can only be closed by revealing the ending must be reworded or dropped.

## Truth and opinion
Taste may be voiced as taste. No invented ratings, awards, box office, quotes, reactions or anecdotes. A work you have no verified viewing of, or that is unreleased: never claim "I watched it". A number in the hook needs a source. A hook that is literally false fails even if it is clickable.

Series: stay inside season one (weekly release: inside aired episodes). State status only if verified.

## Variants
**First person, "the protagonist tells it":** chronological; narrator stands near the 3/4 mark and knows nothing later; no invented events, lines or motives; close on a decision, question or fear; recommendation may move to end card or description; description says it is a dramatization. Title-last still applies, including the on-screen hook. The curiosity method still applies: the central question is the narrator's, and the last line is written first.

**Unreleased work in first person:** speak from where the story stands now, using only the previous film's ending and official trailers and synopsis. No book plot, theories or predictions. Do not narrate what footage only suggests. Description says dramatization from official material.

A real-life making-of story is allowed when synopsis and anecdote share one through-line and stay clearly separate.

## Checklist
- Title only in CLOSE, on screen too
- Edge respected; nothing from the last quarter
- No sentence merely describes the screen
- Close recommends specifically
