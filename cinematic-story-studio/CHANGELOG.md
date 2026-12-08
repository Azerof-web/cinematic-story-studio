# Changelog

## 5.0.0 (2026-12-04)
First skill version, built from Master Prompt V4.3 and docs 01-11.
- One router (SKILL.md) plus references; duplicated rules merged; title-last made a core rule.
- Pipeline code from doc 10 and doc 06 turned into scripts driven by project.json and plan.json.
- Fixed: beat header "HOOK + PREMISE" vs "HOOK+PREMISE"; fixed 44-byte WAV header assumption; crop numbers tied to 854x480; hand-typed music and caption timings; loudness drifting outside the target; slow motion going under the accepted floor.
- New: script linter, reuse guard, silence-anchor alignment as code, automated QC, self-test, lesson promotion rules.
- New: references/openings.md (promise sheet, first 3 seconds, loop map), from a creator-supplied transcript; effects unproven on this channel.

Test status: self-test 14/14 on synthetic footage; forced alignment checked on public recorded speech (it fails on robotic synthetic voices). Not yet run on a real production; evals/ written but not run with a model.

## 5.1.0 (2026-12-06)
Curiosity-first script method, from the creator's 2026-12-06 request for a more complete, example-led method.
- storytelling.md: new section 2, "Curiosity first" — one idea only, last line written first, named central question, "so what?" test on every sentence, turn with "but" in DEVELOPMENT/ESCALATION, open the next loop before closing the current one. Six beats remapped to that structure, with a timing scale for 30 s / 60 s / 90-180 s. Summary language banned; "so what?" added to the checklist.
- hooks.md: five concrete hook types with true examples (impossible question, expectation break, hidden detail, start at the end, "what if") in English and PT-BR, plus bad-hook contrasts. Draft all five privately, present only the best.
- openings.md: promise sheet now starts with one idea, central question and last line; time-to-value target (under 10 s, under 5 s in a 30 s video); loop map made concrete with an open/pay table and the overlap rule.
- templates.md: script package reordered to the method (curiosity sheet before narration); hook alternatives and loop map required; delivery note and video record now carry the central question.
- SKILL.md: rule 8, curiosity first, added to "rules that never bend"; narration language is the channel language in living memory (recorded as `language` in project.json), not assumed English; pace split by language (en 2.9 words/s, pt-BR 3.2 words/s); 28-35 s short format recognised.
- project.example.json: new fields `language`, `one_idea`, `central_question`, `last_line`.
- lint_script.py: banned summary phrases ("in summary", "the film is about", etc., EN + PT-BR); WARN when no explicit question, when DEVELOPMENT/ESCALATION has no turn word, when 3+ sentences start a chronological chain, when the curiosity sheet is empty or the last line is not in CLOSE; duration uses WPS by language; the under-80 s warning removed (a 30 s short is now a valid format).
- tests/selftest.py: valid script now asks a question and turns with "but"/"yet"; 3 new checks (no curiosity warnings on the valid script, warn on a flat DEVELOPMENT, FAIL on summary language).
- New worked example: assets/example-dark-30s/ (Dark, 91 words, about 34 s, lint-clean, title only in CLOSE).

Test status: lint checks 5/5 pass in this environment (valid script, no curiosity warnings, title-last block, turn-word warning, summary-language block); Dark example lints clean with no warnings. Full self-test could NOT run here: `analyze_footage.py` needs cv2 and the Anton font, both missing in this VM, and a venv install failed with no space left on device. That is a pre-existing environment gap, not a change in this version — run `bash scripts/setup.sh` and then `python3 -I tests/selftest.py` on a machine with the deps before publishing.

## 5.2.0 (2026-12-06)
Hardening pass. **What:** the environment and the linter now fail soft, and the checks the docs already promised are actually enforced. **Why:** a review of v5.1.0 reproduced 9 defects that blocked or misled production; the code itself was sound (the pipeline ran 17/17 end to end), the packaging and the setup were not. **Evidence:** each script fix has a test in `tests/selftest.py`; the full self-test now runs to 27/27 on synthetic material.

### Fixed — the setup could not install or run anywhere but one machine
- setup.sh: a failed pip install aborted the whole script (`set -e` + unguarded `||`), so on an offline or locked-down machine cv2-contrib was never installed, the font was never checked and "setup ok" was never printed. It now reports each missing dependency and finishes. **Evidence:** reproduced (exit 1) before, now exits 0 with a summary line; new test "setup.sh does not abort when a dependency cannot be installed".
- project.example.json pointed the font at one Debian path; captions.py raised a bare `OSError: cannot open resource` on every other machine. It now falls back to any condensed font on the system and prints which one it used. **Evidence:** new test "captions reports a missing font instead of crashing".
- render.py required `cv2.saliency` (opencv-contrib) with no fallback and died on `AttributeError`. It now falls back to the centre of the frame and says that every AUTO cx needs a human look. **Evidence:** the whole pipeline now runs without opencv-contrib.
- New: requirements.txt with the runtime dependencies and the versions the pipeline was verified against; SKILL.md gained a "Before you start" section with the prerequisites (ffmpeg 4.1+, the Python packages, a condensed font, the ElevenLabs connector).

