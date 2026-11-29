# V1045: strict original third-return audit after ABI admission

Combine V1041's independently checked exact or timing-tail admission with V1031's original third-return census. The new audit must fail if the run merely reaches or admits the frontier. Require the original transfer return with token three, 105 visits, five matched entries/returns, two reads and three writes. Reject the synthetic fixture's shorter census, duplicates, wrong token, pending result, invalid admission or failed predecessor. No original launch is enabled yet: V1029 owner preflight and V1038 actual queue history remain separate gates. Source-only CI now passed on both Linux and Windows (run 46298511509).
## Verified original-free terminal hardening, 2026-11-29

[Linux/Windows source run 46298511509](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46298511509) **passed on both platforms** after the V1041 timing-zero hardening and V1045 regression updates. The original-free V1045 parser now requires the third transfer's exact return marker to be the last output record, not merely the last known versioned record. Tests reject duplicated third returns, wrong token, modified counters, pending status, contradictory zero timing flags, and unrelated unscoped activity after the terminal. The exact-match synthetic fixture now reports internally consistent queued and argument time-zero fields.

No original fourth SI transfer, callback, boot, frame or gameplay has been verified by this source-only run.
