# Need for Speed: Undercover (PS2/Wii) native PC port research

Research project prioritizing **ahead-of-time static recompilation of the original Wii PowerPC game into native Windows C++**, with PS2/Wii comparisons and Carbon PC engine/asset research as secondary workstreams. This is **not yet a playable PC port**.

## Native Wii recompilation status (2026-11-29)

Development: [draft PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36), branch `research/wii-native-recomp-preflight`. All original Wii executables, game assets, private PowerPC instruction slices and generated game-derived C++ remain private.

- **Verified owner-original focused continuous `__start` execution:** [V67 arena clear](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46176188363) reached `0x80520944`, [V68 interrupt-enable return](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46176937921) reached `0x80520948`, and [V69 IPC-client return](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46176937958) reached `0x8052094C`, all from original entry `0x8000403C`.
- **Deeper separately focused original execution:** [V130](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46124343808) reached guest function `0x8052F830`; [V131](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46177414341) authenticated its retry condition with `r3=1`, CR0 equality and the taken backward branch. This does **not** mean SC/IOS initialization or original startup has completed.
- **Integrated continuous startup regression:** [workflow run 46180747226](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46180747226) passed sequential V67–V70 owner-original checks, entering STM `IOS_Open` at `0x80519944` from original `__start`. Focused owner-original runs through [V77 IPC ACK](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46181671299), [V79 reply entry](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46182414739) and [V80 wake entry](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46182414729) have passed separately. **V71–V80 combined sequential CI has not yet passed**; V70 remains the verified integrated frontier. V78 is a separate synthetic IRQ regression, not an owner-original checkpoint. Separately focused V130/V131 SC retry probes do not prove an uninterrupted SC completion.
- **Authenticated Windows x64 original Wii second SI interrupt continuation:** the [V954 owner-original run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46244891263) passed the same-process V926 RFI, V949 second-vector/trampoline and original V951 dispatcher/OS-leaf audit with **152 native guest instruction visits**, reaching the original second handler entry. The [V960 owner-original run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46247327368) then **executed the original handler's SI write-one-to-clear on native Windows**, preserving all 38 saved integer/context fields and the held SI token, with **48 handler visits, three reads and one write**. The private translated Wii original was linked into a Windows x64 executable and executed with `boot_verified=0`. These are **bounded interrupt execution**, not uninterrupted startup, `main`, frontend or gameplay.
- **Latest authenticated Windows SI continuation (2026-11-29):** the [V981 owner run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46264904581) executed the original V960 ACK (48 visits), V970 post-ACK completion (130), and V975 system-time helper (44), reaching the authentic fourth SI transfer callsite (15) with an unchanged branch frontier but `queue_match=0 admitted=0 call_executed=0`. The separately gated [V993 owner run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274867183) **passed native Windows original shared-time and helper returns** in one process (44/167 visits, three OS/time leaves, two MSR sites, 38 saved fields and token preserved). The [V1040 original read-only ABI census](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274127615) classified the fourth queue mismatch as timing-tail-only (mask `0xc0`, unchanged slot, admission class 2), and the [V1042 authenticated original static analysis](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46296290317) proved no reads of incoming r9/r10 across 158 tracked states of the original transfer/callee graph. None of these executes the fourth SI transfer. The [V995 combined-branch original Windows run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46296218687) **passed authenticated Windows execution through branch 4**, with shared-time/helper/later-time returns (44/167/44 visits) and the direct frontier (15 visits), still `queue_match=0 admitted=0 call_executed=0`. A separate successful-response queue ABI census is the next read-only gate. See [V993 evidence](research/native_recomp/README_V993_WINDOWS_SHARED_COMPLETION.md), [V995 gate](research/native_recomp/README_V995_WINDOWS_SUCCESS_FRONTIER.md) and [V1040 ABI audit](research/native_recomp/README_V1040_WINDOWS_TRANSFER_ABI.md).
- **Windows continuation regression coverage (2026-11-29):** the [four-way MSVC/GCC run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46302128201) passed the combined synthetic third-SI-to-IOS-Open chain in guest-only and legacy dispatch modes. It exposed and now covers exact host-dispatch timing fixes in callback returns, interrupt re-entry and final RFI. The corrected [focused original Linux RFI run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46302128102) also passed. These results do not establish an original Windows fourth transfer or complete boot; see [continuation evidence and limits](research/native_recomp/README_WINDOWS_STARTUP_CONTINUATION.md).
- **Native runtime and full-image work:** original Wii interrupt handler, RFI, scheduler/context and SI/IOS paths have passed individual owner-original tests. Complete native Windows executable linking has been demonstrated, but a successful full-game native boot, original `main`, first frame, frontend and gameplay **have not** been verified. See the [boot-first runbook](research/native_recomp/BOOT_FIRST_RUNBOOK.md).

The original game's behavior remains the reference. Synthetic hardware/device contracts, directly entered functions, private owner-original execution, successful linking, complete boot and playable gameplay are distinct milestones. The draft PR stays draft until the latter are verified.

## Original-source world-stream findings

**V6, 2026-11-05:** Carbon PC RB section 299 uses two serialized eSolid header values: 73 solids with `0x00000016`, and four with `0x00400016`. The version-aware offline reader verifies all 77 indexed identities and six post-scene group matches. Across seven RB sections, **20/20** `0x37250` record groups have identical model-hash candidate fields at `+0x44` and `+0x4C`, backed by local scenery and solid indexes. This is *not* evidence of pointer semantics or runtime registration.