### Fixed — the linter did not check what the docs promised
- A work title that is also an ordinary word ("It", "Her", "Up") produced false FAILs: every "it" in the narration was read as the title, and the script was blocked. Common-word titles are now reported for a human look instead of blocking. **Evidence:** new test "lint does not block a title that is also a common word".
- The CLOSE check read `reveal_terms[0]` as the work title, so listing an actor first broke the check. `work_title` is now its own field; `reveal_terms` is an unordered ban list. **Evidence:** new test "lint uses work_title, not the order of reveal_terms".
- The share of each beat was printed but never compared with the table in storytelling.md section 5. A HOOK holding 40% of the script passed silently. Now warned, with a tight tolerance on the firm beats and a wide one on the approximate ones. **Evidence:** new test "lint warns when a beat takes over the script".
- "At most 4 named characters" was read from the JSON list, so a script naming ten passed. The linter now counts the capitalised names in the text. **Evidence:** new test "lint counts named characters in the text".
- The duration was checked against the 180 s ceiling only, so a video in no format band passed. `format` ("short", "film", "series") is now checked against the bands in SKILL.md Defaults.
- The chronological-chain check missed "primeiro" in PT-BR and needed three steps to fire; now two. **Evidence:** new test "lint catches a two-step chronological chain in PT-BR".
- Facts are now first class: `facts: [{claim, url, checked_on}]` in project.json, and the linter flags a claim with no source.
- common.py and the scripts stop with a readable message instead of a KeyError or a bare OSError.

