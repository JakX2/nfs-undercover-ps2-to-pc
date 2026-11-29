#!/usr/bin/env python3
"""Stage an original-free V958/V967 host SI MMIO witness for native MSVC.

This generates a synthetic C++20 test image. It never accepts a Wii executable,
symbols, generated original-code shards or external artifacts.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import shutil
from prepare_v524_si_sampling import patch_si as sampling
from prepare_v529_si_discovery import patch_si as discovery
from prepare_v672_si_ack_route import patch_si as first
from prepare_v777_transfer_return import patch_si as transfer
from prepare_v958_second_ack import patch_si as second

HERE=Path(__file__).resolve().parent
SEAM='\n};\n}\n'
CMAKE='''cmake_minimum_required(VERSION 3.21)
project(WiiV971ComposedSecondAckHostBinding LANGUAGES CXX)
foreach(MODE IN ITEMS guest_only legacy)
  add_executable(v971_mmio_${MODE} probe.cpp)
  target_compile_features(v971_mmio_${MODE} PRIVATE cxx_std_20)
  target_include_directories(v971_mmio_${MODE} PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
  if(MODE STREQUAL "guest_only")
    target_compile_definitions(v971_mmio_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=1)
  else()
    target_compile_definitions(v971_mmio_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=0)
  endif()
  if(MSVC)
    target_compile_options(v971_mmio_${MODE} PRIVATE /W4 /EHsc)
  endif()
  # Device-stage-four post-ACK successor and RFI-held snapshots.
  add_executable(v972_successor_${MODE} successor.cpp)
  target_compile_features(v972_successor_${MODE} PRIVATE cxx_std_20)
  target_include_directories(v972_successor_${MODE} PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
  if(MODE STREQUAL "guest_only")
    target_compile_definitions(v972_successor_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=1)
  else()
    target_compile_definitions(v972_successor_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=0)
  endif()
  if(MSVC)
    target_compile_options(v972_successor_${MODE} PRIVATE /W4 /EHsc)
  endif()
endforeach()
'''

def stage(dest:Path,host:Path=HERE)->int:
    if (not isinstance(dest,Path) or not isinstance(host,Path) or
            not host.is_dir() or host.is_symlink() or
            dest.exists() or dest.is_symlink() or
            dest.resolve()==host.resolve() or
            host.resolve() in dest.resolve().parents):
        raise ValueError('V971 fresh original-free staging')
    headers=sorted(host.glob('*.h'))
    required=('wii_si_binding_v512.h',
              'wii_postack_transfer_device_v771.h',
              'synthetic_second_ack_expectations_v959.h')
    if (len(headers)<30 or
            any(not x.is_file() or x.is_symlink() or x.stat().st_size>4*1024*1024 for x in headers) or
            any(not (host/name).is_file() or (host/name).is_symlink() for name in required) or
            not (host/'test_second_ack_mmio_v964.cpp').is_file() or
            not (host/'test_post_second_ack_v961.cpp').is_file() or
            (host/'test_post_second_ack_v961.cpp').is_symlink()):
        raise ValueError('V971 original-free host headers')
    orig=(host/'wii_si_binding_v512.h').read_text(encoding='utf-8')
    si=second(transfer(first(discovery(sampling(orig)))))
    post=(host/'wii_postack_transfer_device_v771.h').read_text(encoding='utf-8')
    if post.count(SEAM)!=1:
        raise ValueError('V971 exclusive transfer instance')
    post=post.replace(SEAM,'\n};\ninline thread_local PostAckTransferDevice si_transfer_device{};\n}\n')
    if (si.count('v958::ack.read')!=1 or
            si.count('v958::ack.write')!=1 or
            si.count('SiBinding::handoff_second_ack')!=0 or
            si.count('handoff_second_ack(v958::ack')!=1):
        raise ValueError('V971 composed second MMIO ownership')
    dest.mkdir(parents=True,exist_ok=False)
    for h in headers:
        (dest/h.name).write_bytes(h.read_bytes())
    (dest/'wii_si_binding_v512.h').write_text(si,encoding='utf-8')
    (dest/'wii_postack_transfer_device_v771.h').write_text(post,encoding='utf-8')
    (dest/'v958_private_second_ack.h').write_bytes(
        (host/'synthetic_second_ack_expectations_v959.h').read_bytes())
    (dest/'probe.cpp').write_bytes((host/'test_second_ack_mmio_v964.cpp').read_bytes())
    (dest/'successor.cpp').write_bytes((host/'test_post_second_ack_v961.cpp').read_bytes())
    (dest/'CMakeLists.txt').write_text(CMAKE,encoding='utf-8')
    return len(headers)

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    a=p.parse_args()
    try:
        count=stage(a.destination)
    except (OSError,ValueError,UnicodeError):
        print('V971_WINDOWS_COMPOSED_MMIO staged=0 original_execution=0')
        return 1
    print(f'V971_WINDOWS_COMPOSED_MMIO staged=1 headers={count} synthetic=1 original_execution=0')
    return 0
if __name__=='__main__':
    raise SystemExit(main())
