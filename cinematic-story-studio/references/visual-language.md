# Visual language analysis and reconstruction

Use this reference whenever the user provides a visual reference or asks for a specific visual style, especially motion graphics. The goal is to understand the design system and reproduce its effect with original, task-appropriate assets—not to make a superficial copy.

## 1. Inspect the reference

For a video or animation, sample representative frames across the opening, transitions, major beats and ending. Inspect the full sequence when timing or motion is central. For a still image, inspect the whole composition and important details. Do not infer motion from a single frame.

Analyse these dimensions:

| Dimension | What to identify |
|---|---|
| Composition | Aspect ratio, grid, framing, subject placement, negative space, balance, depth and visual hierarchy |
| Typography | Typeface category, weight, width, scale, tracking, line breaks, alignment, contrast, hierarchy and text animation |
| Motion | Direction, easing, speed, acceleration, overshoot, anticipation, parallax, camera movement and object behaviour |
| Transitions | Cut, match cut, wipe, mask, morph, zoom, blur, glitch, dissolve; duration and motivation |
| Rhythm | Shot length, hold time, beat pattern, sync points, density, pauses and escalation |
| Lighting | Key/fill/rim, softness, direction, contrast, practicals, glow, shadow and volumetrics |
| Colour | Palette, temperature, saturation, contrast, tonal curve and accent colour |
| Surface and effects | Grain, halation, bloom, blur, chromatic aberration, particles, distortion, texture and depth of field |
| Audio relationship | Music tempo, transient sync, sound effects, silence, voice placement and mix dynamics |
| Continuity | Repeated motifs, consistent type/layout, spatial logic, subject identity and transitions between scenes |

## 2. Separate principles from incidental details

Classify observations as:
- **Signature:** essential to the reference's recognisable language.
- **Structural:** supports readability, hierarchy or pacing.
- **Decorative:** optional texture or embellishment.
- **Content-specific:** belongs to the original subject and should be replaced with the user's material.

Infer the purpose of each signature element. For example, oversized condensed type may create urgency; a slow push-in may build tension; a hard cut on a music transient may increase impact. Reproduce the purpose, not necessarily the exact asset or parameter.

## 3. Write a compact visual specification

Before production, create a concise spec containing:
1. Target aspect ratio, resolution, frame rate and duration.
2. Composition and safe areas.
3. Typography system and hierarchy.
4. Palette, lighting and surface treatment.
5. Motion vocabulary and easing.
6. Transition vocabulary and timing.
7. Rhythm map and audio sync points.
8. Signature motifs to preserve.
9. Content elements to replace.
10. Technical risks and unavailable effects.

If the user wants speed, keep this as an internal production brief and expose only the important choices. Show a storyboard/keyframe sheet when it materially helps approval.

## 4. Translate into production

Map each visual requirement to a real available capability:
- Vector/text animation: motion graphics, SVG, HTML/CSS, After Effects-like or equivalent tools when available.
- Layered compositing: compositor or video editor with masks, blend modes and keyframes.
- 3D depth: 3D tool or a capable image-to-video model; do not fake full 3D with a flat zoom unless that compromise is acceptable.
- Generative image/video: use the connected generation tool only after checking its input, output, aspect ratio, duration and cost constraints.
- Deterministic finishing: FFmpeg/Pillow for supported transforms, encoding, crops, compositing and colour operations.

Use the simplest workflow that meets the quality target. Combine tools when necessary, but avoid unnecessary tool chains and repeated generations.

## 5. Build, compare and refine

Create a short proof-of-style or representative keyframe before producing a long sequence when the design is novel or costly. Compare the output with the reference across the signature dimensions, not pixel-by-pixel. Fix the highest-impact mismatch first: composition, typography, motion timing, colour/light, then decorative polish.

Check legibility at the intended display size, safe areas, frame edges, motion smoothness, text spelling, flicker, aliasing, temporal consistency and audio sync. Inspect the exported file, not only the editor preview.

## 6. Boundaries

- Do not claim exact recreation when only an approximation was produced.
- Do not invent measurements, fonts or effects that cannot be identified; label estimates as estimates.
- Do not reproduce third-party logos, protected characters or proprietary assets without appropriate rights. Recreate general design principles using original elements.
- Do not use a still frame as evidence for the reference's motion or rhythm.
- If a tool cannot reproduce an effect, explain the limitation and offer the closest viable alternative before spending credits on a low-probability attempt.
