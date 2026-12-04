#!/usr/bin/env python3
"""Stage private original images using the previously audited Drive API route.

No anonymous download, no credential output, no permission modifications.
Only the pinned staging module's SHA/size-verified outputs are admitted.
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stdout, redirect_stderr
import io
import json
import logging
import os
from pathlib import Path
import sys

from private_drive_lookup import DriveLookupError, stage_with_lookup

KEYS = ("WII_GDRIVE_SERVICE_ACCOUNT_JSON", "WII_ORIGINAL_DOL_ID", "WII_ORIGINAL_ELF_ID")
SCOPE = "https://www.googleapis.com/auth/drive.readonly"


def stage_private(env, output, callback):
    if not env.get(KEYS[0]):
        print("UC_PRIVATE_STAGE_FAILED reason=missing_credentials")
        return 1
    try:
        # Suppress SDK diagnostics and exception messages containing URLs,
        # service-account identifiers, owner file IDs or credential fragments.
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            account = json.loads(env[KEYS[0]])
            if not isinstance(account, dict) or account.get("type") != "service_account":
                raise ValueError("not a service account")
            if account.get("token_uri") != "https://oauth2.googleapis.com/token":
                raise ValueError("unexpected OAuth endpoint")
            callback(account, {"dol": env.get(KEYS[1]), "elf": env.get(KEYS[2])}, output)
    except Exception as exc:
        # Status codes are safe aggregates; no raw exception text.
        status = getattr(getattr(exc, "resp", None), "status", None)
        reason = ("no_unique_visible_original" if isinstance(exc, DriveLookupError) else
                  "drive_permission_or_missing_file" if status in (403, 404) else "authentication_or_identity")
        print("UC_PRIVATE_STAGE_FAILED reason=" + reason)
        return 1
    print("UC_PRIVATE_STAGE_OK identity=sha256_verified")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staging-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    logging.disable(logging.CRITICAL)

    def download(account, ids, output):
        sys.path.insert(0, str(a.staging_root.resolve()))
        from stage_owner_wii import EXPECTED, stage_images
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        credentials = service_account.Credentials.from_service_account_info(
            account, scopes=[SCOPE])
        service = build("drive", "v3", credentials=credentials, cache_discovery=False)
        try:
            stage_with_lookup(service, ids, output, stage_images, EXPECTED)
        finally:
            # Close network resources without converting a successful verified
            # staging operation into a failure if close itself raises.
            try:
                service.close()
            except Exception:
                pass

    return stage_private(os.environ, a.output, download)


if __name__ == "__main__":
    raise SystemExit(main())
