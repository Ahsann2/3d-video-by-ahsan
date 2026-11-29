---
name: 3d-video
description: Create highly detailed Blender 3D videos up to 180 seconds, with informative multi-angle cameras, rich clear colors, detailed environments, selective background blur, cel/toon shading, outlines, accurate mechanical components, textured materials, restrained SFX, optional animated 2D/SVG elements, and clean hand-drawn technical annotations. Use for 3D explainers, engineering or machine animations, cutaways, exploded views, historical reconstructions, stylized stories, hybrid 3D/2D videos, or requests for 3d-video.skill. Produce actual rendered video and reusable source rather than only a script or storyboard.
---

# 3D Video

Create a finished, predominantly 3D film with deliberate geometry, materials, motion and framing. Use Blender as the main scene and rendering tool. Treat visible detail and clarity as release requirements. Continue refining concrete defects before delivery; do not manufacture delays, inflate code/file sizes or substitute elapsed time for quality.

## Establish the job

Use the user's current instructions first. Infer ordinary choices and continue authorized work without repeated approvals. Use these defaults when unspecified:

| Setting | Default |
| --- | --- |
| Duration | 60 seconds; support the requested length up to 180 seconds |
| Format | Native 1080 × 1920, 30 fps; adapt when requested |
| Main visual | Real modeled and animated 3D scenes |
| Shading | Detailed cel/toon look with selective outlines and distinct materials |
| Color | Clear, rich, moderately saturated colors with readable highlights and shadows |
| Camera | Complementary angles that reveal different forms, relationships and actions |
| Environment | Detailed contextual scenery with foreground, middle-ground and background depth |
| Focus | Selective background blur where useful; keep the explanatory subject sharp |
| Presentation | Clean frame without generic headings, captions, footer or progress bar |
| Explanation | Optional sparse arrows, quantities and labels drawn progressively |
| Audio | Restrained SFX only; no voiceover/music unless requested |
| Narration text | Supply separately in the user's language when needed |

Treat 180 seconds as a ceiling, not a target to fill. At 30 fps, this is 5,400 actual output frames. Do not extend a short loop or a few stills merely to reach three minutes.

Read [visual-standard.md](references/visual-standard.md) and inspect both bundled reference images for new visual direction. Read [engineering-detail.md](references/engineering-detail.md) for machines, mechanisms, vehicles and cutaways. Read [blender-style.md](references/blender-style.md) before choosing the renderer, shaders and outlines.

## 1. Verify environment and evidence

1. Verify the actual executor, workspace, Blender/FFmpeg versions, CPU/GPU, memory and disk. Use the available ChatGPT executor unless a user device was explicitly selected. In this owner's setup, `@read` is TUF and `@v-aer` is another machine: never mix them or substitute one for the other. Use `@obsidianmcp` only in an explicitly authorized `@read` workflow.
2. Use available free local tools. Do not connect a paid renderer, rent hardware or request provider credentials. Do not assume EEVEE is a CPU fallback or that every Blender build provides the same capabilities.
3. Inspect supplied images, models, videos, scripts and audio. Separate art direction from evidence for dimensions or historical facts. Research material technical/factual claims from primary sources and record sourced, measured and illustrative properties separately.
4. Initialize a new scoped job with `scripts/video_pipeline.py init <job-directory>`. Keep source, assets, audio, frames, QA and output separate. Reuse earlier work only with known provenance/version.

## 2. Plan a complete film

Create a brief with purpose, audience, duration, aspect, style, audio and annotation mode. Create a shot plan covering every frame, with visible parts, action, camera, references, SFX cues and optional annotations. Use one integer frame timeline.

Include informative multi-angle coverage and record the environment, color direction and focus intention for each shot, following [visual-standard.md](references/visual-standard.md). Let new angles reveal construction or action while preserving spatial orientation; do not fill the film with an arbitrary continuous orbit.

Make the mechanism, contact, flow or transformation the central visible action. Use establishing, close-detail, cutaway/exploded and operation views when helpful. Let each shot explain one visible relationship, and preserve spatial understanding across cuts. Hold long enough to read a meaningful mechanical cycle.

