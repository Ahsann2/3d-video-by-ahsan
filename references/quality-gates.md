# Quality gates

Use these as production decisions. Retain concise evidence in the job's `qa/` directory. The requested movie must actually exist before announcing completion.

## Brief and factual gate

- Confirm duration/frame count, aspect, visual direction, audio and annotation mode. Record informative camera angles, palette, environment layers and focus intent in the shot plan.
- Separate sourced/measured facts from artistic approximations. Retain source URLs and references.
- Resolve missing facts that change the mechanism/story; use explicitly illustrative geometry where dimensional evidence is unavailable.
- Cover the timeline without accidental gaps, overlap or padding.

## Geometry gate

- Compare silhouette/proportions from multiple camera angles.
- Inspect functional details in the closest shot: interfaces, ports, wall thickness, fasteners, seals, internals and connected cables/ducts.
- Check transforms, normals, bevels, coplanar faces, intersections and floating objects.
- Inspect newly exposed cutaway/exploded surfaces, not just the outside shell.
- Finish visible supporting objects, floors and backgrounds as well as the hero; inspect depth layers and scenery exposed by every planned camera angle or focus change.

## Material and style gate

- Confirm material identity, UV/pattern scale, markings and appropriate wear.
- Check native-resolution line weight and narrow gaps around teeth, screws, eyes and fingers.
- Preserve shape under shading bands; avoid clipped highlights, uniform plastic, texture stretching and excess noise.
- Inspect environment, exposure, lights, contact shadows and reflections together; verify rich, distinct colors without clipped channels, crushed shadows or competing background contrast.
- Check material/color continuity across angles and confirm foreground, middle-ground and background remain coherent when camera parallax reveals them.

## Mechanism and temporal gate

- Inspect a meaningful mechanism cycle and extreme positions: ratios, directions, travel, pivots, collisions and clearances.
- Check that camera changes add information and preserve spatial orientation and mechanism phase where action is continuous. Verify clipping, occlusion, speed and transform continuity.
- Check readable focus across the full action and nearest/farthest relevant parts; background blur must not soften a technical contact or interacting component. Inspect focus transitions, defocus halos and outline compatibility.
- Render a short moving sample for outline instability, texture crawl, denoise flicker and effects crossing crop boundaries.
- Check simulation scale/contact/domains/cache mapping and late heavy frames, not only the first spark.
- Keep speed labels consistent with the timing model; disclose illustrative slow motion in accompanying material where necessary.

## Hybrid and annotation gate

- Keep 3D as the principal medium. Check 2D perspective, scale, occlusion, anchoring, palette and line weight.
- Inspect before drawing, partial strokes, complete writing and exit. Numbers must be written progressively.
- Verify units, directions, anchor placement under camera motion and behavior across cuts.
- Inspect the clean master independently: no titles, subtitles, footer, counters, progress line or text-backing shade.
- Distinguish physical object markings from editorial overlays unless the user asks to remove those markings too.

## Render gate

- Inspect native control stills and relevant motion samples before full production.
- Detect renderer/denoiser/build capabilities and test them. Run Blender automation with `--python-exit-code 1`; confirm the expected frame exists and fully decodes.
- Measure light/heavy-frame time, memory and disk; retain resumable numbered frames.
- Freeze source identity per pass and verify complete dimensions/crop metadata/fingerprints before resuming.
- Match plate camera/lens/light/color settings; inspect shadows, reflections, feather boundaries and newly visible pixels.
- Package essential textures, links and caches. Open the saved `.blend` with its relative/packed inputs before claiming portability.

## Encoded-file and delivery gate

- Use `video_pipeline.py verify` for decoded frame count, duration, resolution, fps, codec, pixel format, audio and full-file decoding.
- Inspect the compressed result at the beginning/end, cuts, close details, largest effect, smallest annotation and closing shot.
- Measure audio level/peak and cue timing; audition when available. Numeric checks do not prove subjective sound quality or pronunciation.
- Keep clean/annotated outputs separate. Persist final files and expensive recovery assets through the authorized file workflow.

Fix concrete failures before release. Do not ship a blockout as a detailed final, a short loop as a three-minute movie, a static montage as 3D animation, or an upscaled preview as native high resolution. Do not qualify a whole production from a tiny benchmark. If a real capability/access limitation prevents completion, preserve work and explain that specific limitation.

Once the required checks pass, deliver. Avoid repeated optional audits that do not resolve a remaining risk.
