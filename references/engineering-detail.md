# Component detail, motion and technical staging

## Contents

1. [Build a reference-led asset specification](#build-a-reference-led-asset-specification)
2. [Assign detail to the correct representation](#assign-detail-to-the-correct-representation)
3. [Construct believable assemblies](#construct-believable-assemblies)
4. [Model by manufacturing logic](#model-by-manufacturing-logic)
5. [Rig each component's actual motion](#rig-each-components-actual-motion)
6. [Stage cutaways and exploded views](#stage-cutaways-and-exploded-views)
7. [Direct the camera and explanation](#direct-the-camera-and-explanation)
8. [Approve the asset for production](#approve-the-asset-for-production)

## Build a reference-led asset specification

List what makes the requested object recognizable before writing the scene generator. Gather permitted reference views that expose the overall form, component interfaces and the mechanism being explained. Keep a source note for real technical claims and identify simplifications. Use authoritative diagrams or manufacturer information for an identified machine; do not invent exact construction or dimensions from a single beauty image.

Create a compact component ledger with one row per visible or mechanically relevant part:

| Field | Record |
|---|---|
| Identity and role | Part name, what it does, which narration beat requires it |
| Shape and scale | Main dimensions or proportions; distinctive profile; how reliable the reference is |
| Interface | What it touches, locates on, seals against or fastens to |
| Material | Substrate, coating, finish, pattern direction and plausible wear |
| Motion | Parent, pivot, permitted translation/rotation, linked motion, travel limit |
| Shot demand | Closest camera view, cutaway/exploded requirement, silhouette importance |
| Verification | Geometry, fit, texture, animation and final-size visual checks |

Build primary masses first to verify proportion and framing, then replace the placeholders with shaped components. A recognizable overall silhouette is a checkpoint, not the finished model. Reach the detail needed by the closest planned camera and the explanation. Avoid both arbitrary fixed polygon counts and the assumption that more polygons guarantee accuracy.

When the subject is not mechanical, use the same ledger for characters, props, architecture and natural forms. Preserve expressive face planes, eye direction, fingers, layered clothing, meaningful seams, material structure and interaction points. Do not add mechanical detail to an unrelated subject merely because this reference covers it.

## Assign detail to the correct representation

| Feature | Preferred representation | Why it matters in the shot |
|---|---|---|
| Outer profile, opening, wall thickness, stepped shoulder | Actual mesh geometry | Affects silhouette, occlusion and parallax |
| Component that moves, explodes, detaches or is named | Separate mesh / asset under the correct controller | Requires independent motion and identification |
| Fastener or fitting prominent in close view | Modeled head, seat, shank/interface as visible | Establishes assembly scale and avoids floating decoration |
| Thread, knurl or corrugation visible in silhouette | Geometry sized to the camera | A flat normal map cannot change the outline |
| Fine machining grain, small surface roughness, weave | UV / procedural roughness and subtle normal detail | Preserves material cues without unnecessary geometry |
| Label, gauge print, logo or serial marking | Texture/decal or explicit text appropriate to viewing distance | Requires readable layout and stable attachment |
| Internal passage exposed by a section | Actual cavity, shell and rim geometry | Prevents an implausibly solid or paper-thin cutaway |
| Semantic emphasis | Separate graphic or material override driven by the shot | Communicates cause and effect without changing the physical part |

Measure quality at delivery size. Use a useful close-up crop or a nearer camera if essential construction is too small to read; do not simply thicken all details or label every bolt. Preserve enough separation between adjoining contours to survive the chosen line width. Treat roughly two or three visible pixels as a practical signal that a small feature may become readable, then verify the actual render and motion rather than enforcing a universal threshold.

Choose surface density from curvature and screen-space error. Keep a circular shaft round in its nearest shot; preserve flat machined planes without needless subdivision. Use more local resolution at bends, fillets and silhouette changes, and less on broad hidden planes. Reduce truly unseen geometry only after checking shadows, reflections and the later exploded or cutaway shots.

## Construct believable assemblies

Resolve the functional chain: input, transmission, working component, output and support. Show where a shaft is held, where the load travels, how a cover attaches, and how a fluid or cable route reaches its destination. Give every prominent part a purpose, attachment and plausible clearance. Do not scatter random fasteners, gears, pipes or fins to simulate engineering complexity.

For an engine-like subject, select the components required by the actual design and script. Consider the block, head, covers, crankshaft, connecting rods, pistons, bearings, valves, timing mechanism, intake/exhaust routes, sump, accessory drive, fasteners, seals and supports. A turbocharged subject also needs coherent compressor/turbine housings and their relevant connections. Do not imply that one generic component list applies to every engine.

Give nearby parts credible relationships:

- Seat fastener heads or washers against a surface; align their shanks with actual holes and retain visible edge clearance.
- Match a flange to its mating face and bolt circle. Show a gasket or a clear joint where relevant instead of intersecting two solids arbitrarily.
- Continue shafts through bearings and hubs with aligned centers. Distinguish a rotating shaft from its stationary support.
- Route hoses and pipes through fittings with realistic bend continuity; make openings and wall thickness visible where the camera can see inside.
- Keep belts on their pulley paths, gears on coordinated axes, and chain links following the intended sprockets. Verify the path through a complete cycle.
- Attach clamps, brackets, standoffs and supports to both sides of the relationship they are meant to hold.
- Place wiring terminals, connectors and strain relief where the reference supports them. Do not terminate a prominent cable in empty space.

Use linked duplicates or instances for truly repeated hardware, while preserving individual transforms and appropriate variation. Apply detail to a canonical bolt, fin or fitting before replication. Do not make every copy identical in orientation or wear when the real construction contradicts that repetition. Keep important repeated parts easy to select as a group and individually. Verify outlines on instanced or generated geometry in an actual render; realize or convert geometry only when the chosen line route requires it, while retaining an editable source.

Name objects by role (`piston_01`, `inlet_flange`, `bearing_front`) and maintain a hierarchy separating static housing, rotating train, reciprocating train, cutaway presentation and annotations. Put pivots at actual axes or hinges before animation. Keep annotation anchors separate from the mesh so text remains readable when a component rotates.

## Model by manufacturing logic

Shape a cast housing with useful fillets, ribs, wall thickness, recesses, mounting ears and parting relationships. Shape a machined component with appropriate shoulders, bores, chamfers, pockets, grooves and locating faces. Shape sheet material with bends, folds, cutouts and consistent thickness. Do not apply a single large bevel to every edge or let outline rendering substitute for construction.

Use modifiers as controlled construction steps. Keep Boolean operands and parameters editable until the shape is validated; inspect the resulting topology and normals. Cap cut surfaces intentionally. Avoid coplanar layers and zero-width gaps that produce flicker. Maintain consistent units, apply intended scale before physical thickness/bevel operations, and check the evaluated mesh from the actual camera.

Blender's Solidify thickness is calculated in local coordinates; nonuniform object scale can produce different thickness on different sides. Resolve that scale deliberately before locking the model, and examine complex corners instead of assuming the modifier guarantees the required result. Source: [Solidify modifier](https://docs.blender.org/manual/en/5.4/modeling/modifiers/generate/solidify.html).

Use the Bevel modifier to form real edge transitions, then weighted normals where they help preserve broad faces. Keep normals and geometry consistent around curved surfaces; an arbitrarily smoothed rectangular panel can appear inflated. For intentionally faceted characters or props, preserve designed planar shading instead. See [blender-style.md](blender-style.md#model-bevels-and-normals) for the helper and engine-specific treatment.

Make material variation follow construction. Use different finishes for a rough cast wall, polished bearing seat, painted cover, rubber seal and oily working surface. Align brushed/turned patterns to a manufacturing direction. Use edge wear where there is contact or handling; use accumulated dirt in plausible recesses. Keep these cues controlled enough that the toon value groups remain legible.

Author UV seams away from important close-up regions when possible. Check stretching, texel-density jumps, mirrored text, repeated logos and procedural coordinates under motion. Pack required external textures with the deliverable or make their relative paths reproducible; never leave a working scene dependent on an undocumented temporary file.

## Rig each component's actual motion

Start with a motion specification. Record the driving parameter, unit, initial phase, axis, range, linkage equation or constraint, and the shot in which that motion must be understood. Keep mechanical motion separate from presentation motion: a shaft rotates about its axis; an exploded-view controller translates the whole shaft assembly for explanation.

Use one master phase or time parameter for linked parts. Derive dependent motion instead of separately keyframing pieces that must remain in contact. Use linear phase progression for constant-speed cycles; use eased presentation moves when the assembly stops, explodes or is introduced. Define intentional speed changes mathematically or by a shared controller.

For an ideal planar slider-crank with crank radius `r`, connecting-rod length `L > r`, crank angle `theta`, and the slider axis passing through the crank center:

```text
crank pin across axis = r * sin(theta)
crank pin along axis  = r * cos(theta)
slider along axis     = r * cos(theta) + sqrt(L*L - r*r*sin(theta)*sin(theta))
travel from top       = (r + L) - slider along axis
```

These expressions follow directly from the fixed rod length and the right triangle between the crank pin and the slider. Map the axes to the scene explicitly, orient the connecting rod between the computed pin centers, and verify all phases. Do not use a pure sine displacement for a finite-length connecting rod when the shot depends on accurate kinematics. Use a simpler animation only when it is intentional and disclosed in the explanation.

For ideal external gears on fixed axes, derive the driven angle as `theta_B = -(teeth_A / teeth_B) * theta_A + phase`. Set spacing, tooth shape and initial phase consistently; a correct angular ratio cannot repair intersecting or wrongly spaced geometry. Use the appropriate relation for an internal gear, crossed belt or other mechanism rather than copying this expression indiscriminately.

Express driver math using named variables for controls and simple mathematical expressions where practical. Blender supports a simple-expression subset including `frame`, `sin`, `cos`, `sqrt` and `atan2`; avoid context-dependent driver logic or unexplained custom namespace dependencies when ordinary variables suffice. Source: [Blender drivers expressions](https://docs.blender.org/manual/id/dev/animation/drivers/drivers_panel.html).

Test motion at endpoints, reversals and maximum overlap, and across a complete cycle where the mechanism repeats. Check collisions, rod lengths, gear contact, valve clearance, hose deformation, belt tracking, cable penetration and pivot drift. Scrub forward and backward and render a short sample. A mechanism that looks correct at one pose is not verified.

Distinguish presentation speed from operating speed. For rapidly rotating parts, choose a slowed or diagrammatic view that makes the intended action visible and state the simplification when relevant. Check aliasing/strobing at the delivery frame rate; a wheel can appear still or reverse even though its transform is numerically correct. Use a suitable combination of motion rate, blur and visual reference marks while retaining explanatory clarity.

## Stage cutaways and exploded views

Decide what the viewer must see before removing the outer shell. Choose a section plane that reveals the functional relationship and preserves an identifiable outer silhouette. Make the cut geometry consistent: real cavities, material thickness, intentional caps and a differentiated section surface. Keep a section of the housing visible so the internal parts retain spatial context.

Avoid presenting hidden internals as known fact when reference coverage is insufficient. Use an explicitly simplified schematic mechanism, limit the claim, or obtain a reliable sectional reference. Do not label an invented internal arrangement as the exact construction of a named machine.

For an exploded view, define an ordered assembly path and separation distances. Keep each subassembly rigid where appropriate, retain orientation, and use consistent directions that expose the mating faces. Make the fastening relationship visible before separating it. Prevent parts from passing through each other or leaving the frame during the transition.

Use labels after the object has settled or track them with stable world anchors and readable screen placement. Color-code a few related parts consistently across shots. If showing flow, force, heat or electrical signals, place graphics along the actual path and make the visual legend clear. Distinguish a diagrammatic particle stream from a validated fluid or physics simulation.

## Direct the camera and explanation

Assign a visual job to every shot: identify the machine, orient the viewer, reveal a component, show a contact or motion, compare states, or summarize the result. Choose duration from narration and the time needed to perceive the event. A video may be shorter than the 180-second ceiling; do not fill time with a repeated orbit or stretch a static shot to reach a target.

Use a wide view to establish the assembly, medium views for the relationship between components and close views for the mechanism or material detail. Keep the action axis understandable across cuts. If a camera crosses to the opposite side, re-establish orientation. Use intentional turns or cutaways to expose occluded features rather than orbiting continuously while the viewer tries to follow a small part.

Use focal length and distance together to compose the object. Select orthographic projection for dimensional or assembly clarity when useful; use perspective for expressive depth and staging. Reserve depth of field for selective emphasis that does not hide essential moving components. Source for Blender projection and focus controls: [Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html?highlight=lens+type).

Keep captions and labels within the planned safe area and away from the main contact point. Test the full motion envelope, including exploded parts and text connectors. Avoid visual tangencies, cropped outlines and labels that cover a joint just when it is explained. Give tiny or dark parts enough background separation, light and screen area to read.

Connect motion to narration. Reveal the named component at or just before its first mention; show the causative action while it is described; leave enough visible result to understand the relationship. Use emphasis sparingly so color changes, arrows, pulses and camera motion do not all compete in the same moment.

## Approve the asset for production

Require evidence from the actual deliverable view, not only a successful scene-generation run:

- Inspect the closest camera view for missing interfaces, rounded-away features, stretched patterns, illegible small geometry and incorrect shading.
- Inspect the widest view at delivery size for a recognizable silhouette, coherent massing and visual hierarchy.
- Inspect a complete representative motion interval for mechanical consistency, outline flicker, texture swimming, penetration and camera/label interference.
- Compare a clean geometry or clay view with the styled render so linework and materials do not conceal structural defects.
- Confirm that duplicated hardware, repeated ribs and detailed internals improve recognition or explanation rather than creating irrelevant noise.
- Check material identity and pattern scale across adjacent components and across shots.

Resolve a visible defect with a targeted change and render the affected shot again. Retain the correct details while optimizing the actual bottleneck: instancing, unnecessary hidden geometry, excessive texture resolution, unstable line extraction, lights, samples or a costly effect. Do not abandon detail or silently lower the requested quality because a first render is slow. Measure representative frame cost, make the production plan concrete, and keep resumable outputs/checkpoints as described in the main workflow.
