# How the skill works

## How Claude uses it

The `description` at the top of `SKILL.md` says **when** the skill should trigger. Once triggered, Claude reads `SKILL.md` and opens the files in `references/` as each stage needs them. Calculation and rendering live in `scripts/`.

## Three kinds of job

Narrated video (stages below), editing your own video (`references/editing.md`) and motion graphics (`references/motion.md`) have bundled scripts. Photo editing, image-to-video (`references/image-workflows.md`) and reference-led design (`references/visual-language.md`) are instructions that rely on the tools available in the session.

On first use the skill asks only what is unclear: job, format, style, video language, subtitles and font, audio and creative freedom.

## Rules that never bend (every profile)

1. **Truth:** nothing invented; facts checked.
2. **Story before footage** (new narrated videos).
3. **Approval before spending:** script approved before audio; one request, one generation.
4. **Safe material:** no gore, no suicide or self-harm imagery.
5. **Honest delivery:** says what was not checked and the rights risks.

## Profiles

A profile sets what changes: title only at the end, the curiosity method, whether narration may describe the screen, duration bands and caption style. Ready ones: `general`, `film-recommendation`, `curiosities`, `product`, `tutorial`. Without a `profile` field in `project.json`, the film rules apply.

## Stages

| # | Stage | What happens | To move on |
|---|---|---|---|
| 0 | Strategy | theme, profile and length | you agree |
| 1 | Research | fact sheet with sources | every claim has a source |
| 2 | Script | six beats | linter has no FAIL and you approve |
| 3 | Voice | estimate, one generation | you upload the mp3 |
| 4 | Footage | analysis and cut plan | footage budget stated |
| 5 | Build | alignment, render, captions, score | previews checked |
| 6 | QC | automatic and visual checks | all PASS or exception disclosed |
| 7 | Delivery | video, title, description | memory updated |
| 8 | Learning | metrics and one experiment | ledger updated |

## Script structure

`HOOK+PREMISE → CHARACTER → INCIDENT → DEVELOPMENT → ESCALATION → CLOSE`

Duration comes from the profile's bands or from `target_seconds`, always under 180 s. Estimated pace: English 2.9 words/s; PT-BR 3.2 words/s.

## The two files that control a video

- `project.json`: profile, paths, language, format, hook, font, facts. Template: `assets/project.example.json`.
- `plan.json`: list of cuts. `layout` is `C` (full height, faces), `M` (square over blurred background) or `F` (full width). `cx` is the subject centre, 0 to 1. Template: `assets/plan.example.json`.

## Scripts

Run from the project folder with `python3 -I <skill>/scripts/NAME.py project.json`, in this order:

| Script | Job |
|---|---|
| `lint_script.py` | checks the script and writes `tts.txt` |
| `analyze_footage.py` | finds picture area and cuts, writes contact sheets |
| `align.py` | times each word |
| `render.py --preview` | shows where each 9:16 crop falls |
| `render.py` | renders the shots |
| `captions.py` | subtitles (if enabled), on-screen hook and end card |
| `music.py` | locally synthesized score |
| `assemble.py` | joins, sets loudness, encodes |
| `qc.py` | checks the final file |
| `motion.py` | motion graphics scenes |
| `edit.py` | edits your own video: transcribe, propose, render |

Output: MP4 H.264/AAC, 1080x1920, 30 fps, up to 30 MB, -17 to -16 LUFS, 2.7 s end card.

## Memory and improvement

The **living memory** (template in `assets/living-memory-template.md`) holds the channel, videos, generated audio and lessons. A lesson becomes a rule as follows:

| Type | Becomes a rule when |
|---|---|
| Creator decision | immediately |
| Technical bug | reproduced once and covered by a test |
| Craft or process | seen on 2 videos |
| Performance claim | 3 or more comparable published videos |
