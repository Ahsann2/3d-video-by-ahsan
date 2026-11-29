# 3D Video by Ahsan

A reusable production skill for creating detailed, predominantly 3D educational, engineering, mechanical, and stylized videos with Blender.

## What it provides

- Blender-first production workflow for videos up to 180 seconds.
- Detailed mechanical modeling, component relationships, cutaways, and exploded views.
- Cel/toon shading with selective outlines and rich, readable color.
- Multi-angle camera planning, detailed environments, depth of field, and selective background blur.
- Optional 2D/SVG/Grease Pencil elements and progressive hand-drawn technical annotations.
- Restrained sound effects, clean master video, and separately removable annotation layers.
- Quality gates for geometry, materials, motion, rendering, assembly, and final media verification.

## Repository layout

```text
SKILL.md
agents/openai.yaml
assets/
  icon.svg
  reference_machine_detail.png
  reference_story_style.png
references/
  blender-style.md
  engineering-detail.md
  hybrid-annotations.md
  production.md
  quality-gates.md
  visual-standard.md
scripts/
  blender_style.py
  stroke_annotations.py
  video_pipeline.py
```

## Use

Read `SKILL.md` first. It defines the workflow and links to the supporting references and scripts. For engineering or machine videos, also read `references/engineering-detail.md`. For toon shading and outlines, read `references/blender-style.md`. For 2D overlays and drawn annotations, read `references/hybrid-annotations.md`.

The workflow defaults to a clean 1080 × 1920, 30 fps master and supports requested durations up to 180 seconds. Adapt resolution, frame rate, aspect ratio, audio, and annotation mode to the project brief. The clean master contains no generic titles, captions, footers, or progress bars; optional technical annotations are designed as a separate layer/version.

## Requirements

- Blender (renderer and features depend on the installed Blender version)
- FFmpeg for media assembly and verification
- Python 3 for the helper scripts

Inspect each script's help and the production reference before running commands. Verify the installed Blender/FFmpeg versions and available render capabilities rather than assuming a particular GPU or renderer.

## Technical accuracy

Use primary references for product geometry, dimensions, mechanisms, and factual claims. Clearly distinguish measured/reference-based geometry from educational diagrams and illustrative reconstructions. Do not present an illustrative model as exact manufacturer CAD or a physically validated simulation.

## License

No open-source license has been granted in this repository. Unless a license is added, all rights remain with the respective copyright holders. The bundled reference images are included as visual direction; check their provenance and permissions before redistributing them separately.
