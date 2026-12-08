# Cinematic Story Studio — quick guide

You can start with a sentence or upload files. Examples:
- "Create a 45-second cinematic video about this idea."
- "Edit this video, keep the original audio and make the pacing tighter."
- "Retouch this photograph and give it a premium editorial look."
- "Animate this landscape with a slow camera push and subtle atmospheric movement."
- "Build motion graphics inspired by this reference, but adapt the visual language to my content."

## What it can coordinate

- Video direction, scripts, hooks, retention, editing, captions, audio and delivery.
- Editing photographs as standalone outputs.
- Animating still images for video.
- Motion graphics, kinetic typography, infographics and transitions.
- Optional narration, music and sound design.
- Discovery and orchestration of available tools, connectors and skills.

## First use

The studio establishes only the preferences it needs: type of job, output format, visual style/reference, video language, whether subtitles are wanted, audio choice and creative freedom. Internal instructions and technical prompts are maintained in English; English is the default video language, but the user can request another supported language. If subtitles are wanted, choose either an uploaded `.ttf`/`.otf` font or a font verified as installed in the current Claude runtime. It should infer what is already clear from your files and avoid repeating setup questions. Confirmed durable preferences are saved in living memory.

## Visual references

A reference is analysed for composition, typography, movement, transitions, rhythm, lighting, colour, texture, effects and audio sync. The studio reconstructs the underlying visual language with original elements instead of merely copying the surface.

## Current technical boundary

The bundled Python video/motion pipeline is designed around 9:16, 1080x1920, 30 fps and short-form delivery. For other formats or advanced image/video operations, the studio must discover a suitable tool in the current environment or disclose the limitation. It must not pretend an unavailable capability exists.

## Language and subtitles

The conversation language and video language are separate. Default new videos to English unless the user or saved channel settings specify another language. Always ask whether subtitles are wanted when this is not already clear. When enabled, offer an uploaded font or a verified installed font; when disabled, do not create or burn in subtitles.

## Approval and cost

The studio should make routine reversible decisions autonomously. It must ask before paid generation, credit-consuming narration, material scope changes or irreversible choices. It should state meaningful limitations and inspect the final output before claiming completion.
