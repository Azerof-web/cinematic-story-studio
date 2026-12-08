# Cinematic Story Studio

A Claude skill that works as an audiovisual studio: it plans, writes, narrates, edits and finishes videos, edits or animates photos, and makes motion graphics, coordinating the tools available in the session.

Version: **7.1.1**

## What it can do

| Job | How | Backed by |
|---|---|---|
| Narrated video | research, script, narration, cuts, captions, score, quality check | bundled scripts |
| [Edit your own video](cinematic-story-studio/references/editing.md) | cuts you approve, original audio kept, optional speech subtitles | bundled scripts |
| [Motion graphics](cinematic-story-studio/references/motion.md) | animated title, number, list and comparison scenes | bundled scripts |
| [Reference-led design](cinematic-story-studio/references/visual-language.md) | analyses a reference and rebuilds its visual language | instructions; needs suitable tools |
| [Photo editing and image-to-video](cinematic-story-studio/references/image-workflows.md) | retouching, compositing, animating stills | instructions; needs suitable tools |

"Instructions" means there is no bundled code: the result depends on the image or video tools your Claude session actually has.

The bundled renderers output **9:16, 1080x1920, 30 fps, under 3 minutes**. Other formats need another tool.

## How to use it

Say what you want or upload files:

> a 45-second video about why bread rises, playful tone

> edit this video, keep my audio, no subtitles

> motion graphics inspired by this reference

On first use it asks only what is not already clear: type of job, format, visual style, video language, subtitles and font, audio, and creative freedom. It talks to you in your language; new videos default to English unless you or your saved channel settings say otherwise.

You approve the direction, the script before any paid narration, and the cuts before a final render.

## Profiles

| Profile | For |
|---|---|
| `general` | any theme |
| `film-recommendation` | films and series like a friend recommends them: no spoilers, title at the end |
| `curiosities` | facts, history, science |
| `product` | showing a product |
| `tutorial` | how to do something |

Adjust one video or create your own: [profiles.md](cinematic-story-studio/references/profiles.md). A `project.json` without a `profile` field uses the film rules.

## Rules that never bend

Truth, story before footage on new narrated videos, approval before spending credits, safe material, and honest delivery.

## Installation

### Claude (web or desktop)

1. Download this repository (**Code → Download ZIP**) and unzip it.
2. Run `python3 tools/package.py`. It creates `dist/cinematic-story-studio-v7.1.1.skill`, which is a ZIP file. Without Python, zip the `cinematic-story-studio/` folder itself.
3. In Claude: **Customize → Skills → "+" → Create skill → Upload a skill**. If the picker rejects `.skill`, rename it to `.zip`.

Code execution must be enabled. See [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Claude Code

Copy the folder to `~/.claude/skills/cinematic-story-studio/`.

## Requirements

| Item | Used for |
|---|---|
| `ffmpeg` and `ffprobe` 4.1+ | cutting, mixing, encoding |
| Packages in `requirements.txt` | image analysis, alignment, captions, score |
| A `.ttf` or `.otf` font | on-screen text (uploaded or installed) |
| ElevenLabs connector (optional) | narration; consumes credits |
| `faster-whisper` (optional) | transcription for editing; an SRT, VTT or JSON file works instead |

`bash cinematic-story-studio/scripts/setup.sh` installs what is missing into the **system Python** (`--break-system-packages`). Use a container or virtual machine if that is a problem.

## Subtitles

`"captions": {"enabled": false}` in `project.json` removes speech subtitles. The opening `hook` and `end_card` are separate: leave them empty to remove all on-screen text.

## Documentation

- [How it works](docs/how-it-works.md)
- [Customizing](docs/customizing.md)
- [Quick guide](cinematic-story-studio/GUIDE.md)
- [Changelog](cinematic-story-studio/CHANGELOG.md)

## Structure

```
cinematic-story-studio/     the skill (this is what you install)
  SKILL.md                  router: capabilities, rules, workflows
  references/               writing, production, editing, motion, image, profiles
  profiles/                 theme, duration and style presets
  scripts/                  Python and Bash pipeline
  assets/                   templates and an example
  tests/ evals/             code tests and writing evaluation cases
docs/                       documentation
tools/package.py            builds the .skill file
```

## Known limitations

- The 53 automated tests use **synthetic material**.
- The creator has made videos with the film workflow. The newer profiles, editing a real spoken video, and image workflows have not been validated in production, and `evals/` has not been run with a model.
- Local transcription was not verified: the model download was blocked in the test environment.
- Forced caption alignment is **English only**; other languages use silence anchors (about 0.3 s error). The linter's pace estimate covers English and PT-BR.
- **Copyright:** third-party footage risks Content ID claims and blocking. No fair use or monetization guarantee.
- Fonts such as Alvaro are commercial and are not included. Do not commit them.
- This repository has no license yet, so others have no formal permission to reuse it.
