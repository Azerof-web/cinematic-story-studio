# Profiles: theme, duration and style

A profile is a JSON file in `profiles/`. It switches rules on top of the same base: six beats, one pipeline, same quality gate.

| Profile | For | Title last | Curiosity method | Narration may describe the screen | Format bands (s) | Also read |
|---|---|---|---|---|---|---|
| `general` | any theme | no | yes | no | short 15-60, medium 60-120, long 120-179 | - |
| `film-recommendation` | films and series, no spoilers | yes | yes | no | short 28-35, film 90-170, series 100-180 | profile-film-recommendation.md |
| `curiosities` | facts, history, science | no | yes | no | short 20-45, medium 45-90 | - |
| `product` | showing a product | no | yes | yes | short 15-40, medium 40-90 | - |
| `tutorial` | how to do something | no | no | yes | short 30-60, medium 60-120, long 120-179 | - |

Notes per profile:
- **curiosities:** each number or "first/biggest" claim needs a source.
- **product:** state only features and results the creator can show; say in the delivery note if the video is advertising or sponsored. The platform may require a paid-promotion disclosure.
- **tutorial:** order steps as the viewer will do them; say what is needed before step one; show each action on screen.

## Choosing
Ask for theme, audience, duration, tone/style and language when the request or the living memory does not give them. Recommend a profile in one line. Record `profile` in project.json. A project with no `profile` field is treated as `film-recommendation`, which is what older projects were written for, so always set it on new ones.

## Adjusting one video
In project.json:
- `target_seconds`: `[min, max]`, wins over `format`. The ceiling stays under 180 s.
- `words_per_second`: pace for the chosen voice or another language.
- `rules`: override any profile setting, e.g. `{"title_last": true}`.
- `style`: `{"caption_colour": "#FFE600", "max_words": 2}`.
- Tone, voice and persona are written in the script and recorded in the living memory.

## A new profile
Copy `profiles/general.json`, change what differs, and save it as `profiles/<name>.json` (permanent) or next to project.json (then `"profile": "my-style.json"`). Settings: `title_last`, `curiosity`, `chronology_check`, `max_names` (number or null), `beat_share` (`{BEAT: [min%, max%, tolerance]}` or null), `formats`, `allow_phrases` (lifts a default banned phrase), `banned_phrases`, `style`. A misspelled setting is rejected. Write the profile's judgement rules (tone, voice, what never to say) in the living memory or a short reference file.

No profile can switch off the rules that never bend in SKILL.md.
