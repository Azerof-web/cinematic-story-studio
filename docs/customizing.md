# Customizing

Paths below are relative to the `cinematic-story-studio/` folder.

## Which way to go

| You want to change... | Where | Reinstall? |
|---|---|---|
| one video only | `project.json` / `plan.json` | no |
| channel preferences | living memory | no |
| the default behaviour | skill files | yes |

## Easiest way: ask Claude

With the skill installed, describe what you want:

> Update the skill: my channel is in Portuguese, the default voice ID is XXXX and I want yellow captions. Run the tests and give me the new .skill file.

Claude edits a copy, tests it, bumps the version and delivers the package. Saving it is up to you.

## Profiles: theme, length and style

Pick one in `project.json`: `"profile": "general"`. To adjust a single video:

```json
{
  "profile": "curiosities",
  "target_seconds": [40, 50],
  "words_per_second": 3.1,
  "style": {"caption_colour": "#FFE600", "max_words": 2},
  "rules": {"title_last": true}
}
```

To make your own, copy `profiles/general.json` to `profiles/my-style.json` (permanent) or into the project folder (then use `"profile": "my-style.json"`). Details in `references/profiles.md`.

## 1. Per-video settings (no skill change)

| Field in `project.json` | Effect |
|---|---|
| `language` | video language; pace estimates exist for `en` and `pt-BR` |
| `captions.enabled` | `false` removes speech subtitles (hook and end card stay) |
| `format` | name of a profile band |
| `work_title`, `reveal_terms` | names allowed only at the end (title-last) |
| `hook` | up to 2 lines on screen |
| `end_card` | 3 lines of the end card |
| `font` | caption `name`, `file`, `size` |
| `tts_spelling` | spelling used only for the voice |
| `chords` | score chords per beat (Hz) |
| `min_speed` | slow-motion floor (default 0.5) |
| `scene_threshold` | cut detection sensitivity |
| `picture` | picture area `[x, y, w, h]` if detection is wrong |
| `end_frame_t` | footage time used behind the end card |
| `max_mb` | maximum file size |
| `target_lufs` | loudness; see the warning in section 3 |

## 2. Channel preferences

Write them in the living memory (language, default format, your decisions). When newer, it overrides skill defaults, **except** the rules that never bend. Its path is `memory_path` in `project.json`.

## 3. Permanent changes

| To change | Files |
|---|---|
| When the skill triggers | `SKILL.md`, `description` |
| Default voice | living memory, or the profile's reference file |
| Narration method | `references/storytelling.md` |
| Hooks and openings | `references/hooks.md`, `references/openings.md` |
| Approval package | `references/templates.md` |
| Banned phrases, turn words | `scripts/lint_script.py`: `BANNED`, `TURN_WORDS`; or the profile's `banned_phrases` |
| Pace or a new language | `lint_script.py`: `WPS_BY_LANG`; `SKILL.md` |
| Duration bands, beat shares | `profiles/*.json`: `formats`, `beat_share` |
| Caption colour, words per caption | `style` in the profile |
| Caption position and width | `scripts/captions.py`: `style(...)` calls, `MAXW` |
| End card length | `scripts/common.py`: `END_SECONDS` **and** `END_FRAMES` (seconds × 30); check label in `qc.py` |
| Score volume | `scripts/assemble.py`: `volume=0.55` |
| Score style | `scripts/music.py` |
| Motion colours | `motion_theme` in `project.json` |
| New motion scene type | `scripts/motion.py`: `TYPES`, `draw` |
| Hesitation words cut in editing | `scripts/edit.py`: `FILLERS` |

### Recipes

**Another language (e.g. Spanish).** Add `"es"` to `WPS_BY_LANG` with a pace measured on your voice, add `"pero"` to `TURN_WORDS`, and use `align.py --method silence`.

**Different loudness.** Setting only `target_lufs` outside about -16.9 to -16.1 makes the process fail. The window is fixed in `assemble.py` and `qc.py`: change all three together.

**Horizontal video or another resolution.** Not a simple setting: 1080x1920 is fixed in `render.py`, `assemble.py`, `captions.py` and `qc.py`, and QC checks the `_9x16_` file name.

**Changing the six beats.** Affects `common.py` (`BEATS`), the profiles (`beat_share`), `music.py`, `storytelling.md`, `templates.md` and the tests.

**Another niche.** Create a profile (above).

## 4. Test, version, reinstall

1. `python3 -I cinematic-story-studio/tests/selftest.py` (needs the dependencies).
2. Code change: add a test. Writing judgement change: add a case to `evals/cases.json`.
3. Update `VERSION` and `CHANGELOG.md`.
4. `python3 tools/package.py`.
5. Upload the new package in **Customize → Skills**.
