# Narration, credits and registry

## One request, one generation
1. Search the audio registry in living memory for an equivalent approved asset.
2. Script approved? Ask in the same approval message whether the creator prefers to generate the take in the ElevenLabs app (they may hand-edit intonation; an unused take once cost about 1,637 credits).
3. Price with `estimate_only`; compare with balance if the usage tool works (it has returned permission errors). Cost on eleven_v4 is roughly 1 credit per character (about 1,270-2,050 per video); flash about half.
4. Generate with `generations_count = 1`, using `tts.txt` exactly.
5. Record immediately: date, text, voice, model, credits, flow, node, session, generation ID, status.
6. The shell cannot download generated audio: say so at once and ask for the mp3.
7. Retry only after an explicit failure or unusable output.

## Never
- Run `creative_transcribe_audio` with a speech node as input: it regenerates and charges twice (cost once about 1,689 credits). Caption timing comes from `align.py`.
- Use the voice switcher on an existing node.
- Trigger generation from editing or assembly.
- Regenerate an asset marked COMPLETED.

Tool names and behaviour can change; read the connector's own description before the first call, and keep these safeguards.

Music is synthesized locally by `music.py` (no service, no copyrighted library; matters for Shorts over 60 s).
