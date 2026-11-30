# Observer transport versus debug logging (issue #41)

Source-only experiment; no original owner execution requested.

The pinned emitter at BlackLineInteractive/NWiiRecomp commit
595f176f1d24cc54ff2e8389feed12d7fb553cc2 emits function entry calls
guarded by g_trace_calls. The upstream os_hle_stubs.cpp initializes
that boolean from NWII_TRACE_CALLS. The project V419 startup installer
intercepts trace_call before the ordinary debug logger, dispatches to
the active startup witness, then returns. Later composed installers
extend that observer. Thus debug-off does not necessarily mean
"same observation, less output": it can disable the observation
transport entirely. Zero canonical CALL rows are also expected when
the active observer intercepts all calls; buffering is not the only
possible explanation. This is a concrete source-level dependency, not
yet proof of the sole cause of the original V1403 refusal.

The candidate exact initializer replacement enables the existing
transport when the explicit V419 owner observer is active, regardless
of ordinary debug request. The non-owner initializer behavior remains
unchanged. This is deliberately not a sweeping rewrite of generated
entry and resume seams, which are still audited exactly by all
predecessor installers. No original instruction or observer success
criterion changes. It does mean g_trace_calls remains true in explicit
owner mode; other upstream uses of that boolean must be reviewed before
claiming logging is fully independent.

The compiled synthetic control uses an independently authored CPU and
observer/logger counters, the same initializer and interception seam.
25 combinations of unset, 0, 1, 10 and true for each environment flag
compare old and proposed behavior (50 process launches).
Next: source-only Windows/Linux test, then a separately authorized
same-PE debug-off/on control with the same observer transport on,
after the active V1421 retry finishes. Keep the primary branch and
currently running owner revision unchanged until then.


## Pinned upstream consumer census

Both previous CI jobs actually executed the compiled flag matrix
(Windows and Ubuntu; no compiler-based test skip). The explicit
source review located seven matching reference lines in three files:
the CPU context declarations, the debug gate/entry implementation,
and the code emitter. Eight inspected core runtime/translator files
had no additional consumers. To avoid treating that partial manual
review as an exhaustive result, the existing isolated source matrix
now checks out the public pinned NWiiRecomp revision and runs a
read-only committed-tree grep census across both source directories.
It refuses new, missing, duplicate, or changed reference lines and
the wrong upstream revision. The seven-reference expected inventory
must be confirmed by actual CI before claiming it is exhaustive.
No original-game inputs are used. This does not inventory the project's
composed generated-source patches or validate original execution.


## Native Windows compiler control

The previous pinned upstream inventory actually passed on both
platforms (46530506172), reporting exactly seven reference lines.
The earlier Windows compiled test used GCC, not the MSVC compiler
family used by the original owner PE. Extend the existing isolated
Windows source job with a required MSVC x64 Release-style /O2
compilation of both observer transport variants and all 25 environment
combinations. Include an intentionally non-entry guest PC before
the actual synthetic entry so the transport change cannot silently
relax the PC gate. No original-game inputs or generated guest code
are used. A missing requested MSVC toolchain fails rather than skips.
Original owner validation remains necessary.
