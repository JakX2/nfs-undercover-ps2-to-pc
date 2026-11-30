#!/usr/bin/env python3
"""Independent, default-off Windows V1462 original post-ACK callback frontier."""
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
    a=p.parse_args()
    try:
        build(a.upstream,a.work,a.owner_dol.resolve(),a.owner_elf.resolve(),
              scope='os-si-handler-time',owner_native_rfi=True,
              owner_native_second_vector=True,owner_native_second_dispatch=True,
              owner_native_second_ack=True,owner_native_post_ack=True,
              owner_native_second_time=True,owner_native_second_frontier=True,
              owner_native_shared_post_ack=True,owner_native_success_frontier=True,
              owner_native_transfer_abi=True,owner_native_success_third=True,
              owner_native_success_alarm=True,owner_native_success_callback=True,
              owner_native_success_time=True,
              owner_native_success_wireless_frontier=True,
              owner_native_success_wireless=True,
              owner_native_success_suffix=True,
              owner_native_success_handler_return=True,
              owner_native_success_rfi=True,
              owner_native_success_dispatch=True,
              owner_native_success_ack=True,
              owner_native_success_ack_helper=True,
              owner_native_success_ack_callback=True)
    except BuildError as exc:
        print('V1462_WINDOWS_FAILED reason='+str(exc))
        return 1
    except (OSError,ValueError,struct.error,subprocess.SubprocessError):
        print('V1462_WINDOWS_FAILED reason=host_error')
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())
