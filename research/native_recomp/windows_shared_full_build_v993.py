#!/usr/bin/env python3
"""Windows private owner-opt-in native second SI shared-time full-image run.

V993 uses the regular V426 translator, compiler, Windows guest runtime and
saved SI token. No synthetic data or game-derived code is embedded here.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
import subprocess
from windows_full_build_v426 import build, BuildError


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('upstream', type=Path)
    p.add_argument('work', type=Path)
    p.add_argument('--owner-dol', type=Path, required=True)
    p.add_argument('--owner-elf', type=Path, required=True)
    a = p.parse_args()
    try:
        build(
            a.upstream, a.work, a.owner_dol.resolve(), a.owner_elf.resolve(),
            scope='os-si-handler-time',
            owner_native_rfi=True,
            owner_native_second_vector=True,
            owner_native_second_dispatch=True,
            owner_native_second_ack=True,
            owner_native_post_ack=True,
            owner_native_shared_post_ack=True,
        )
    except BuildError as exc:
        # BuildError contains bounded, public stage names only.
        print('V993_WINDOWS_FAILED reason=' + str(exc))
        return 1
    except (OSError, ValueError, struct.error, subprocess.SubprocessError):
        print('V993_WINDOWS_FAILED reason=host_error')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
