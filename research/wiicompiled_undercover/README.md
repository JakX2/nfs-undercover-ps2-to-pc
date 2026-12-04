# Undercover WiiCompiled experiment (December 4, 2026)

This branch is independent of PR #36 and the PS2 experiment. Pinned upstream:
[WiiCompiled 0.9.6] (https://github.com/patchzyy/wiicompiled/tree/6b06f7303ae63a4d74c61e33a018f71ecd9dcf56).
The original NWiiRecomp executable and tests are preserved, not mixed across
incompatible runtime ABIs. The goal is continuous native boot and a visible
frontend, not isolated instruction checkpoints.

## Concrete integration fixes

The earlier `wii_recomp_preflight.py` already verifies ELF/DOL equality and
derives the two SDA bases. At the pinned revision, FunctionMap.Parse uses
NumberStyles.HexNumber (no 0x prefix); GuestSaveRestoreThunks reads exact
CodeWarrior names. The new adapter regenerates a private bare-hex map from
the validated ELF, preserving identifier-safe names and prioritizing thunk
aliases. It also uses an empty native-registration source directory: Mario
Kart's address-based native hooks must not exclude unrelated Undercover code.
No upstream runtime sources have yet been copied or edited.

## Experiment

The new owner job uses the existing private-input enable flag and secrets, the
existing SHA-authenticated staging script, and an explicitly tagged push or
manual dispatch. It emits only stage statuses and numeric coverage counts.
No originals, generated C++, metadata, paths, raw logs or executables are
uploaded. Scratch directories are removed even on failure. The original-free
tests are independent of owner input. The strict gate checks every named
function address because WiiCompiled treats failures on unreachable map
seeds as speculative skips even with unsupported instructions disallowed.

For an owner-local run, use Python 3.11+, .NET 8 SDK, and an upstream Git
checkout at the pinned revision. Provide the original matching files and a
new private work directory outside the repository.

```powershell
python research/wiicompiled_undercover/run_translation.py --upstream C:\private\WiiCompiled --elf C:\private\NfsMWRelease.elf --dol C:\private\NfsMWRelease.dol --work C:\private\uc-wiicompiled-work --threads 4
```

Local raw diagnostic logs stay in the private work directory. Do not share
them unfiltered; the CI intentionally does not publish them. This stage
attempts full translation and build-graph generation, **not native linking
or boot**. The pinned upstream runtime still has Mario Kart-specific region,
product, entry, native registration and launch assumptions. The next
integration must adapt those to this game, following Castaways and Trauma
Center. Graphics/AX/IOS reuse is promising but unverified. No game-code
function replacements are enabled by this initial translation test.

## Verification status

Source tests and authenticated translation requested by the initial commit;
check Actions for actual outcomes. No first frame or complete executable has
been verified with WiiCompiled.
