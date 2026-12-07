# Storytelling: the friend's recommendation

## Contents
1 Research · 2 Curiosity first (the method) · 3 Through-line · 4 Voice · 5 Structure · 6 Title last · 7 Spoilers · 8 Truth · 9 Variants · 10 Checklist

## 1. Research and fact sheet
Before writing, note for each fact: statement, source URL, confidence (official / reliable / single source). Single-source plot outcomes are not stated. Check that film, season, footage and stop point are the same work (Dune 2021 and Part Two are different stories). A draft from another AI is a tone reference only; verify line by line. Do not copy dialogue beyond a few words.

## 2. Curiosity first: the method that governs the whole script
A summary does not hold anyone. A question without an answer does. This is the curiosity gap: open a question in the viewer's head in the first seconds, and delay the answer until the end. The viewer does not stay to learn *what* the film is. They stay to close the question you opened.

Write in this order, always. Do not write chronologically.

1. **One idea only.** One video, one idea. Not "the whole film". Pick one: the impossible decision, the hidden detail, the villain who was right, the paradox. If a sentence does not serve that one idea, cut it. A 30 s video holds one idea; a 90-180 s video holds one idea developed in 3-5 turns, not five ideas.
2. **Write the last line first.** Decide the closing revelation or closing question before writing the opening. Example: "He never left the dream." Then write backwards: what must be hidden until that line lands? The hook is the promise of that last line; the middle is the delay.
3. **Name the central question.** Write it in one sentence in the script package (templates.md): the question the whole video exists to open, and that only the original work can fully answer. Everything else is a delay or a partial reward on the way to it.
4. **Every sentence must earn the next one.** After each sentence, ask "so what?" If the answer is "nothing, it just describes what happened", rewrite or cut it. A good sentence either reveals something new, raises a consequence, or opens a new smaller question. Never write a chronological chain ("first this happens, then that, then that") — that is a timeline, not a story.
5. **Turn with "but".** Conflict lives in the turn. Every DEVELOPMENT and ESCALATION paragraph must contain at least one turn word: *but, yet, however* (PT-BR: *mas*). "He wanted to save his family, *but* to do it he had to destroy everything she believed about him." No turn, no tension. The linter warns when a DEVELOPMENT or ESCALATION beat has no turn word.
6. **Open the next loop before closing the current one.** See openings.md, loop map. A short loop opened and paid mid-video is a reward; the main loop is the edge question, paid only by the original work (or by the CLOSE, without spoiling the ending).
7. **Read it aloud.** A script is for the ear. If you stumble reading it, the sentence is too long. Short sentences, pause, short sentence. The "so what?" test in step 4 is done on the read-aloud, not on paper.

Worked example — Dark, 30 s, one idea = the paradox of the missing boy:
> "What if the missing boy was the father of the boy looking for him? In a small town, two children vanish without a trace. Everyone is looking in the wrong place. Because in Winden, the problem is not *where* they are. It is *when*. A cave links 1953, 1986 and 2019. And the same character appears at three ages, without you noticing it is the same person. And when you find out who he is, you will want to watch it all again from the start."
Central question: *how can the missing boy be the father of the searcher?* Last line written first: "you will want to watch it all again from the start." Nothing in the script gives the ending away.

## 3. Through-line
"[Character] wants [goal], but [obstacle], and failing costs [stakes]." Everything serves it. At most 4 named characters, introduced by role first. The linter counts the capitalised names in the text and warns above 4, so the rule holds even when the `characters` list in project.json is forgotten. Explain a world term in six words or fewer. Cut subplots and lore that change nothing. 3 to 5 turning beats. Cause and effect ("so", "but"), not "and then". Say why it matters emotionally.

## 4. Voice
- Written for the ear: contractions, short sentences, one idea each, concrete words. A little direct address ("Here's the catch."). Speak to "you" when the choice is the viewer's ("Would you watch it, knowing there is no way back?").
- No greeting, "in this video", "spoiler alert", "like and subscribe", or hype ("mind-blowing", "masterpiece", "you won't believe").
- No summary language: never "in summary", "to sum up", "the film is about", "the story begins when". Those phrases tell the viewer the curiosity is over.
- Expressive punctuation is part of the approved text: a few "!" and "...". "..." gives only about 0.4 s; for longer silence end the sentence, or add silence in the edit.
- Hard names: keep the film's spelling in `script.txt`; if the voice needs another spelling, list it in `project.json` `tts_spelling` and show it in the package, so what is approved is what is generated.

