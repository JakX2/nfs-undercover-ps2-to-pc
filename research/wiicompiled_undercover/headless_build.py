#!/usr/bin/env python3
"""Private Linux headless WiiKit runtime link; no SDL or rendered output.

Reuse an owner-local verified core-link build, but replace services_stub and
linkcheck with WiiKit's hardware services and explicit disabled host outputs.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys

from core_link import build_graph, ninja_path

DISC_SHA = 'fdc83c7a3cba297ac96b7ee994e68054473074c2f8a5781fff670bc304ab0287'


def strict_disc_source(source):
    if hashlib.sha256(source).hexdigest() != DISC_SHA:
        raise ValueError('unexpected pinned disc.cpp identity')
    old = '''        if (!f) continue;
        _fseeki64(f, (int64_t)(a - it->off), SEEK_SET);
        size_t got = std::fread(out + (a - off), 1, (size_t)(b - a), f);
        (void)got;'''
    new = '''        if (!f) rt_die("UC_DISC_REQUIRED_FILE_MISSING: %s", it->path.c_str());
        if (_fseeki64(f, (int64_t)(a - it->off), SEEK_SET) != 0)
            rt_die("UC_DISC_SEEK_FAILED: %s", it->path.c_str());
        size_t got = std::fread(out + (a - off), 1, (size_t)(b - a), f);
        if (got != b - a) rt_die("UC_DISC_SHORT_READ: %s", it->path.c_str());'''
    text = source.decode('utf-8')
    if text.count(old) != 1:
        raise ValueError('disc patch anchor mismatch')
    return text.replace(old, new)


def write_changed(path, text):
    if not path.is_file() or path.read_text(encoding='utf-8') != text:
        path.write_text(text, encoding='utf-8')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--generated', required=True, type=Path)
    p.add_argument('--runtime', required=True, type=Path)
    p.add_argument('--core-build', required=True, type=Path)
    p.add_argument('--build', required=True, type=Path)
    p.add_argument('--jobs', type=int, default=3)
    a = p.parse_args()
    if sys.platform != 'linux' or not 1 <= a.jobs <= 32:
        p.error('requires Linux and 1..32 jobs')
    stage = 'core'
    try:
        generated, runtime, core, build = (x.resolve() for x in
                                           (a.generated, a.runtime, a.core_build, a.build))
        tools = Path(__file__).resolve().parent
        if len({generated, runtime, core, build}) != 4:
            raise ValueError('distinct private directories required')
        # Refresh the exact original-free link graph and linkcheck before reuse.
        cmd = [sys.executable, str(tools/'core_link.py'), '--generated', str(generated),
               '--runtime', str(runtime), '--build', str(core), '--jobs', str(a.jobs)]
        if subprocess.run(cmd).returncode:
            return 1
        stage = 'graph'
        _, units, _ = build_graph(generated, runtime)
        objs = [ninja_path(core/f'o{i:03}.o') for i in range(units-2)]
        build.mkdir(parents=True, exist_ok=True)
        strict = build/'disc_strict.cpp'
        write_changed(strict, strict_disc_source((runtime/'disc.cpp').read_bytes()))
        files = [runtime/(n+'.cpp') for n in ('os','hw','gx','gxtex','ios','sysconf','boot','wpad','ax','wiiboot')]
        files += [tools/'headless_host.cpp', strict, tools/'undercover_layer.cpp']
        if not all(f.is_file() for f in files):
            raise ValueError('missing headless source')
        lines = ['rule cxx', f'  command = clang++ -std=c++20 -O1 -w -pthread -I"{ninja_path(runtime)}" -MMD -MF $out.d -c $in -o $out',
                 '  depfile = $out.d', '  deps = gcc', 'rule link', '  command = clang++ -pthread $in -o $out']
        for i, f in enumerate(files):
            obj = f'h{i:02}.o'
            lines.append(f'build {obj}: cxx {ninja_path(f)}')
            objs.append(obj)
        lines += ['build wiiboot-headless: link '+' '.join(objs),
                  'build kpad-test.o: cxx '+ninja_path(tools/'kpad_bounds_test.cpp'),
                  'build kpad-bounds-test: link '+ ' '.join(o for o in objs if o != 'h09.o')+' kpad-test.o',
                  'default wiiboot-headless kpad-bounds-test']
        write_changed(build/'build.ninja', '\n'.join(lines)+'\n')
        stage = 'native_link'
        with (build/'build.private.log').open('wb') as log:
            rc = subprocess.run(['ninja','-j',str(a.jobs)], cwd=build, stdout=log, stderr=subprocess.STDOUT).returncode
        print(f'UC_HEADLESS_LINK rc={rc} core_objects={units-2} runtime_units={len(files)} guest_execution=not_attempted', flush=True)
        if rc:
            return 1
        stage = 'kpad_canary'
        result = subprocess.run([str(build/'kpad-bounds-test')], cwd=build,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30)
        (build/'kpad.private.log').write_text(result.stdout, encoding='utf-8')
        if result.returncode or 'UC_KPAD_BOUNDS old_overwrite_reproduced=1 fixed_canaries_intact=1' not in result.stdout.splitlines():
            raise ValueError('KPAD canary test failed')
        print('UC_KPAD_BOUNDS old_overwrite_reproduced=1 fixed_canaries_intact=1', flush=True)
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f'UC_HEADLESS_FAILED stage={stage} class={type(exc).__name__}', flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
