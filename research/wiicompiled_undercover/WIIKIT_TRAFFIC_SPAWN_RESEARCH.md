# RX9E69 civilian traffic spawn-radius experiment (2026-12-06)

## Verified original executable

Owner-private ELF SHA-256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0 matches the pinned Undercover Wii revision.

Original initialized single-precision globals:
- TrafficSpawnCenterDistance (80706948): 160
- TrafficMinSpawnDistance (8070694C): 140
- TrafficMaxSpawnDistance (80706950): 190
- g_fSpawnDist (80706954): 160

AITrafficManager::Update (8000B480) reads attribute hash 0x96480304 and stores the live radius at 8000B55C before SpawnTraffic (800093AC). The actual attribute values depend on the active game data and have not been measured. Editing initial .sdata values alone is not sufficient.

RandomSurveyor::FindLocation (800173A0) consumes the live radius at 80017400, derives the center and min/max bounds (center minus/plus 20, from SDA2), then selects a randomized candidate around traffic centers and projects it onto the road network. The original maximum initializer of 190 is overwritten by the runtime center+20. CheckLocation (8001789C) still calls WRoadNav::CanTrafficSpawn and checks world height. The surveyor also checks distance to traffic centers and spacing from existing vehicles. The original AITrafficManager constructor is the sole direct caller of ISurveyor::Create in the ELF relocation table.

AITrafficManager::IsValidVehicle (8000AE44) uses the updated maximum at 8000AF68 for a distance-to-camera rejection. It also has separate off-screen distance and time curves (original backing arrays 80/40 and 4/2); the off-screen removal branch remains intact. No changes to police spawn parameters, vehicle rendering/LOD, density, the available vehicle pool, timers, or world streaming are made.

## Opt-in pilot

UC_PC_TRAFFIC_SPAWN defaults OFF and requires UC_PC_HOST. When enabled the hook multiplies the live survey radius at the unique original load in FindLocation (not the persistent attribute). Runtime UC_TRAFFIC_SPAWN_DISTANCE accepts exactly 1.25 or 1.5; unset, 1 or any other value leaves original behavior. A guard only scales base values above 20 and resulting centers at most 400; NaN/Inf and invalid or excessive values pass unchanged. Both lanes of the scalar load are updated using single-precision rounding. The game's own code computes min/max with its original fixed margin, so for a live base of 160 the expected center/band is 200/[180,220] or 240/[220,260]. Actual successful road positions may differ. The original max-distance rejection uses the derived value; off-screen rules are not adjusted. No density or direction bias changes.

The hook reports its selected factor once and reports the first actual applied original/center pair. The real game-generated function is not present in the analysis environment; the patch requires the exact unique expected translation anchor or fails configuration.

## Synthetic validation

Committed hook blob 6e32068a6f94d3f78a70a1939e87a59e225ec632 matches the tested local source. CMake/Ninja, Clang C++17, -Wall -Wextra -Werror, ASan/UBSan nonrecovering: a synthetic recomp target with a minimal mocked PPCContext and guest load compiled and ran for unset, 1.25, 1.5, invalid input and build option OFF. Tested ordinary radii 160/180, boundary 20/40, zero, negative, excessive 400/500, infinity and NaN; both lanes and unrelated function preserved. Altered load anchor correctly failed configuration. No genuine game build or gameplay validation has been performed for this experiment.

## Owner test

Use the existing CLANG64 development build (not the public installation). Enable UC_PC_TRAFFIC_SPAWN=ON and preserve the previous scenery option. Launch in the same shell with UC_TRAFFIC_SPAWN_DISTANCE=1.25; compare with 1 and 1.5 on the same highway. Check UC_TRAFFIC_SPAWN factor/applied messages, traffic density, sudden disappearance, empty roads, frame time, race traffic and pursuit behavior. If the extended candidate search causes fewer successful spawns or churn due to off-screen removal or unloaded roads, revert to 1 and instrument those paths before changing any more limits. No public release changes or proprietary files distributed.

## 2026-12-06 owner gameplay result and startup settings

The owner successfully built and ran the original 1.5x hook on Windows. The uploaded log (owner-private, not published) shows factor=1.50 and applied original=130.00 center=195.00. The owner reported visible improvement on a highway; the screenshots were not from identical camera positions, so no measured physical spawn-distance or density claim is made. The actual live attribute in this session was 130, not the initial .sdata value of 160.

The development build now accepts startup INI keys scenery_distance (1, 1.5, 2) and traffic_spawn_distance (1, 1.25, 1.5, 2, 2.5). Default is 1 for both; old INIs without the keys retain original behavior. The two build options UC_PC_SCENERY_DISTANCE and UC_PC_TRAFFIC_SPAWN must be ON, alongside UC_PC_HOST. If compiled out, the respective key is parsed but cannot affect gameplay. The owner-local launcher has dropdowns and saves both values without replacing unrelated keys. Normal launches clear inherited distance overrides; -DistanceResearch preserves explicit overrides, as does a direct executable launch. Invalid INI values are rejected, invalid explicit environment overrides select original behavior. Restart required. The in-game F1 menu is unchanged. Existing public binaries/configs are not updated.

