# Detailed geometry with cel / toon shading

## Contents

1. [Set the visual contract](#set-the-visual-contract)
2. [Choose a render route](#choose-a-render-route)
3. [Use the helper](#use-the-helper)
4. [Preserve material identity](#preserve-material-identity)
5. [Control outlines](#control-outlines)
6. [Model bevels and normals](#model-bevels-and-normals)
7. [Light and frame the subject](#light-and-frame-the-subject)
8. [Verify moving images](#verify-moving-images)

## Set the visual contract

Keep two decisions separate: **how much form exists** and **how that form is shaded**. A toon engine can retain modeled manifolds, cast ribs, recessed sockets, flange thickness, rubber seals, cable routing and individual fasteners. Stylization does not justify replacing an identifiable mechanism with loosely arranged boxes and cylinders.

Translate a reference into observable decisions before modeling: silhouette, proportions, component density, facet treatment, palette, shadow transitions, highlight shapes, outline weight, material pattern, camera distance and motion. Use the supplied character example for expressive poses, deliberate planes, readable silhouettes and clear light/shadow groups. Use the engine example for component completeness, shaped tubing, machined interfaces, layered assemblies and convincing material differences. Combine those properties when requested; do not assume that the engine must become photorealistic or that every object must use character-style facets.

Start with a restrained set of broad tonal families, dark colored outlines, clear contact shadows and a small number of controlled highlight shapes. Preserve enough geometric resolution for the final camera. Keep intentional character facets, but make round shafts, hoses and bearing races convincingly round when the reference calls for them. Treat this as art direction, not a universal polygon budget.

Render a representative close shot before producing the rest of the asset family. Include a curved metal part, flat painted surface, tiny fastener, dark seal, textured patch and an overlapping contour. Establish the style using the actual camera, final aspect ratio and color-management settings.

## Choose a render route

| Route | Use when | Explicit limitation / gate |
|---|---|---|
| CPU Cycles + Toon BSDF + Freestyle | The verified executor has a Cycles/Freestyle build and a dependable CPU path is needed | Verify with a real render. Toon BSDF uses stylized diffuse/glossy lobes; it is not an arbitrary discrete color-ramp system. |
| EEVEE + Diffuse → Shader to RGB → constant Color Ramp + Freestyle | A working graphics backend has been demonstrated and exact artist-selected bands are useful | Shader to RGB is EEVEE-only. Never switch this graph to Cycles unchanged. |
| Toon plus a restrained Principled contribution | Brushed metal, paint, rubber or clear material differences need additional reflection/roughness cues | Calibrate the mix per material. A large continuous contribution can erase the intended cel appearance. |
| Authored geometry / line-rendering alternative | Freestyle is unavailable or a scene needs a different line method | Build and test that route explicitly; never silently drop outlines or assume a generic inverted hull works in every engine. |

Blender documents the **Toon BSDF as Cycles-only** and **Shader to RGB as EEVEE-only**. Multiple lights, indirect illumination and blended finish shaders can introduce more than the desired few tones. For the Cycles route, control those sources before trying to force palette precision with unrelated nodes. Sources: [Toon BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/toon.html), [Shader to RGB](https://docs.blender.org/manual/en/4.5/render/shader_nodes/converter/shader_to_rgb.html).

Treat EEVEE as a graphics-backed renderer. Blender's manual describes it as GPU rasterization and does not offer it as a software CPU-rendering fallback. An accepted engine identifier alone says nothing about whether the graphics context will initialize in a headless executor. Source: [EEVEE limitations, CPU rendering](https://docs.blender.org/manual/en/latest/render/eevee/limitations/limitations.html).

Run `blender -b --python-exit-code 1 --python /absolute/path/to/scripts/blender_style.py -- --probe` using the verified Blender executable. The helper checks compiled Cycles/Freestyle features and accepted engine assignments; it restores the existing engine afterward. Avoid relying only on the static RNA engine enum: runtime-registered engines can be absent there. Read `render_verified: false` literally; it becomes a production-ready route only after a small actual render succeeds.

Check denoiser availability independently. A valid Cycles build may omit OpenImageDenoise. The helper reports its optional Cycles-module build flag when available, retains `null` for unknown, and rejects `denoise=True` unless CPU OIDN is reported available. This optional probe may change with Blender versions; an actual denoised render remains the verification step. Native sampling with `denoise=False` is the explicit alternative, not an unnoticed change of output quality. Set `--python-exit-code 1` for automated scripts and verify expected output frames in addition to the exit status.

The helper's CPU material, outline and bevel path has been exercised on Blender 4.3.2. Discover capabilities and repeat the smoke render for another build. Do not assert compatibility with an untested Blender release merely because it imports the module.

## Use the helper

Import the script from a scene-building script executed by Blender. Pass the resolved skill directory; do not hardcode a device or assume a path on a different computer.

```python
import sys
from pathlib import Path
import bpy

skill_root = Path("/verified/path/to/this/skill")
sys.path.insert(0, str(skill_root / "scripts"))
import blender_style as style

scene = bpy.context.scene
print(style.capabilities(scene))
style.configure_cycles_cpu(scene, threads=3, samples=64, denoise=False)
style.configure_freestyle(scene, line_px=1.5, crease=False)

paint = style.cycles_toon_material(
    "Blue painted housing", style.srgb_hex("#466C81"),
    diffuse_size=0.55, diffuse_smooth=0.025,
    specular=0.06, shadow_lift=0.025,
)
metal = style.cycles_toon_material(
    "Machined steel", style.srgb_hex("#A0B1B9"),
    specular=0.20, finish_mix=0.15,
    metallic=1.0, roughness=0.30,
)
# Assign to an actual modeled mesh:
housing.data.materials.append(paint)
style.add_bevel(housing, width=0.002, segments=3, smooth=True)
style.assert_material_engine(paint, scene.render.engine)
```

Treat numeric settings above as a starting point in a scene with consistent units, not a universal recipe. The helper deliberately leaves resolution, camera, world, exposure, frame range and light design to the project. It defaults to three CPU threads to avoid taking over a shared executor; set a deliberate allocation for production. Its color tuples are **scene-linear**; `srgb_hex` converts familiar palette swatches.

The material factories cover opaque surfaces; a color's alpha does not create shader transparency. Build glass/transparent materials explicitly and test their outline integration. `configure_freestyle` selects visible silhouettes, borders and marked edges. `exclusive=True` disables other line sets without deleting them, preventing Blender's default line set from drawing a second overlapping stroke. Pass `exclusive=False` only when other sets are intentional. It sets absolute pixel width and composites lines into the beauty render. Adapt the function deliberately if separate line passes are needed.

Use `smooth=None` to preserve face shading, `smooth=True` for smoothly shaded manufactured surfaces, or `smooth=False, weighted_normals=False` for deliberately faceted forms. The bevel helper refuses non-unit **object** scale; parent scale still changes world-space width. Resolve transforms and units before rigging, and inspect the evaluated result.

Keep imported/procedural textures in the material:

```python
tree = paint.node_tree
image_node = tree.nodes.new("ShaderNodeTexImage")
image_node.image = bpy.data.images.load("/verified/asset/albedo.png")
style.attach_base_color(paint, image_node.outputs["Color"])

normal_tex = tree.nodes.new("ShaderNodeTexImage")
normal_tex.image = bpy.data.images.load("/verified/asset/normal.png")
normal_tex.image.colorspace_settings.name = "Non-Color"
normal_map = tree.nodes.new("ShaderNodeNormalMap")
tree.links.new(normal_tex.outputs["Color"], normal_map.inputs["Color"])
style.attach_normal(paint, normal_map.outputs["Normal"])
```

Supply the correct UV layer and texture scale; the short example assumes those are already authored. `attach_base_color` feeds the toon diffuse, shadow lift and optional finish while keeping highlight color independent. `attach_normal` connects applicable shader normals. For an optional Principled finish, connect roughness/metallic maps directly to the named `Material Finish` node. Validate every used material after an engine change; `assert_material_engine` also scans nested node groups for the two engine-exclusive nodes.

## Preserve material identity

Use real surface logic under the stylization. Define each part's substrate, coating, texture orientation, finish, wear cause and contact relationship. Distinguish metal, paint, rubber, plastic, fabric, skin, glass and wood with more than base color.

| Material / part | Keep visible | Stylized treatment |
|---|---|---|
| Machined metal | Chamfers, circular or linear tool direction, concentric interfaces, deliberate roughness | Crisp highlight shapes; small finish contribution; directional texture when the camera resolves it |
| Cast metal | Fillets, drafted recesses, casting seams, ribs and broad surface variation | Slightly wider, softer highlights; restrained low-amplitude grain |
| Painted metal | Coating color, the same underlying manufacturing form, plausible exposed edges | Broad readable paint tones; local chips only where wear is motivated |
| Rubber / hose | Wall thickness, compression at a clamp, reinforced/corrugated profile when visible | Dark colored base, subdued specular response, broad forms and readable separation |
| Plastic | Mold seam, rounded joins, inset controls, separate inserts | Compact highlight with material-specific roughness; avoid universal shiny metal shading |
| Wood / fabric | Grain direction or weave scale following construction | Reduce contrast and frequency until the pattern survives motion cleanly |
| Clear surfaces | Thickness, rim and contents / interior where relevant | Isolate and test transparency/reflections with the line method; avoid unexplained opaque substitutes |

The Principled metallic control changes the material model, and roughness controls reflection microstructure. A metal-looking gray base alone does not establish those properties. Use the optional finish only where it helps the intended material read. Source: [Principled BSDF](https://docs.blender.org/manual/en/4.4/render/shader_nodes/shader/principled.html).

Use UVs for directional or designed patterns, labels and repeatable manufacturing marks. Match texel density across neighboring pieces and check with a numbered grid at grazing angles. Keep grain aligned along a wood member, machining marks around or along the actual tool path, and braided hose texture along the hose. Anchor procedural coordinates to the object or a parent reference that travels with the part; inspect for texture swimming during animation.

Treat albedo as color data; treat normal, roughness, metallic and masks as data with the appropriate Non-Color interpretation. Verify channel packing from the actual asset instead of guessing. Feed tangent-space normal maps through a Normal Map node and match their UV basis. Blender's official importer guidance illustrates these node and color-space arrangements: [glTF material channels](https://docs.blender.org/manual/it/4.5/addons/import_export/scene_gltf2.html).

Choose geometry when a feature affects silhouette, parallax, contact shadow or motion. Choose bump/normal/roughness for small surface detail that does not. An engine cutaway needs real bores and wall thickness; a bump texture cannot create a visible opening. Limit high-frequency normal detail in toon regions because tiny normal changes can break a broad band into speckles. Place subtle manufacturing grain in roughness when that produces a cleaner moving image.

Keep patterns at a scale the output can resolve. Inspect at delivery size as well as enlarged; a pattern visible only at 400% is not a useful detail target. Filter or simplify subpixel stripes, repeating holes and ridges that shimmer. Do not solve aliasing by increasing mesh density alone.

## Control outlines

Use an outline hierarchy: strongest on the overall silhouette, lighter on meaningful component separation, rare on cosmetic detail. Separate line sets by collection or selected edges when a single thickness makes a small part unreadable. A useful starting point is about one to two pixels for ordinary contours at the tested output size, then tune from an actual final-resolution frame. Scale the design deliberately for other resolutions.

Freestyle offers absolute pixel thickness and a relative mode based on image height. The helper chooses absolute mode and a scene multiplier of 1, so the line style's `line_px` remains explicit. Sources: [Freestyle render properties](https://docs.blender.org/manual/en/latest/render/freestyle/render.html), [line-style thickness](https://docs.blender.org/manual/en/4.3/render/freestyle/view_layer/line_style/thickness.html).

Use silhouettes and borders for round forms. Mark meaningful seams and mechanical edges deliberately with `mark_outline_edges(obj, indices)`. Do not mark the whole triangulated mesh. Leave crease selection off until a preview proves it helps; many bevel rings, fins and fasteners can otherwise merge into a heavy black mass. Choose marked edges based on design meaning, not polygon topology.

Freestyle operates from faced meshes and visibility data. Its documented limits include memory use for the whole view layer, lack of automatically detected face-intersection edges, no depth information in the line result and no panoramic cameras. Model an actual seam or choose an explicit line treatment when an intersection must be drawn. Test line compositing around transparent surfaces, depth of field and motion blur instead of assuming the surface renderer's behavior transfers. Source: [Freestyle introduction and limitations](https://docs.blender.org/manual/en/4.5/render/freestyle/introduction.html).

Do not default to an inverted-hull outline in Cycles. Such a setup requires a deliberate visibility/backface/shadow strategy and can fail in concave regions, close clearances or camera intersections. If used, test it at the tightest pose and nearest camera point. Never hide an outline failure by silently delivering an unoutlined render.

## Model bevels and normals

Give fabricated hard edges real bevel geometry where they affect highlight or silhouette. Match width to the manufacturing process and shot scale: a cast housing fillet, machined flange chamfer and rubber radius should not share one blanket bevel width. Inspect tight intersections after clamping; an overlap-free bevel may still collapse the intended visual feature.

The Bevel modifier supports width, segment and edge-selection controls, overlap clamping and hardened normals; a following Weighted Normal modifier can preserve broad surface shading while retaining selected sharp edges. Use these deliberately instead of subdividing all geometry. Sources: [Bevel modifier, Blender 4.3](https://docs.blender.org/manual/en/4.3/modeling/modifiers/generate/bevel.html), [Weighted Normal modifier, Blender 4.3](https://docs.blender.org/manual/en/4.3/modeling/modifiers/normals/weighted_normal.html).

Apply/bake intended object scale before setting physical widths, and do so before rigging or animating transforms. Do not automatically apply transforms to a finished rig. Check mirrored normals, unapplied parent scale, coplanar faces, internal duplicate shells and nonmanifold openings. Keep weighted normals after the bevel in the evaluated modifier order. Treat the two normal strategies separately: preserve deliberate polygonal character planes; use consistent smooth/weighted normals for manufactured curvature.

For every close shot, inspect both unlit/wireframe geometry and the final shaded render. A material can camouflage a malformed flange or false seam, while an aggressive outline can disguise missing wall thickness. Require the part to make sense in both views.

## Light and frame the subject

Use a clear key direction to group planes and a modest fill to retain dark materials. Add a rim only where it separates the silhouette or explains curvature. Prevent every lamp from creating a competing toon boundary. Reduce unnecessary indirect fill or reflective clutter before increasing contrast globally.

Set color management and exposure before calibrating bands and material colors; keep them unchanged across related shots. Use the helper's shadow-lift emission sparingly: it prevents dead black tones but is an artistic floor, not reflected illumination. Too much removes contact and makes parts appear to float. Do not claim a color count or exact palette until it is visible in the rendered frame.

Choose perspective for spatial depth and expressive staging; use orthographic or restrained perspective when comparing dimensions, identifying parts or showing an exploded assembly. Orthographic projection preserves apparent scale with depth, while perspective objects diminish with distance. Source: [Blender cameras](https://docs.blender.org/manual/en/latest/render/cameras.html?highlight=lens+type).

Keep the important joint, contact surface or action path visible throughout the explanation. Frame reserve space for captions and labels, including moving parts at their maximum extent. Avoid tangencies between outlines, cropped tool tips, a dark object against a matching dark background, or excessive depth of field that hides the feature under discussion.

## Verify moving images

Check a rendered moving sample, not only a hero still. Inspect adjacent frames around the fastest motion and samples at the tightest overlap, largest scale change, brightest reflection and darkest pose. Compare: silhouette consistency; line disappearance or doubling; swimming texture; band flicker; specular noise; bevel sparkling; micro-pattern moiré; contact shadow drift; transparency errors; and caption clearance.

If flicker appears, isolate the cause. Simplify an unstable line set, correct normals, lower texture frequency, increase samples, test denoising, reduce unnecessary lights, or change the camera/material. Do not add a temporal denoiser blindly: compare whether small fasteners, fine lines or toon boundaries are blurred or ghosted.

Use small renders to discover compatibility and composition. Confirm the final-resolution detail and outline weight before a long batch. Reuse validated materials and rig conventions, but verify any newly introduced surface or line technique. Continue refining until the defect is corrected; neither a fixed number of iterations nor elapsed waiting time proves visual quality.
