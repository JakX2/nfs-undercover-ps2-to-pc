#!/usr/bin/env python3
"""One-pass generated-shard owner/entry count finder (original-free code).

Build afresh on the already staged generated C++ strings. Never persist
across installer operations because the generated shards are mutable.
No original code, guest addresses or source text are printed here.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import re
from typing import Mapping

# The pinned emitter permits fn_ and func_ declarations. Match the exact
# legacy DEF syntax from prepare_v625_ipc_client and retain its case rules.
DEF = re.compile(r'(?m)^void ((?:fn|func)_[0-9A-Fa-f]+)\(CPUContext& ctx\) \{')
# The exact pre-existing entry_count() pattern, generalized to one scan of
# all candidate roots and an identical hexadecimal backreference.
TRACE = re.compile(
    r'(?mi)^\s*if \(nwii::runtime::g_trace_calls && ctx\.pc == 0x([0-9a-f]+)\) '
    r'nwii::runtime::trace_call\(0x\1, ctx\);\s*$'
)


class GeneratedRootIndex:
    def __init__(self, sources: Mapping[Path, str], required: tuple[int,...]):
        if not sources or any(type(s) is not str for s in sources.values()):
            raise ValueError('postalarm wireless tree')
        # Limit the index to the actual verified wireless/callback roots:
        # indexing every translated function needlessly duplicates memory.
        if (type(required) is not tuple or not 1<=len(required)<=64 or
                len(set(required))!=len(required) or
                any(type(x) is not int or not 0<=x<=0xFFFFFFFF
                    for x in required)):
            raise ValueError('postalarm wireless owner')
        self._required=frozenset(required)
        owners: dict[int, list[Path]] = {}
        traces: Counter[int] = Counter()
        for path, content in sources.items():
            if not isinstance(path, Path):
                raise ValueError('postalarm wireless tree')
            for decl in DEF.finditer(content):
                addr=int(decl.group(1).split('_', 1)[1], 16)
                if addr in self._required:
                    owners.setdefault(addr, []).append(path)
            for match in TRACE.finditer(content):
                spelling=match.group(1)
                addr=int(spelling, 16)
                # Legacy entry_count() formats addresses with 0x{root:X};
                # noncanonical leading zeros were never accepted.
                if addr in self._required and spelling.upper()==f'{addr:X}':
                    traces[addr]+=1
        self._owners={pc:tuple(paths) for pc,paths in owners.items()}
        self._traces=traces

    def owner(self, addr: int) -> Path:
        if (type(addr) is not int or not 0<=addr<=0xFFFFFFFF or
                addr not in self._required):
            raise ValueError('postalarm wireless owner')
        owners=self._owners.get(addr,())
        if len(owners)!=1 or self._traces[addr]!=1:
            raise ValueError('postalarm wireless owner')
        return owners[0]
