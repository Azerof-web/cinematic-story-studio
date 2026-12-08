# Production

## Contents
1 Setup · 2 Visual direction · 3 Footage and budget · 4 Plan and layouts · 5 Captions · 6 Mix and delivery · 7 QC · 8 Known traps

## 1. Setup
Ask for: approved mp3, footage, whether subtitles are wanted, and (if yes) either an uploaded `.ttf`/`.otf` or a choice from fonts verified in the current runtime. Make a work directory, copy `assets/project.example.json` to `project.json` and `plan.example.json` to `plan.json`, save the approved script as `script.txt` (beat headers on their own lines). `setup.sh` installs pocketsphinx and the fonts and **never aborts on a missing dependency**: it reports what is missing and finishes, so an offline or locked-down machine still gives a usable session. Read its output before promising a check that needs the missing part.
- ffmpeg and ffprobe 4.1 or newer: `alimiter`, `minterpolate` and `ebur128` peak are used.
- `requirements.txt`: opencv-contrib (for `cv2.saliency`), numpy, scipy, pillow, pocketsphinx. Without opencv-contrib, `render.py` still runs, but every automatic `cx` falls back to the centre of the frame and must be set by hand.
- If subtitles are enabled, a usable font is required. Discover installed fonts with `fc-list : family file | sort -u` (or inspect known font directories); verify the selected family and file path. A user-uploaded `.ttf`/`.otf` can be placed in the project font folder and referenced by `font.file`. Check the font-resolution output before rendering. `captions.enabled: false` removes speech subtitles only; the hook and end card are still drawn unless `hook` and `end_card` are empty. `captions.font_source` (`environment` or `upload`) is a record of where the font came from; scripts use `font.file`.

## 2. Visual direction
Footage serves the meaning of each beat: faces for emotion, wides for setting, objects and places for ideas. Order is free. Show change: clue, reaction, threat, consequence, shift of power. Cut with intensity, not a quota. Never put a character name over an unidentified face; unidentified shots are mood only. Never use contradicting or graphic shots; in the film profile, no late-plot or name-revealing (before CLOSE) shots either. When footage does not fit: another shot, motion graphics, or generated imagery (price first, label in the note).

## 3. Footage and budget
`analyze_footage.py` makes a short-GOP H.264 working copy (OpenCV cannot read AV1; bad seeks otherwise), detects the picture area, lists cuts, and writes contact sheets of first/middle/last frames.
- Check the detected picture box; override `picture` [x,y,w,h] if wrong (dark footage fools it).
- Thresholds: slow trailers 0.12; fast trailers 0.35-0.45; montage that stays merged, re-run at 0.06 on that stretch.
- State the budget before building: unique usable seconds vs narration. A 100 s video needs about 60 clips. Ratio under 0.8 needs a remedy (more footage, slow motion, push-ins, cards, long shots reused at non-overlapping offsets); say so first.
- Prefer 1080p sources: 480p in full-height crop is about 4x upscale.

## 4. Plan and layouts
`plan.json` is a list in timeline order: `end` (timeline seconds), `src` [start,end], `layout`, `cx`, optional `crop_h`, `label`. Last `end` = narration length. Cut on sentence and beat times printed by `align.py`.
- **C** full-height 9:16 crop: faces. **M** square over blurred background: subjects. **F** full width over blurred background: wides and cards.
- `cx` is the subject centre as a fraction of picture width (0-1); `[a,b]` pans; null = saliency guess.
- `crop_h` (fraction of picture height, from the top) drops burned-in subtitles.
- Run `render.py --preview` and read it at full size: saliency misses close-up faces and misfires on dark shots. After changing a plan, re-check every `cx`.
- Speed = source / timeline. Aim 0.6x or faster; the renderer never slows below `min_speed` (0.5) and freezes the last frame for the rest. It lists those shots; replace where possible.
- Never reuse overlapping source ranges (renderer refuses unless the shot has `"reuse_ok": true`).
- Add 0.5-0.9 s start padding on fade-ins. Keep logos and watermarks outside the crop.
- Applied automatically: 7% push-in (C), 5% (M), frame-blend slow motion, gamma lift on dark shots, exact frame counts.

## 5. Captions
Run `captions.py` whenever anything is written on screen. With `captions.enabled` false it draws only the hook and end card. Subtitles use uppercase, up to 3 words, broken at punctuation and measured width (about 930 px), in a separate ASS file so timing or font fixes need only `captions.py` and `assemble.py`.
Timing: `align.py` uses forced alignment for English (about ±0.1 s) and silence anchors for every other language (about ±0.3 s). Missing names: add `align_subst` with similar dictionary words (alignment only; captions unchanged). Too many missing: `--method silence` (about ±0.3 s). Never spread by character count alone. Do not snap captions to silence ends. Never claim it was checked by ear.
Alvaro: creator uploads `alvaro.zip` each session; commercial licence must be confirmed before monetizing; do not redistribute. Alvaro metrics differ from Anton: look at a frame.

## 6. Mix and delivery
`assemble.py` ducks the score under narration, then measures and corrects loudness until it is inside the window (earlier videos drifted to -17.8 LUFS with a one-pass chain), limits peaks without auto-level, and lowers the bitrate until under 30 MB. Container changes do not shrink files at equal quality.

## 7. QC
`qc.py` checks codec, size, fps, duration, bytes, loudness, true peak, faststart, black stretches, and writes a frame sheet. Then look yourself: faces centred, no wrong sub-shot inside a montage, no gore, subtitles, logo or early title; hook and end card readable.

## 8. Known traps
- A still needs `-loop 1 -framerate 30` or it vanishes after one frame.
- `-t` trims come out 1-3 frames short: pad with `tpad`, cut with `-frames:v`.
- ASS: `{\pos()}` goes in the Text field. Anton draws the multiplication sign as a dot.
- Film grain once inflated a file to 235 MB.
- Google Drive download returns base64: not viable for large files. Chat upload limit about 30 MB.
