# Motion graphics

`motion.py project.json` reads `motion.json` (or the file in `motion`) and writes `build/motion/<id>.mp4` at 1080x1920, 30 fps, plus `build/sheet_motion.jpg`.

| type | fields | shows |
|---|---|---|
| `title` | `text`, optional `subtitle` | title rising in with an accent bar |
| `number` | `value`, `label` | large number counting up |
| `list` | `items` (max 5), optional `heading` | items appearing one by one |
| `compare` | `left`, `right` | two sides with "VS" |

Common: `id`, `seconds` (0.5-30, default 3), `theme` (`background`, `text`, `accent`). `motion_theme` in project.json sets the theme for all scenes.

```json
[{"id": "intro", "type": "title", "text": "Why bread rises", "seconds": 2.5},
 {"id": "half", "type": "number", "value": "50%", "label": "of the lift", "seconds": 3}]
```

## Using a scene
- **Narrated video:** a plan.json shot `{"end": 6.0, "motion": "intro"}` (no `src` or `layout`). A shorter scene holds its last frame. A plan made only of motion shots needs no footage; narration is still required.
- **Edited video:** `inserts` in edit.json.

Numbers and claims on screen follow the truth rule: source them. Keep text short, and look at the sheet before using a scene. Captions are drawn over the lower part of the frame, so check a five-item list in the final video. New scene types go in `scripts/motion.py` with a test.


## Reference-led and advanced motion design

The bundled renderer currently supports the four scene types above and outputs 1080x1920 at 30 fps. Treat it as a lightweight native option, not the limit of the studio's motion-design capability. When the brief or reference requires kinetic typography, masks, complex easing, 3D, particles, layered compositing or a different aspect ratio, analyse the reference using `visual-language.md` and discover a suitable available motion-design, compositing or generation tool. Do not force a complex reference into the four bundled templates.

For every reference-led job, create a concise visual specification and a short proof-of-style/keyframe when useful. Match composition, type hierarchy, timing, easing, transitions, lighting, colour and audio sync. Use original assets and preserve the design principles rather than copying protected source artwork. Inspect the exported result for legibility, smoothness, continuity and sync.
