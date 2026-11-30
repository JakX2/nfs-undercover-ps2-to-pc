# V1421 original Windows wireless setter staging (default off)

The predecessor chain through original
[V1403 OS-time #46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816)
and [V1420 wireless callsite #46498342267](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267)
is now authenticated. The strict original V1420 callback/held-token
witness reports 23 visits and three checked stores. **No original V1421
wireless setter/unlock return has yet been verified.**

`prepare_windows_success_wireless_v1421.py` composes the prior private
V1420 original wireless callsite installer and V1119's existing genuine
original PPC wireless setter/unlock verifier. It independently requires
the preinstalled private V847 wrapper header, V831 callback frontier
identity, V1049 register liveness proof and all V1400/V1401/V1402/
V1403/V1420 private macro gates before V1119 may be staged. V1119
derives and authenticates the unchanged original Wii wrapper functions,
direct call targets, shared interrupt-disabled/restored leaves, return
labels and callback edges. No guessed game instruction or private code
is placed in the repository.

`test_windows_success_wireless_build_v1421.py` verifies original-free
installer ordering, source prerequisites, tampered/missing/duplicate
private macro refusal, and public diagnostic redaction. Its dedicated
Windows/Linux CI is source-only; it does not fetch original inputs,
compile translated game functions, run owner-original games or upload
artifacts. Future V1421 Windows original execution remains gated behind
verified original V1401/V1402/V1403/V1420 successor returns.

## Experimental one-pass owner lookup (separate branch, original-free)

`generated_owner_index_v1421.py` indexes each staged generated
`output_*.cpp` shard exactly once for native function declarations
and the original pinned-emitter debug entry trace. V1119's six
wireless/lock/callback owners are then found by dictionary lookup,
instead of repeated regular-expression passes over all shards.
The historical full C++ instruction/label audit and direct-call
validation are unchanged. The index is never saved across a predecessor
installer, because each stage can mutate the generated C++ tree.

`test_generated_owner_index_v1421.py` independently reproduces the
old `owns_root` + `entry_count` matching contract on 20 generated-like
shards, verifies mixed-case function names and trace lines, and
fail-closes on missing, duplicated, spoofed, noncanonical or malformed
entries. A duplicate declaration with only one trace is refused
earlier than before (it would otherwise fail at compilation).
This is an experimental **source-only optimization**. It is not
evidence of faster original-game builds, correct guest execution, or
an original V1421 setter return until an authorized owner run tests it.

The experimental index is additionally restricted to the *actual*
verified callback/wrapper/lock roots requested by V1119, with a bounded
at-most-64-root construction contract. This avoids holding declarations
for thousands of unrelated translated Wii functions in memory.
Original execution still uses the primary branch's unoptimized installer
until a separately validated integration is approved.
