# Still-image editing and image-to-video workflows

This module covers independent photo editing, image preparation for video, and animation of still images. A still image is a valid final deliverable; it does not need to become a video.

## 1. Intake and source protection

Identify the source image, requested result, intended use, target dimensions/aspect ratio and whether the user expects a photorealistic or stylised result. Inspect the image before editing. Preserve the original file and work on a copy or a new output. If the desired change is ambiguous, ask one direct question; otherwise proceed.

## 2. Choose the correct editing method

| Requested operation | Preferred method |
|---|---|
| Crop, resize, rotate, format conversion | Pillow or image editor |
| Exposure, white balance, contrast, saturation, tone curve, sharpening | Photo editor or Pillow for controlled basic adjustments |
| Retouching, object removal, generative fill, background replacement, complex relighting | Semantic image-editing/generation tool, if available |
| Stylisation or visual reinterpretation | Image generation/editing tool, preserving requested subject details |
| Layered compositing, masks, typography, precise layout | Layer-capable editor, vector/compositing tool or scripted layers |
| Upscaling or restoration | Dedicated upscaler/restoration tool, if available; disclose that invented detail may appear |

Do not claim semantic object removal, realistic reconstruction, identity preservation or professional retouching from Pillow/FFmpeg alone. Discover a suitable tool first. If none is available, state the limitation and offer the best deterministic alternative.

## 3. Editing procedure

1. Record source dimensions, orientation, colour mode and file format.
2. Identify what must remain unchanged: subject identity, facial features, product geometry, text, logos, architecture or other details.
3. Plan edits in order: composition → global tone/colour → local retouching → effects/stylisation → output sizing and sharpening.
4. Use non-destructive layers or separate outputs whenever supported.
5. Generate/edit a preview at an appropriate resolution before expensive high-resolution processing.
6. Inspect edges, fine details, text, hands/faces, repeated patterns, shadows, reflections and background seams.
7. Export to the requested format and dimensions; retain a high-quality master when appropriate.

## 4. Image-to-video

Before animation, define:
- Camera move: push-in, pull-out, pan, tilt, orbit or locked camera.
- Depth plan: foreground, subject and background layers; parallax direction and amount.
- Subject motion: what may move and what must remain still.
- Atmosphere: fog, rain, dust, light rays, particles, foliage, water or other effects.
- Duration, frame rate, aspect ratio and loop behaviour.
- Continuity constraints: preserve subject identity, clothing, object geometry, text and scene layout.

Use depth maps/layer separation for parallax where possible. Do not add movement that changes the meaning or damages the subject. For image-to-video models, use a low-cost/short preview when possible, inspect temporal consistency and disclose generated artefacts.

## 5. Delivery and rights

Deliver the edited image independently when requested. State the output format, dimensions and any material limitations. Never overwrite the source. Do not imply that an uploaded or referenced image is licensed for commercial reuse; ask about rights when that affects publication or monetisation.
