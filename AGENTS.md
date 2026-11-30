# Repository instructions for AI contributors and developers

This project builds a **native Windows x64 port of Need for Speed: Undercover Wii/PS2**, primarily by ahead-of-time recompiling the **original Wii PowerPC executable** using the pinned NWiiRecomp toolchain. It is not a playable port yet.

## Start here, every session

1. Read [Continuous Boot Framework](research/native_recomp/CONTINUOUS_BOOT_FRAMEWORK.md) and [Current Boot State](research/native_recomp/CURRENT_BOOT_STATE.md). This is the canonical forward-looking development policy and latest manually verified evidence. Check their dates; verify newer PR and GitHub Actions results before working.
2. Check branch `research/wii-native-recomp-preflight`, [draft PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36), latest SHA, outstanding owner jobs and relevant source-only CI. Continue from verified results. Do not overwrite another agent's commits or uncommitted work.
3. Inspect existing implementations and tests, particularly `research/native_recomp/windows_full_build_v426.py`, [boot-first runbook](research/native_recomp/BOOT_FIRST_RUNBOOK.md), and [Lane B README](research/hle_bootstrap/README.md). Extend rather than duplicate the existing execution tracer and verified native runtime.

## Primary success measure

**One continuous original-executable launch from original Wii entry, to natural original `main`, first real game frame, frontend, world and eventually gameplay.** Use observed original execution to choose the next missing instruction or host service. A synthetic pass, isolated original function, successful full-image translation/link, HLE-assisted startup and faithful uninterrupted boot are different results. Cite the immutable owner-job evidence for each claim. No percentage or release date without measured evidence.

## Engineering rules

- **Lane A (primary):** faithful original Wii AOT execution, genuine interrupt, IOS/mailbox, scheduler, memory, graphics and other hardware semantics. No unconditional stubbed success or fabricated callback merely to move a checkpoint.
- **Lane B (experimental):** optional, explicitly labeled HLE-assisted startup, on `experiment/hle-bootstrap` or isolated changes. Reuse NWiiRecomp's existing name/explicit hook mechanism; hook only measured hardware leaves with tested side effects; preserve original OS software. The existing 16-function batch is a *candidate list*, not 16 implemented handlers. Never claim Lane B results as faithful Lane A milestones.
- Trace first, fix the **first observed divergence**, then run original-free focused regressions and one authorized owner-original test. Stop multiplying milestone labels and per-function workflows. Reuse existing CI. Keep translated image caching private and content-addressed if safe.
- **Current tracked blocker:** [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41). **Current priority (Nov 30, 2026):** The authenticated native Windows original V1403 post-alarm OS-time return **passed** with `NWII_TRACE_CALLS=1` in [run 46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816). Continue to the existing V1420 wireless-setter callsite, and separately investigate the unresolved debug-call flag correlation. See [current evidence](research/native_recomp/CURRENT_BOOT_STATE.md).
- All proprietary DOL/ELF, game assets, translated game-derived C++/binaries, private symbol maps, exact original guest instruction/PC traces and raw owner logs stay in ephemeral **private** owner storage. **Never** commit, upload as public artifacts, or print to public CI. Public reports use strict bounded categories, counters and immutable job links.
- No duplicate original owner run while one is in progress; use pre-existing authorized workflow gates. Do not create a duplicate hourly task.
- Review licensing before redistribution: pinned NWiiRecomp has noncommercial restrictions; code from GPL-family projects may be incompatible with the intended runtime.
- Make the smallest verified runtime/code change that advances genuine execution. Document regressions, unresolved dependencies and exactly what the evidence does *not* prove.

When a blocking discovery is made, update `CURRENT_BOOT_STATE.md` and use the [native boot blocker issue template](.github/ISSUE_TEMPLATE/native-boot-blocker.md) if a tracking issue materially helps. Keep PR #36 up to date; avoid noise and speculative milestone claims.