## 5. Six beats, mapped to the curiosity structure (shares are approximate)
| Beat | Share | Job in the curiosity structure |
|---|---|---|
| HOOK+PREMISE | 15-20% | The hook (one sentence, ≤16 words) + the central question, opened. World and situation in one line only. |
| CHARACTER | 10-15% | Who, what they want, what is at stake. The person the question happens to. |
| INCIDENT | ~15% | The break from normal. First turn ("but"). |
| DEVELOPMENT | 25-30% | Two or three turning points. Each paragraph reveals, or opens a short loop. |
| ESCALATION | ~15% | Stakes rise; ends at the edge with the open question restated, sharper. The main loop is still open. |
| CLOSE | ~10% | Closing idea (the last line, written first), reveal of the name, specific recommendation (experience, audience, reason), decisive last line. |

Timing scale — same beats, different length. The structure does not change, only the time per beat:
| Total | HOOK | Context (CHARACTER+INCIDENT) | DEVELOPMENT+ESCALATION | CLOSE |
|---|---|---|---|---|
| 30 s | 0-3 s | 3-10 s | 10-28 s | 28-30 s |
| 60 s | 0-3 s | 3-15 s | 15-55 s | 55-60 s |
| 90-180 s | 0-5 s | 5-25 s | 25 s to 90% | last 10% |

The linter checks each beat's share of the word count against the first table: firm beats (HOOK, CHARACTER, DEVELOPMENT) warn when they leave their band by more than 5 points, the approximate ones (INCIDENT, ESCALATION, CLOSE) by more than 8. It also counts capitalised names in the text and warns above 4 (section 3).

Every paragraph must reveal, develop, explain a consequence or sharpen curiosity.

**Final test:** read it without video; it still works as a story.
**Concreteness test:** if a sentence could sit in another film's pitch, rewrite it with this film's people, stakes and events.
**"So what?" test:** every sentence must pass section 2, step 4.

## 6. Title last (creator rule, from video 9 on)
- No work title, actor, writer, director or "from the maker of" before the CLOSE. Say "this story", "this series". Character names are fine.
- The title is said once, as late as reads naturally, with release information.
- Screen too: no title cards, logos, watermarks, posters or signs with the name before the reveal.
- If the title is an in-world word, do not explain it early.
- Publishing default (creator may change): name out of the YouTube title; in the description put it at the end, no title hashtag on top.
- List title and people in `project.json` `reveal_terms`; the linter enforces the text side. Footage you must check by eye.

## 7. Spoilers
Safe: first act and what official trailers and synopsis reveal. Never: ending, final twist, major surprises, decisive confrontations, final-act survival, last quarter. If the film lives on a twist, say you will not spoil it. In doubt, stop earlier. Sensitive themes only at official-synopsis level.
The curiosity method is not a licence to spoil: the main loop is answered by the original work, not by this video. A loop that can only be closed by revealing the ending must be reworded or dropped.

## 8. Truth and opinion
Taste may be voiced as taste. No invented ratings, awards, box office, quotes, reactions or anecdotes. A work you have no verified viewing of, or that is unreleased: never claim "I watched it". A number in the hook needs a source. A hook that is literally false fails even if it is clickable.

Series: stay inside season one (weekly release: inside aired episodes). State status only if verified.

## 9. Variants
**First person, "the protagonist tells it":** chronological; narrator stands near the 3/4 mark and knows nothing later; no invented events, lines or motives; close on a decision, question or fear; recommendation may move to end card or description; description says it is a dramatization. Title-last still applies, including the on-screen hook. The curiosity method still applies: the central question is the narrator's, and the last line is written first.

**Unreleased work in first person:** speak from where the story stands now, using only the previous film's ending and official trailers and synopsis. No book plot, theories or predictions. Do not narrate what footage only suggests. Description says dramatization from official material.

A real-life making-of story is allowed when synopsis and anecdote share one through-line and stay clearly separate.

## 10. Checklist before showing the script
- Linter passes; title only in CLOSE
- One idea only, central question written down, last line written first
- Final test, concreteness test and "so what?" test — every sentence passes
- One listen is enough to repeat the premise in a sentence
- Edge respected; nothing from the last quarter
- No sentence merely describes the screen; no chronological summary chain
- DEVELOPMENT and ESCALATION each contain a turn ("but" / "yet" / "however")
- Opening passes openings.md: promise said and shown, no context dump after the hook, loops mapped, next loop opened before the current one closes
- Close lands a thought and recommends specifically
- Every fact sourced; hook text true
- Punctuation sparing; duration fits; read aloud without stumbling