An independent, bounded scan of 961 Carbon PC RA sections found **no match for the exact RB-specific post-scene sequence**; RA's format must be investigated separately. This is a format-profile negative, not evidence that RA lacks scenery or models.

Read [V6 findings and limitations](research/CARBON_PC_POSTSCENE_V6_VARIANT_AND_RA.md) and the earlier [V5 original-source controls](research/CARBON_PC_POSTSCENE_ORIGINAL_RB_V5.md).

## Prototype experiment: November 7, 2026

A source-only [V8 Windows prototype readiness runbook](research/CARBON_PC_FIRST_RUNTIME_PROTO_V8_RUNBOOK.md) documents a 55-test V7/V8 handoff for a reversible Undercover PS2 texture-in-Carbon PC test. V8 verifies both installed RB files plus required Python dependencies before staging; any installation and restoration require explicit owner-controlled actions.

The owner launched Carbon PC with the staged Undercover texture stream and restored the original afterward. **No imported texture was visibly verified**; no in-game imported model or playable port has been established.

## Undercover scenery material coverage: V9 (2026-11-05)

A read-only owner-original audit reproduced **268 PS2 eSolid occurrences and 76,348 triangles** across eight geometry packs. **46/48** texture identities actually used by Undercover RB scenery have indexed images in the source RB packs. A stricter external-bank scan found **none of the two remaining identities in fully validated PS2 texture indexes** within Undercover `GLOBAL`, `FRONTEND`, `CARS`, or `Unknown`. The car bank uses unsupported image layouts in this specific parser, so this is **not a global absence claim**. Prefer the six fully image-backed source geometry packs when preparing a constrained offline native-asset test; no in-game world import has been proven.

See [V9 source-bank audit](research/UNDERCOVER_PS2_EXTERNAL_MATERIAL_IMAGE_V9.md). The standalone Python V9 scanner and 35 synthetic tests are delivered in the separate source-only research kit.

## First source-backed scenery candidate: V10 (2026-11-05)

A private read-only Undercover PS2 RB audit selected **section 241, geometry pack 0, model ordinal 6 (zero-based)** as an 8-triangle, one-texture, scenery-referenced offline geometry candidate. A larger **144-triangle** candidate is section 241 / pack 0 / model ordinal 42. These are source asset ordinals, not proven Carbon PC scene objects.

The new [V10 gate](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/ps2-map-swap-as-pc-port-oracle/research/world_bridge/UNDERCOVER_PC_FIRST_MODEL_V10_GATE.md) resides in draft PR #33. Its single-model PC-shaped geometry/DXT5 candidate, strict full-table texture closure and native parser tests passed a **1,560/1,560** clean-checkout synthetic suite. **The V10 end-to-end converter has not yet been run on these original candidates or verified in Carbon PC.** See the [source-backed selection report](research/UNDERCOVER_PC_FIRST_MODEL_SOURCE_V10.md).

## V11 original model and external-bundle loader research

Owner-original Undercover PS2 model data was decoded into two **PC-shaped offline geometry candidates**, preserving **8/8** and **144/144** original XYZ/UV/material triangles. The 144-triangle candidate has 288 source vertex samples, one backed material identity and 11 original VIF strips. An external Carbon resource-loader candidate (XNFSModFiles) was also checked statically against the owner's original PE32 `NFSC.exe`; five documented addresses map to executable code. **No native Carbon model registration or rendering has been verified.** See [V11 original-source geometry and external-loader evidence](research/UNDERCOVER_PC_V11_ORIGINAL_MODEL_AND_LOADER_PREFLIGHT.md).

The optional source-only V11 OBJ preview implementation and PE compatibility preflight are in [draft PR #33](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/33). GitHub Actions has passed **1,604/1,604** synthetic tests on the draft branch. The offline preview can display owner-generated geometry locally but does not make Undercover playable in Carbon.

## V12 native eSolid header controls: 205 exact PC matches

A **209-model original Carbon PC ↔ Carbon PS2 same-identity comparison** found a minimal PS2 header transform: zero the high 16 bits of the word at normalized eSolid offset `+0x14`. That yields **205/209 byte-identical native Carbon PC headers**. The four exceptions differ only in a special PC version flag and remain explicitly unsupported. The transform changes only **1 or 2 bytes** in the two selected original Undercover model headers while retaining complete offline PC-shaped geometry readback for **8/8 and 144/144 faces**. **No loader or game-side model rendering is proven.**

The opt-in transform and tests are in [draft PR #33](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/33); the complete synthetic CI suite passed **1,626/1,626 tests**. Read the [V12 original-source controls and limitations](research/UNDERCOVER_PC_V12_NATIVE_ESOLID_HEADER_CONTROL.md).

## Research code and work in progress

[Draft source-only research PR #33](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/33) hosts the broader experimental world-bridge code and tests. The separate V6 version-aware parser is included in the downloadable V6 research kit, not yet committed to that PR. The public V6 report is aggregate-only.

Next: establish a safe Carbon native resource load, then registered single-model geometry plus texture identity, scene references and visibility. Four section-299 special eSolid header versions remain distinct and are not automatically mapped from PS2. RA's distinct section layouts remain a separate research workstream.

Earlier work includes V41 native scenery conversion and V43–V46 scenery spatial/opaque-chunk analysis. All are offline format-research milestones.

## Distribution and runtime boundaries

No original game files, extracted asset payloads, models, textures, executable patches or modified retail archives are distributed here. All game-source analysis uses privately supplied originals.

**No Undercover gameplay, native in-game rendering, world streaming, collision or driveable PC build has been verified.**
