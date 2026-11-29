# V1400: first original Windows successful-response third SI transfer candidate

**Status, 2026-11-29:** authenticated original V1400 Windows third SI transfer **executed and returned successfully**, following genuine V995/V1040 successful-response queue admission. Original V1400 owner [run 46304651608](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608) completed successfully. It did **not** enter the fifth original alarm; full native Windows game boot, original `main()`, first frame, frontend and gameplay remain unverified.

## Authenticated predecessor

[Original Windows owner 46300532619](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46300532619) passed full native game translation/link and strict same-process audit. It recorded original V958 ACK (48 visits), V989 shared-time return (44), V967 post-ACK helper (167), V975 later time-helper (44) and V981 direct transfer callsite (15). Its category-only successful queue witness reports mismatch mask 192, changed=0, 293 history samples, an occupied unchanged slot, and admission class 2. Both time tails are nonzero but differ. The fourth original SI transfer did **not** execute.

V1042 original-code static analysis previously proved tracked r9/r10 input registers are not read across authenticated lower-level transfer and callee paths. V1029 recomputes this liveness proof against the exact authenticated original DOL/ELF on every private installation; no synthetic ABI attestation is sufficient.

## Default-off implementation

- `wii_second_ack_live_v958.h` adds `UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD` and an opt-in `UNDERCOVER_V1400_SUCCESS_THIRD=1` runtime gate. It demands the genuine V993 shared completion, V995 successful branch, later OS time, six-argument queue history, valid SI token and absence of the conflicting no-response route. Existing V1028 no-response behavior stays unchanged.
- `prepare_windows_success_third_v1400.py` first composes the existing original-code-authenticating V995 installer and then the unchanged V1029 third-transfer hook and V1049 liveness proof. It sets the private macro only after both. Guest instruction bytes and game-code translation remain private.
- `windows_full_build_v426.py` exposes a separate internal `owner_native_success_third` option, disallowed for synthetic/default/legacy owner lanes and requiring all previously verified V1040/V995 original Windows prerequisites. The dedicated owner wrapper activates the same synthetic host SI profile used by the passing V995/V1040 original success prefix, without injecting a game call.
- `windows_success_third_v1400.py` requires the strict successful-response V1040 prefix and **the exact original V1028 transfer-return terminal**, with token 3, 105 native guest visits, five matching call entries and returns, two SI reads, three writes, and 38 preserved saved fields. Missing, altered, reordered, duplicated, trailing or wrong-branch evidence is refused. No admission-only outcome can satisfy the terminal audit.
- `wii-v1400-windows-success-third.yml` requires Windows/Linux source gates and explicit `[v1400-owner-run]` private enablement before opening proprietary inputs. It uses SHA-pinned native recompilation, zero artifact upload and unconditional private scratch cleanup.

## Verification

- [Four-way native synthetic 46303956743](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46303956743): **passed** Linux GCC sanitizer and Windows MSVC in both guest-only and legacy dispatch modes. Covers genuine handoff in success exact/class-2 timing-tail modes and refusal on tamper, register mutation, wrong tick and default-off flag.
- [Strict V1400 terminal audit 46304157611](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304157611): **passed** original-free Linux and Windows mutation tests; no original transfer launched.
- [Private installer and owner-gate source 46304433619](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304433619): **passed** Linux and Windows; owner job correctly skipped without explicit opt-in.
- [Authenticated original Windows V1400 46304651608](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608): **passed**, SHA-pinned original Wii binary translated, fully linked as native Windows x64, and executed to bounded third-transfer return. Strict owner result: `V1400_WINDOWS_SUCCESS_THIRD exit=zero v1040_success_prefix_valid=1 mismatch_mask=192 original_transfer_return=1 visits=105 boot_verified=0`; independent original `V1028_THIRD_RETURN original_transfer=1 token=3 pending=0 visits=105 entries=5 returns=5 reads=2 writes=3 saved_fields=38 handler_instruction_executed=0 boot_verified=0`. Private images and generated code remained private. This proves an original native transfer function return, **not an alarm or complete boot**.

The original game, generated translated functions, raw device traces and private image data are not committed or uploaded.
