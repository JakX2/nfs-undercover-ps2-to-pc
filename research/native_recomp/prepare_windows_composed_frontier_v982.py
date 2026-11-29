#!/usr/bin/env python3
"""Stage a synthetic V981-enabled genuine V958 SI C++ header for MSVC.

Compiles the complete V975/V981 guarded runtime source, but neither loads
nor translates Wii game code. Runtime flags remain off for the new frontier.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from prepare_windows_composed_time_v976 import stage as stage_time, HERE, SWITCH

FRONTIER='#define UNDERCOVER_V981_PRIVATE_FRONTIER 1\n'
GEOMETRY="""namespace undercover::wii::v958 {
inline constexpr uint32_t transfer_call=0x8000400cu;
inline constexpr uint32_t transfer_branch=0x48000001u;
inline constexpr uint32_t transfer_callback=0x80005000u;
inline constexpr uint32_t transfer_data=0x80001000u,transfer_slots=0x80002000u;
}
"""

def stage(dest:Path,host:Path=HERE)->int:
    count=stage_time(dest,host)
    p=dest/'v958_private_second_ack.h'
    args=dest/'wii_si_transfer_arguments_v981.h'
    public=host/'wii_si_transfer_arguments_v981.h'
    if (p.is_symlink() or not p.is_file() or
            args.is_symlink() or not args.is_file() or
            public.is_symlink() or not public.is_file() or
            args.read_bytes()!=public.read_bytes()):
        raise ValueError('V982 original-free frontier header identity')
    old=p.read_text(encoding='utf-8')
    if (old.count(SWITCH)!=1 or FRONTIER in old or
            old.count('inline constexpr std::array<AckCallSpan,7> time_spans')!=1 or
            old.count('inline constexpr std::array<AckCallEdge,7> time_edges')!=1):
        raise ValueError('V982 V975 predecessor source')
    p.write_text(old.replace(SWITCH,SWITCH+FRONTIER,1)+GEOMETRY,encoding='utf-8')
    # The synthetic V964 Mmu predates the V981 guest byte-load. Provide
    # only the missing interface in the test CPU, preserving big-endian Wii
    # byte ordering. Never patch the production NWii runtime or the V981
    # transfer-argument implementation to accommodate a synthetic fixture.
    probe=dest/'probe.cpp'
    if probe.is_symlink() or not probe.is_file():
        raise ValueError('V982 synthetic guest memory fixture')
    code=probe.read_text(encoding='utf-8')
    anchor='    uint32_t read32(uint32_t a){return words.at(a);}\n'
    if code.count(anchor)!=1 or 'uint8_t read8(' in code:
        raise ValueError('V982 synthetic guest memory fixture')
    code=code.replace(anchor,anchor+
        '    uint8_t read8(uint32_t a){const uint32_t w=read32(a&~3u);'
        'return uint8_t(w>>((3u-(a&3u))*8u));}\n')
    probe.write_text(code,encoding='utf-8')
    return count

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    a=p.parse_args()
    try:
        count=stage(a.destination)
    except (OSError,ValueError,UnicodeError):
        print('V982_MSVC_FRONTIER_SOURCE staged=0 original_execution=0')
        return 1
    print(f'V982_MSVC_FRONTIER_SOURCE staged=1 headers={count} synthetic=1 original_execution=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
