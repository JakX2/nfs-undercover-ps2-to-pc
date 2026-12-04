#!/usr/bin/env python3
"""Owner-local WiiKit generated-code linkcheck, deliberately without hardware.

This never executes guest code. All generated sources, objects, native binary,
and compiler diagnostics stay in the owner's private work directory.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import time


def ninja_path(path):
    value = str(path).replace('\\', '/')
    if '\n' in value or '\r' in value or '$' in value or '"' in value:
        raise ValueError('unsupported workspace path')
    return value.replace(':', '$:').replace(' ', '$ ')


def build_graph(generated, runtime):
    generated, runtime = generated.resolve(), runtime.resolve()
    shards = sorted(generated.glob('recomp_*.cpp'))
    if not shards:
        raise ValueError('no translated shards')
    files = shards + [generated / n for n in ('table.cpp', 'hooks.cpp', 'rso.cpp')]
    files += [runtime / n for n in ('core.cpp', 'mem.cpp', 'rso.cpp', 'services_stub.cpp', 'linkcheck.cpp')]
    if not all(p.is_file() for p in files):
        raise ValueError('missing source')
    include = ninja_path(runtime)
    exe = 'linkcheck.exe' if os.name == 'nt' else 'linkcheck'
    lines = ['rule cxx', f'  command = clang++ -std=c++20 -O0 -w -I"{include}" -MMD -MF $out.d -c $in -o $out',
             '  depfile = $out.d', '  deps = gcc', 'rule link', '  command = clang++ -pthread $in -o $out']
    objects = []
    for i, source in enumerate(files):
        obj = f'o{i:03}.o'
        objects.append(obj)
        lines.append(f'build {obj}: cxx {ninja_path(source)}')
    lines.append(f'build {exe}: link ' + ' '.join(objects))
    lines.append(f'default {exe}')
    return '\n'.join(lines) + '\n', len(files), exe


def expected_entries(generated):
    report = (generated / 'report.txt').read_text(encoding='utf-8')
    matches = re.findall(r'^entries\s+(\d+) \(\d+ inside units\)$', report, re.M)
    if len(matches) != 1 or int(matches[0]) <= 0:
        raise ValueError('unexpected translation report')
    return int(matches[0])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--generated', required=True, type=Path)
    p.add_argument('--runtime', required=True, type=Path)
    p.add_argument('--build', required=True, type=Path)
    p.add_argument('--jobs', type=int, default=3)
    a = p.parse_args()
    if not 1 <= a.jobs <= 32:
        p.error('jobs must be 1..32')
    stage = 'graph'
    try:
        expected = expected_entries(a.generated)
        graph, units, exe = build_graph(a.generated, a.runtime)
        build = a.build.resolve()
        build.mkdir(parents=True, exist_ok=True)
        manifest = build / 'build.ninja'
        if not manifest.is_file() or manifest.read_text(encoding='utf-8') != graph:
            manifest.write_text(graph, encoding='utf-8')
        stage = 'compile_link'
        t = time.monotonic()
        with (build / 'compile.private.log').open('wb') as log:
            rc = subprocess.run(['ninja', '-j', str(a.jobs)], cwd=build, stdout=log, stderr=subprocess.STDOUT).returncode
        print(f'UC_WIIKIT_CORE_BUILD rc={rc} units={units} seconds={int(time.monotonic()-t)}', flush=True)
        if rc:
            return 1
        stage = 'linkcheck'
        completed = subprocess.run([str(build / exe)], cwd=build, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, timeout=60)
        (build / 'linkcheck.private.log').write_text(completed.stdout, encoding='utf-8')
        match = re.fullmatch(r'linked (\d+) recompiled functions; first [0-9A-Fa-f]{8}, last [0-9A-Fa-f]{8}', completed.stdout.strip())
        if completed.returncode or not match or int(match[1]) != expected:
            raise ValueError('linkcheck count mismatch')
        print(f'UC_WIIKIT_CORE_LINK passed=1 entries={expected} guest_execution=not_attempted hardware=not_linked', flush=True)
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f'UC_WIIKIT_CORE_FAILED stage={stage} class={type(exc).__name__}', flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