For stories or reconstructions, establish object/actor relationships and event order through scenes. Keep unsupported exact geometry and sensational effects clearly illustrative in the accompanying description. Do not label an illustration as factory CAD, a terrain survey or a recorder-accurate reconstruction.

For longer videos, add substantive component reveals, causal stages and camera coverage. Keep key mechanisms and hero objects in real 3D; use 2D elements to support them.

## 3. Build detailed geometry and materials

Build an inventory of components, references/proportions, pivots, interfaces, materials and visibility. Refine primary silhouette, secondary functional construction and surface detail in that order.

Model relevant housings/wall thickness, shafts, seats/bearings, gears, pistons/rods, valves, ducts, ports, flanges, fasteners, gaskets, wiring and mounts. Make connections and clearances coherent. Do not decorate an inaccurate mechanism with random hardware.

Give every visible asset credible surface treatment. Distinguish metal, paint, rubber, glass, fabric, rock and vegetation. Match motifs, livery, seams and markings to the reference or declared design. Control UV scale, grain/brush direction, roughness and wear. Model details affecting silhouette, contact, shadows or cut edges; use suitable normal/roughness maps for surface-only detail.

Judge detail at the closest intended camera distance. Polygon counts and texture dimensions alone are not evidence. Inspect normals, bevels, scales, coplanar faces, intersections, floating parts and UV seams. Inspect interiors exposed by cutaways/exploded views. Keep supporting objects finished as well as the hero.

Use expressive poses, faces, hands and silhouettes for characters. Faceting may be an intentional character style; preserve the detailed construction of a hero machine.

Build the visible setting to the same deliberate standard: floors, architecture, terrain, vegetation, props, fixtures and their materials. Inspect scenery from every planned angle and focus change. Use background blur to direct attention after constructing the environment, never to conceal missing or unfinished scenery.

## 4. Develop the Blender look and motion

Use [blender-style.md](references/blender-style.md) and `scripts/blender_style.py`. Treat Toon BSDF, Shader-to-RGB, Freestyle, Grease Pencil Line Art and hull outlines as distinct techniques with renderer/version constraints. Test the chosen path on actual output.

Keep coherent shading bands, palette, light direction and material-specific highlights. Use selective outer contours, overlaps and essential creases rather than outlining every polygon. Calibrate line weight at final resolution and inspect thin parts/internal details over nearby frames.

Favor clear, rich color with moderate saturation, stable component colors and purposeful value separation. Preserve texture, shadow and highlight detail under the final color transform. Set the camera's focus target and depth of field per shot: keep interacting parts and the full relevant motion range readable, while allowing controlled background softness and motivated focus transitions.

Use controlled bevels/normals and lighting to reveal structure. Preserve distinct materials and avoid flattened plastic, clipped metal highlights and noisy surfaces. Match camera/lens, exposure, color management and shadows across reused passes.

Rig from meaningful pivots and coupled relationships. Check gear ratios/directions, piston/rod travel, belts, bearings, valves, collisions and travel limits. Use one time source for related parts. Distinguish illustrative slow motion from physical speed; do not attach an inaccurate RPM label to a convenient rotation.

Use purposeful stable camera paths, adequate clipping and focus. Keep important contacts and flow visible. Tune fire/smoke/fluids/particles to scene scale; retain caches and inspect their actual bounds, late frames and transitions.

## 5. Integrate 2D and drawn annotations

Read [hybrid-annotations.md](references/hybrid-annotations.md). Use SVG, Grease Pencil, camera-facing elements, Remotion or HyperFrames only where useful. Inspect the current/installed toolchain before adopting a framework; Blender + SVG + FFmpeg is sufficient.

Ground 2D people/small objects with matching perspective, scale, occlusion, contact, lighting, palette and line weight. Keep the principal explanatory mechanism in real 3D.

Keep a clean master free of editorial overlays. Physical object markings remain part of its design. Create a separate annotated version when useful/requested:

- Tie arrows, circles, brackets, short labels and meaningful quantities to visible actions.
- Reveal actual strokes progressively. Draw digits/units in readable order; do not pop in a completed number or only fade it in.
- Use `scripts/stroke_annotations.py` for supported glyphs/strokes. Extend vector paths or use a verified stroke-font route for unsupported writing; never silently fall back to static text.
- Track anchors with object/camera motion and respect depth where appropriate. Keep the contact/flow region unobscured.
- Use sparse annotations with adequate hold time. Avoid persistent dashboards, chapter counters, dense subtitles, arbitrary statistics, watermarks and blanket text-backing gradients.

