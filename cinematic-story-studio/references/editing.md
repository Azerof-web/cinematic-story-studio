# Editing the creator's own video

Use when the creator sends a video whose **own audio stays**: talking to camera, screen recording, a spoken demo. For footage that goes under a new narration, use the production pipeline instead.

No script and no narration credits here. "Story before footage" and "script approval before audio" are replaced by one gate: **the creator approves the cuts before render**. The other rules that never bend still hold.

## Steps
1. `project.json`: `profile`, `language`, `footage`, `output`, `build`, `font`. Optional: `max_pause` (default 0.7 s), `silence_db` (default "-35dB"), `hook`, `style`, `edit_music` (true adds a ducked score), `whisper_model` (default "small").
2. Transcribe: `edit.py project.json transcribe`. It uses faster-whisper if its model can be downloaded. Otherwise get a transcript elsewhere and run `transcribe --from file.srt|.vtt|.json`. Prefer word-level JSON (for example from the ElevenLabs transcription tool, which can cost credits: say so first, and never feed it a generated speech node).
3. Read `build/transcript.json`; correct wrong words and names with the creator.
4. `edit.py project.json propose`: writes `edit.json` (approved false) with long pauses and, with word-level timing, hesitation sounds.
5. Read the transcript for content cuts too (repeated takes, tangents) and adjust `keep`. Show the creator a plain list: what goes, why, and the new length. Never cut or reorder so that a sentence means something the speaker did not say.
6. After approval set `"approved": true`; set `layout` (`C` fills 9:16, `F` shows the whole picture over blur; use `F` for screen recordings) and `cx` (0-1, where the speaker is).
7. Optional motion graphics: `motion.py`, then `inserts: [{"at": seconds_in_the_edit, "id": "scene"}]`. The scene covers the picture while the voice continues.
8. `edit.py project.json render`, then `qc.py project.json`. Look at the sheets.

## Limits to disclose
- Cuts are suggestions from pauses and fillers; the tool does not understand content or look at faces.
- One `cx` for the whole video: if the speaker moves a lot, use `F`.
- Line-level subtitles give approximate word timing, and fillers are not cut from them.
- Lip sync and captions are not checked by ear.
- No end card; under 180 s.
