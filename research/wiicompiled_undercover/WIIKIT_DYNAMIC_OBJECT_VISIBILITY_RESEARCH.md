# Dynamic world object visibility: initial RX9E69 investigation (2026-12-06)

Verified owner-local ELF SHA-256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0. No asset edits or generated game code published.

The owner's 2x scenery/traffic test still shows a road barrier appearance boundary. It is not yet known whether the marked barrier is static scenery, a prop or a section-streaming boundary.

## Confirmed separate rendering path

WorldModel::Render (803F1DB4) computes and caches minimum distance across eligible view IDs, checks object flags and model availability, then at 803F1FCC reads an integer from View+0x2C. At 803F1FD4 it loads a constant 35.0 (SDA2 80710980), calls eView::GetPixelSize (801645D4) at 803F1FDC, and at 803F1FE0 compares the signed integer result with the view's field. A result below that field branches to the function exit at 803F2058. This is a separate projected-size rejection from DrawAScenery. GetPixelSize itself has a behind-camera rejection returning zero, then a distance-dependent size calculation. Do not patch the shared helper globally: it may have unrelated callers. Do not replace the view field globally, either.

Candidate future probe: count size-rejected WorldModel calls in primary gameplay view and distinguish already-present models from models not yet instantiated. A scoped comparison adjustment can be considered after identifying the specific prop classes and view threshold values. The model path is not yet proven to cover the marked barrier.

## Prop and simulation paths

- Smackable::IsRenderable (802F57E0) returns whether the model/interface pointer at +0x108 is nonnull. DistanceToView (802F57F4) delegates to that object's virtual function at vtable+0x38 when present; no simple distance constant in these functions.
- Props::Spawner::IsInstanceVisible (80429E20), ShowInstance (80429DAC), HideInstance (80429FDC), CreateModel (8042A0FC), ReleaseModel (8042A050) are candidate lifecycle paths.
- Props::BaseModel::OnRemoveOffScreen (8042C338) subtracts the incoming float from a positive field at +0xBC on one branch; on another it reloads an attribute (hash C142F7F8). This looks like a removal timer, not a proven visibility radius. Do not scale it without identifying the caller and attribute.
- Sim::CanSpawnRigidBody (80378FD8) chooses a count limit of 52 or 64 depending on its boolean argument, compares a global counter, and on the pressure path searches existing objects using squared position distance and invokes a virtual function on a candidate. This is a pool-management path, not a simple draw-distance setting. Sim::CanSpawnSimpleRigidBody (80379180) is another candidate for later analysis. Avoid raising either cap as a visual experiment.

Next: classify the barrier instance, sample render rejects and prop creation/retirement with bounded diagnostics. Keep original physics, pool counts, streaming and pursuit behavior unchanged for the first visual-only experiment. No new prop patch or gameplay claim in this milestone.