For the observed live base 130, 2x and 2.5x give expected centers 260 and 325 respectively; fixed +/-20 search margin and the existing 400-unit center guard remain. If the proposed scaled center exceeds 400, the original radius is used rather than silently clamping. Actual accepted road positions, density, performance and off-screen removal still require longer Windows tests. Scenery now emits factor and first applied diagnostics independently of traffic.

Validation: exact committed settings header and two CMake hook blobs match the locally tested versions. Combined synthetic CMake/Ninja Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering build passed all 15 INI combinations, two explicit environment-override cases, compiled-out original behavior, invalid/duplicate parser cases, secondary views, scalar and paired-lane behavior, nonfinite values and the radius cap guard. Reproducible test fixture: test_pc_distance_settings.py (requires Clang sanitizer runtime). This is synthetic validation, not a game build; Windows WinForms UI and the new 2/2.5x modes have not yet been run in the actual game. No changes to original traffic density, physics, streaming or off-screen removal policy.

## 2026-12-06: 2x gameplay confirmation, launcher handoff and 3x ceiling

Two owner tests on the configuration-enabled Windows build establish the distinction between the requested and applied factors. The first log showed both hooks reporting factor=1.00, despite the intended 2x settings. A second launch using explicit environment overrides with -DistanceResearch reported scenery factor=2.00 and applied factor=2.00, and traffic factor=2.00, original=130.00, center=260.00. The owner reported visible improvement and marked a remaining road barrier/vehicle appearance boundary on a highway screenshot. This verifies hook execution and live survey radius scaling, not final spawn-coordinate distances or unchanged traffic density. The private logs/screenshots are not distributed.

The development launcher now forwards the validated saved selections through the child process environment, using the exact already owner-verified override mechanism. Normal launches overwrite stale inherited values; -DistanceResearch preserves explicit overrides, filling missing ones from selections. UC_LAUNCH_DISTANCE reports the forwarded values and UC_PC_DISTANCE_CONFIG logs the native boot parser's INI values. This addresses the observed launcher failure without assuming its root cause. The underlying INI-to-recomp shared-setting path has not been diagnosed on Windows; direct executable launches with INI alone remain to be checked. WinForms behavior is also pending owner validation.

Scenery choices: 1, 1.5, 2, 2.5, 3. Traffic choices: 1, 1.25, 1.5, 2, 2.5, 3. Both default to 1 and require restart. No values above 3 are accepted. At the observed live radius of 130, 3x requests a center of 390 with the original +/-20 band (370..410). The pre-existing 400-unit center guard remains unchanged; if the scaled center would exceed it, the original radius is retained, and the first such guard event for a positive base at most 400 is logged. For example, a base of 160 at 3x requests 480 and falls back to 160. The guard is for the center, not the outer search bound.

Validation: exact tested header blob 2eddbc50afe5d5459d80beec42a05d6c4ac268ee and hook blobs df7c8ae0601116e7a942ff827e1b8e9b4d8e4a2c / bdba5ccab6f9af65ba57227d0398db8074adfd69 compiled with the synthetic CMake/Ninja Clang 17 C++17 fixture, -Wall -Wextra -Werror, ASan/UBSan nonrecovering. All 30 setting combinations, three override cases (3, invalid and explicit 1), compiled-out behavior, invalid/duplicate INI inputs and boundary cases passed. The published test script was updated accordingly; the synthetic local fixture used the same parser and actual hook transformations. No new gameplay or WinForms test was performed here. Public binaries remain unchanged. No physics/streaming or traffic density policy modifications in this update.

## 2026-12-06: final 2x ceiling after owner 3x test

The owner log confirmed both 3x hooks applied (scenery factor=3.00, traffic base=130.00 and center=390.00). The owner observed no obvious further improvement in roadside object loading and fewer visible vehicles. These are qualitative observations, not measured population or streaming statistics. Possible causes include the unchanged traffic budget, road candidate availability and independent off-screen removal; none has been proven. At the owner's direction, both selectable maxima are reduced to 2x. Scenery choices are 1, 1.5, 2; traffic choices are 1, 1.25, 1.5, 2. Old exact 2.5/3 INI values and environment overrides migrate to 2, including research launches, and the launcher saves migrated selections on Save/Play. Other invalid values retain existing rejection/fallback behavior. Defaults, 400-unit center guard, density, physics, streaming and removal policy are unchanged. Expected center at the observed 130-unit base is 260 at 2x.

Validation: exact committed header and hook blobs match the locally tested files (2eed08114d80846c7180fccecb2a6a64c1528407, fb35b78af0c27595ce21eee8fe026602f4d6d836, 49a369d6fbfa16275fe98f047b7c438c86d97f57). CMake/Ninja Clang C++17 with ASan/UBSan, nonrecovering, -Wall -Wextra -Werror: 36 synthetic process runs passed (12 selectable pairs, 18 pairs involving legacy values, five environment override cases and compiled-out behavior). Published test fixture updated correspondingly. Windows launcher migration and rebuilt game not tested locally. Public release unchanged.