Keep annotations removable. Fulfill text-removal requests by clean recomposition, without cropping, blurring or painting over the video.

## 6. Build audio and timing

Default to original or appropriately licensed quiet SFX with soft entries/exits and no clipping. Support the visible mechanism/environment; leave space for separately recorded narration. Do not inherit mandatory voiceover/caption behavior from another skill.

When voice is requested, use supplied audio or an available authorized free local route. Measure the waveform before finalizing the timeline. Distinguish planned reading slots from measured alignment, and do not infer correct pronunciation from numeric audio checks.

Mix intentionally to the exact timeline. Start restrained SFX near the approved project's low level (roughly −27 LUFS when appropriate), then judge context; this is an editorial starting point, not a universal standard. Measure the encoded audio and audition when available. Report only checks actually performed.

## 7. Qualify and render

Read [production.md](references/production.md) and [quality-gates.md](references/quality-gates.md). Use `blender-local-render` when available for additional render operations while retaining this job's requirements.

1. Inspect native-resolution control stills for the hero, closest detail, cutaway, difficult outline intersection and largest effect. Label reduced drafts honestly.
2. Inspect short motion samples of mechanisms, camera changes, outlines, drawing annotations and effects. Check shimmer, line popping, flicker, visibility and collisions. A still does not qualify animation.
3. Close visible geometry/material/camera defects before full production. Choose samples/denoising from measured comparisons; do not prescribe a universal low sample count or quietly lower final resolution.
4. Measure representative light/heavy/late-frame time, memory and storage. Give an honest estimate range and use bounded resource limits, numbered frames, fingerprints and durable checkpoints.
5. Freeze qualified source per pass; resume only verified complete frames from that version. Invalidate affected passes/ranges explicitly after an asset, camera, material or simulation change.
6. Reuse background plates only for fixed cameras, matching camera/lens/lights/color/frame size. Integrate shadows/reflections/depth and protect effect/shadow crop bounds. Inspect seams and newly exposed regions.
7. Preserve native rendering. Never substitute an upscaled preview, generated still montage or short loop for the requested film.

## 8. Assemble and deliver

Use `scripts/video_pipeline.py` with the native sequence or cropped-layer contract. Produce the clean master first; create an annotated variant separately when needed. The assembler adds no titles/interface graphics of its own.

Verify actual decoded frames, duration, fps, native dimensions, H.264/yuv420p, audio presence/duration and full-file decoding. Inspect encoded contact sheets and critical motion/frames: first/last, every cut, close-up, largest effect and annotation start/middle/end. Numeric checks do not replace visual inspection.

Deliver the requested MP4 and separate narration text when needed. Retain the editable `.blend`, source, packed/relative textures, simulation caches and a concise factual/visual record. Persist expensive recovery assets and final files through the authorized file workflow. Verify large archives and exclude unrelated runtimes/private credentials.

Report the actual format, outcome and material illustrative limits. Do not claim photo realism, exact CAD/physics, audio audition or a completed full-length render without evidence. Complete the authorized movie rather than stopping at a storyboard or test clip.

## Resources

- `assets/reference_story_style.png`: supplied stylized-character direction.
- `assets/reference_machine_detail.png`: supplied mechanical/material direction.
- [visual-standard.md](references/visual-standard.md): multi-angle coverage, rich color, detailed environments, depth of field and clean presentation.
- [engineering-detail.md](references/engineering-detail.md): mechanical construction/materials/motion.
- [blender-style.md](references/blender-style.md): renderer-aware toon/outline helpers.
- [hybrid-annotations.md](references/hybrid-annotations.md): 2D integration and drawn annotations.
- [production.md](references/production.md): job schema, native layers, audio and assembly commands.
- [quality-gates.md](references/quality-gates.md): required evidence before release.
- `scripts/blender_style.py`: capability-aware look-development helpers.
- `scripts/stroke_annotations.py`: deterministic vector-stroke animation.
- `scripts/video_pipeline.py`: initialization, native assembly and media verification.
