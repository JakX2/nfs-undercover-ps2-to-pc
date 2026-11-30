#!/usr/bin/env python3
"""Read-only public-upstream census of the owner trace transport gate."""
from collections import Counter
import argparse
from pathlib import Path
import subprocess

PIN = '595f176f1d24cc54ff2e8389feed12d7fb553cc2'
# Reviewed exact source lines at PIN. A new consumer is not automatically
# benign: even another logging-only use requires review before promotion.
EXPECTED = Counter([
    ('nWiiRuntime/include/runtime/cpu_context.h', 'extern bool g_trace_calls;'),
    ('nWiiRuntime/include/runtime/cpu_context.h', 'void trace_call(uint32_t func_addr, CPUContext& ctx);'),
    ('nWiiRuntime/src/core/os_hle_stubs.cpp', 'bool g_trace_calls = []() {'),
    ('nWiiRuntime/src/core/os_hle_stubs.cpp', 'const char *env = std::getenv("NWII_TRACE_CALLS");'),
    ('nWiiRuntime/src/core/os_hle_stubs.cpp', 'void trace_call(uint32_t func_addr, CPUContext &ctx) {'),
    ('nWiiRecomp/src/recompiler.cpp', 'out << "    if (nwii::runtime::g_trace_calls && ctx.pc == 0x" << std::hex'),
    ('nWiiRecomp/src/recompiler.cpp', '<< ") nwii::runtime::trace_call(0x" << std::hex << std::uppercase'),
])
PATTERN = r'g_trace_calls|NWII_TRACE_CALLS|trace_call\('


def verify_refs(raw):
    if type(raw) is not bytes or not 0 < len(raw) <= 65536:
        raise ValueError('trace reference size')
    seen = Counter()
    positions = set()
    for row in raw.decode('utf-8').splitlines():
        fields = row.split(':', 3)
        if len(fields) != 4 or fields[0] != 'HEAD':
            raise ValueError('trace reference format')
        _, path, number, line = fields
        if (not number.isascii() or not number.isdecimal() or
                len(number) > 8 or int(number) < 1):
            raise ValueError('trace reference line')
        position = (path, int(number))
        if position in positions:
            raise ValueError('trace reference duplicate')
        positions.add(position)
        seen[(path, line.strip())] += 1
    if seen != EXPECTED:
        raise ValueError('trace reference inventory')
    return sum(seen.values())


def inspect(root):
    # Search the committed tree, not mutable checkout contents. Do not
    # configure, compile, execute, or obtain any original game inputs.
    git = ['git', '-C', str(root)]
    sha = subprocess.check_output(git + ['rev-parse', 'HEAD'],
                                  timeout=15, stderr=subprocess.PIPE)
    if sha.strip() != PIN.encode('ascii'):
        raise ValueError('trace upstream pin')
    raw = subprocess.check_output(
        git + ['grep', '-n', '-I', '-E', '-e', PATTERN, 'HEAD', '--',
               'nWiiRuntime', 'nWiiRecomp'],
        timeout=30, stderr=subprocess.PIPE)
    return verify_refs(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('upstream', type=Path)
    args = parser.parse_args()
    try:
        count = inspect(args.upstream)
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError):
        print('OWNER_TRACE_UPSTREAM verified=0 boot_verified=0')
        return 1
    print(f'OWNER_TRACE_UPSTREAM verified=1 references={count} boot_verified=0')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