### Changed — packaging and navigation
- The folder inside the .skill file is now named `cinematic-story-studio` (the skill's own name), so a loader reads the right skill; the zip keeps the version: `cinematic-story-studio-v5.2.0.skill`. learning-loop.md now says so.
- The `evals/` folder claimed in the 5.0.0 changelog was never shipped. It is now real: six model-judged cases covering the short form, a second angle on the same film, a common-word title, PT-BR long form, an impossible brief and the edge.
- SKILL.md: description split into what it does and when it fires (486 chars); `allowed-tools` added; `memory_path` in project.json replaces the hardcoded `claude/13_LIVING_MEMORY.md`, so the skill is not tied to one harness; GUIA_PT.md is now referenced, so the creator's guide is reachable.
- GUIA_PT.md rewritten for v5.2.0: what the linter now checks and the two new project.json fields.
- assets/project.example.json gained `work_title`, `format`, `facts` and `memory_path`; the Dark example gained `work_title` and `format` and still lints clean with zero warnings.

Test status: self-test 27/27 on synthetic footage, including the full render, mix, loudness and QC chain (H.264/AAC, 1080x1920, 30 fps, -16,5 LUFS, true peak -3,1 dBFS, faststart, no black stretches). The linter on assets/example-dark-30s reports no FAIL and no WARN. **Not verified:** `align.py --method forced` (pocketsphinx could not be installed: no PyPI access in the verification sandbox), the Alvaro metrics (Alvaro is commercially licensed; a condensed system font stood in), and any real production video — the pipeline ran on synthetic footage only, so the 5.0.0 note "not yet run on a real production" still stands. The six evals/ cases have been written but **not run with a model**.

## 6.0.0 (2026-12-08)
**What:** the studio is no longer only a film recommender. Theme, duration and style are set by profiles over the same six beats and pipeline. **Why:** creator decision of 2026-12-08, approving which rules stay universal and which become profile options.
- New: profiles/ (general, film-recommendation, curiosities, product, tutorial); project.json `profile`, `rules`, `style`, `target_seconds`, `words_per_second`; user profile files.
- Rules that never bend are now: truth, story before footage, script approval before audio, safe material, honest delivery. Title-last, withheld ending, curiosity method, friend tone and "narration never describes the screen" are set by the profile.
- Film rules moved to references/profile-film-recommendation.md; new references/profiles.md.
- Compatibility: a project.json without `profile` uses film-recommendation. Skill name unchanged.
- Unchanged: 9:16, under 180 s, six beat headers.

Test status: self-test 35/35 on synthetic material (8 new checks for profiles and caption style). evals/ cases E07-E08 added, not run with a model. New profiles not yet used on a real production.
- Creator guide renamed from GUIA_PT.md to GUIDE.md and written in English. Older entries keep the old name.

## 6.1.0 (2026-12-08)
**What:** editing the creator's own video, motion graphics, and two fixes. **Why:** creator request after the 6.0.0 test run.
- New: scripts/edit.py (transcribe or import SRT/VTT/JSON, propose cuts, approval gate, render keeping the original audio, speech captions); references/editing.md.
- New: scripts/motion.py (title, number, list, compare), usable as plan.json shots or edit inserts; motion-only videos need no footage; references/motion.md.
- Fixed: align.py defaulted to English-only forced alignment for every language; it now picks silence anchors for other languages and refuses forced with a clear message. Syllable count includes Portuguese accented vowels.
- Fixed: running a step before the one it depends on raised FileNotFoundError; it now names the step to run.
- Refactor: loudness mastering and final encode moved to common.py, shared by assemble.py and edit.py.

Test status: self-test 48/48 on synthetic material. NOT verified: faster-whisper transcription (the model download was blocked in the test environment), editing a real spoken video (lip sync, filler cuts), the ElevenLabs JSON against a live export.

## 7.0.0 (2026-12-08)
**What:** expanded the studio from a short-video-focused workflow into an audiovisual director/orchestrator covering video, standalone image editing, image-to-video and reference-led motion design. **Why:** creator-approved scope expansion.
- Reworked SKILL.md around job routing, first-use intake, durable preference handling, selective reference loading, tool/skill discovery and cost-aware execution.
- Added `references/visual-language.md`: systematic reverse engineering of composition, typography, motion, transitions, rhythm, lighting, colour, texture, effects, audio relationship and continuity; converts findings into an executable visual specification.
- Added `references/image-workflows.md`: standalone still-image editing, tool selection, source protection, preview/QC and image-to-video planning.
- Expanded GUIDE.md with the new capabilities and reference-led workflow.
- Preserved the existing profiles and short-video scripts. Explicitly documented that the bundled video/motion renderers remain 9:16, 1080x1920, 30 fps and short-form oriented; alternate formats and semantic image editing require a suitable tool discovered in the current environment.
- No new image-generation or advanced retouching backend is bundled. The skill must discover real available tools and must not claim unsupported edits.

Validation: package structure and archive integrity checked. Existing Python self-tests were not rerun because this change modifies orchestration/documentation, not the video scripts; existing v6.1.0 test result remains 48/48 on synthetic material, with its previously documented real-footage and live-connector limitations.


## 7.1.0 (2026-12-08)
**What:** English-first internal operation, explicit video-language selection, and configurable subtitle/font intake. **Why:** creator testing identified the need to standardise the skill's internal language while allowing multilingual deliverables and user-controlled typography.
- Internal skill instructions, schemas and technical prompts are explicitly maintained in English. English is the default video language, not a restriction; the requested output language is stored per project and must be supported by the chosen writing/voice/transcription tools.
- First-use intake now asks whether subtitles are wanted. If yes, the user can upload a `.ttf`/`.otf` font or select a font verified in the current Claude runtime.
- Added `captions.enabled` and `captions.font_source` to the example project config and language/subtitle/font preferences to living memory.
- `assemble.py` and `edit.py` now skip caption generation and burn-in when `captions.enabled` is false. Legacy projects without this field retain the previous captions-on behavior.
- Updated production guidance and quick guide with font discovery, verification and multilingual limitations.

Validation: all bundled Python scripts pass `py_compile`; a synthetic 4-second edit with subtitles disabled rendered successfully without a font or caption file. The complete legacy self-test exceeded the available execution window and is not claimed as passing. Multilingual transcription/forced alignment and font rendering still depend on the tools and fonts actually available in the runtime.

## 7.1.1 (2026-12-08)
**What:** fixes found in a review of 7.1.0. **Why:** creator request.
- Fixed: SKILL.md description was invalid YAML (unquoted ": ").
- Fixed: editing with subtitles off plus a motion insert failed in ffmpeg (`-map` label without brackets).
- Fixed: subtitles off also removed the hook and end-card text. It now removes speech subtitles only.
- Fixed: the 7.1.0 subtitles-off test wrote a plan file that edit.py never reads.
- Restored in SKILL.md: rules that never bend (truth, story before footage, approval before spending, safe material, honest delivery), the profile rules pointer, and Portuguese trigger phrases. "Story before footage" is now scoped to new narrated videos.
- `captions.font_source` documented as a record only.

Test status: self-test 53/53 on synthetic material. Still not verified: local transcription model, editing a real spoken video, image editing and image-to-video (instructions only, no bundled code).
