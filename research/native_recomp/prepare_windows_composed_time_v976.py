#!/usr/bin/env python3
"""Stage a synthetic V975-enabled real V958 C++20 SI header for native MSVC.

No Wii DOL/ELF, privately generated source or original game assets are used.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from prepare_windows_composed_ack_v971 import stage as stage_ack, HERE

SWITCH='#define UNDERCOVER_V975_PRIVATE_TIME 1\n'
TIME_GEOMETRY="""namespace undercover::wii::v958 {
inline constexpr uint32_t time_call=0x80004008u;
inline constexpr std::array<AckCallSpan,7> time_spans{{
    {0x80004000u,0x80004010u},{0x80004100u,0x80004108u},
    {0x80004200u,0x80004218u},{0x80004300u,0x80004308u},
    {0x80004400u,0x80004410u},{0x80004500u,0x80004510u},
    {0x80004600u,0x80004610u}
}};
inline constexpr std::array<AckCallEdge,7> time_edges{{
    {0x80004000u,0x80004100u},{0x80004004u,0x80004200u},
    {0x80004210u,0x80004300u},{0x80004008u,0x80004500u},
    {0x80004500u,0x80004400u},{0x80004504u,0x80004600u},
    {0x80004604u,0x80004400u}
}};
inline constexpr std::array<AckMsrSite,2> msr_sites{{
    {0x80004404u,0x7c000124u},{0x80004604u,0x7c000124u}
}};
}
"""

def stage(dest:Path,host:Path=HERE)->int:
    count=stage_ack(dest,host)
    p=dest/'v958_private_second_ack.h'
    if p.is_symlink() or not p.is_file():raise ValueError('V976 predecessor header')
    original=(host/'synthetic_second_ack_expectations_v959.h').read_text(encoding='utf-8')
    if p.read_text(encoding='utf-8')!=original or original.count('#pragma once\n')!=1:
        raise ValueError('V976 predecessor identity')
    p.write_text(original.replace('#pragma once\n','#pragma once\n'+SWITCH,1)+TIME_GEOMETRY,encoding='utf-8')
    return count

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    a=p.parse_args()
    try:
        count=stage(a.destination)
    except (OSError,ValueError,UnicodeError):
        print('V976_MSVC_TIME_SOURCE staged=0 original_execution=0')
        return 1
    print(f'V976_MSVC_TIME_SOURCE staged=1 headers={count} synthetic=1 original_execution=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
