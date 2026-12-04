# Private source access for native experiments

## Observed result, December 4, 2026

WiiCompiled workflow [47236740630](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/47236740630):
original-free source tests passed; the owner job failed in anonymous Drive
staging **before translation**. Drive metadata confirms the two files are
owner-only and their SHA-256 values match the audited originals. This is an
access blocker, not evidence that either recompiler is incompatible.

Both new workflows now use the existing authenticated Drive API staging
module from commit 59e8af244d1e8105a04029ec35b95baf34fc5084, with a redacting
wrapper and no anonymous-link fallback. Previous NWiiRecomp workflows remain
untouched. No sharing settings, secrets, or game files were changed by this
commit. New original-free tests require no Google credentials.

## To enable owner jobs without public links

If the owner already has a Google Cloud service account for this repository,
reuse it. Otherwise create a dedicated service account in a Google Cloud
project with the Google Drive API enabled, and generate its JSON key if the
organization permits service-account keys. The service account needs **Viewer
access to only the two original executable files**. Keep general access
Restricted; do not make the game or asset folders public.

Store the JSON as the repository Actions secret
`WII_GDRIVE_SERVICE_ACCOUNT_JSON`. Do not paste it in chat, commits, issues,
or logs. The existing `WII_ORIGINAL_DOL_ID`, `WII_ORIGINAL_ELF_ID`, and
`WII_GHIDRA_PRIVATE_ENABLED` variable remain unchanged. The service account
uses the Drive read-only OAuth scope. Its Drive grants limit its accessible
files. A future alternative could use federated short-lived credentials
rather than a long-lived key.

After configuring access, manually dispatch the selected experiment on
`research/wiicompiled-undercover`. Until then, run the scripts locally
using the owner's copies of the ELF/DOL and the pinned upstream checkout.
No CI run can access restricted files just because ChatGPT's Drive connector
can read their metadata.

Do not upload generated source, executable, raw logs or original files to
the public repository. Private runner scratch is removed in each job's
always-cleanup step; no game-derived artifacts are published.

## Authenticated retry (December 4)

The owner reports completing service-account and repository secret setup.
Drive metadata confirms a service-account Reader grant on UC WII; general
access is not public. The secret value is neither read nor logged. The two
explicit owner-run tags request the first actual authenticated build attempts
on this branch. Their staging results, not the folder listing or the
original-free tests, determine whether credentials work. No permission
changes are made here.
