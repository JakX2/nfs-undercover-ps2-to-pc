#!/usr/bin/env python3
"""Explicit owner-only Windows V1040 read-only SI ABI frontier candidate."""
from __future__ import annotations
import argparse
from pathlib import Path
import struct
import subprocess
from windows_full_build_v426 import build, BuildError


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('upstream',type=Path)
    p.add_argument('work',type=Path)
    p.add_argument('--owner-dol',type=Path,required=True)
    p.add_argument('--owner-elf',type=Path,required=True)
    p.add_argument('--successful-response',action='store_true',
                   help='Require the separate V995 shared-success branch and ABI census')
    a=p.parse_args()
    try:
        build(a.upstream,a.work,a.owner_dol.resolve(),a.owner_elf.resolve(),
              scope='os-si-handler-time',owner_native_rfi=True,
              owner_native_second_vector=True,owner_native_second_dispatch=True,
              owner_native_second_ack=True,owner_native_post_ack=True,
              owner_native_second_time=True,owner_native_second_frontier=True,
              owner_native_shared_post_ack=a.successful_response,
              owner_native_success_frontier=a.successful_response,
              owner_native_transfer_abi=True)
    except BuildError as exc:
        print('V1040_WINDOWS_FAILED reason='+str(exc))
        return 1
    except (OSError,ValueError,struct.error,subprocess.SubprocessError):
        print('V1040_WINDOWS_FAILED reason=host_error')
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())
