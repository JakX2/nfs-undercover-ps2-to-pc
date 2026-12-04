#!/usr/bin/env python3
"""Private Linux SDL3/OpenGL render link using the verified WiiKit core build.

Use real offscreen EGL/OpenGL, not simulated pixels. The SDL ZIP is the exact
owner-provided source snapshot. Outputs and raw build logs stay private.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import shlex
import subprocess
import sys
import zipfile

from core_link import build_graph, ninja_path
from headless_build import write_changed

SDL_SHA = '255f4494e62f593273a2dc7fda8b279df49f6e762021394b5db48ab618506abe'
SDL_REV = b'af65db009709c9e146052b8734dd2864949fcd5f'


def stage_sdl(archive, work):
    with archive.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SDL_SHA:
            raise ValueError('unexpected SDL archive')
    with zipfile.ZipFile(archive) as z:
        if z.comment != SDL_REV:
            raise ValueError('unexpected SDL revision')
        # The digest pins every archive byte. Reject redirected destinations
        # and unexpected paths even for the approved snapshot.
        for entry in z.infolist():
            rel = Path(entry.filename)
            if (not rel.parts or rel.parts[0] != 'SDL-main' or rel.is_absolute()
                    or '..' in rel.parts or (entry.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError('unexpected SDL member')
            dest = work / rel
            if dest.resolve() != dest:
                raise ValueError('redirected SDL member')
            if entry.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                data = z.read(entry)
                if not dest.is_file() or dest.read_bytes() != data:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
    headers = work / 'gl-headers' / 'GL'
    headers.mkdir(parents=True, exist_ok=True)
    write_changed(headers/'gl.h', '#include <SDL3/SDL_opengl.h>\n')
    write_changed(headers/'glext.h', '#include <SDL3/SDL_opengl_glext.h>\n')
    # SDL's own real OpenGL declarations and pointer typedefs; no GL mocks.
    write_changed(headers/'glcorearb.h', '#pragma once\n#define SDL_OPENGL_1_NO_PROTOTYPES\n#define SDL_OPENGL_1_FUNCTION_TYPEDEFS\n#include <SDL3/SDL_opengl.h>\n')


def run(stage, command, work, jobs=None):
    with (work / (stage + '.private.log')).open('wb') as log:
        rc = subprocess.run(command, cwd=work, stdout=log, stderr=subprocess.STDOUT).returncode
    print(f'UC_RENDER_STAGE name={stage} rc={rc}', flush=True)
    if rc:
        raise ValueError('renderer stage failed')


def render_graph(generated, runtime, core, headless, sdl_work):
    _, units, _ = build_graph(generated, runtime)
    # These are the exact object indices emitted by headless_build.py. Its
    # host output stubs (h10.o) are deliberately excluded.
    objects = [core/f'o{i:03}.o' for i in range(units-2)]
    objects += [headless/f'h{i:02}.o' for i in range(13) if i != 10]
    if not all(p.is_file() for p in objects):
        raise ValueError('missing refreshed native objects')
    sd = sdl_work/'sdl-install'
    headers = sdl_work/'gl-headers'
    # Ninja escapes paths on the edge; shell quoting for command options.
    def q(p):
        return shlex.quote(str(p)).replace('$', '$$')
    lines = ['rule cxx', f'  command = clang++ -std=c++20 -O2 -pthread -I{q(runtime)} -I{q(sd/"include")} -I{q(headers)} -MMD -MF $out.d -c $in -o $out',
             '  depfile = $out.d', '  deps = gcc', 'rule link',
             f'  command = clang++ -pthread $in -L{q(sd/"lib")} -Wl,-rpath,{q(sd/"lib")} -lSDL3 -o $out']
    names = [ninja_path(p) for p in objects]
    for n in ('video', 'audio', 'gxshader'):
        source = runtime/(n+'.cpp')
        if not source.is_file():
            raise ValueError('missing renderer source')
        lines.append(f'build {n}.o: cxx {ninja_path(source)}')
        names.append(n+'.o')
    lines.append('build wiiboot-render: link ' + ' '.join(names) + ' | ' + ninja_path(sd/'lib/libSDL3.so'))
    lines.append('default wiiboot-render')
    return '\n'.join(lines)+'\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('generated', 'runtime', 'core-build', 'headless-build', 'sdl-archive', 'sdl-work', 'build'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--jobs', type=int, default=3)
    a = p.parse_args()
    if sys.platform != 'linux' or not 1 <= a.jobs <= 32:
        p.error('requires Linux and 1..32 jobs')
    stage = 'preflight'
    try:
        g, rt, c, h, arc, sw, b = (x.resolve() for x in (a.generated, a.runtime, a.core_build,
                                  a.headless_build, a.sdl_archive, a.sdl_work, a.build))
        if len({g, rt, c, h, sw, b}) != 6:
            raise ValueError('distinct directories required')
        for path in (g, rt, c, h, sw, b):
            ninja_path(path)
        sw.mkdir(parents=True, exist_ok=True)
        b.mkdir(parents=True, exist_ok=True)
        stage = 'sdl_source'
        stage_sdl(arc, sw)
        stage = 'sdl_configure'
        flags = f'-I{shlex.quote(str(sw/"gl-headers"))} -I{shlex.quote(str(sw/"SDL-main/include"))}'
        run(stage, ['cmake', '-S', str(sw/'SDL-main'), '-B', str(sw/'sdl-build'), '-G', 'Ninja',
                    '-DCMAKE_BUILD_TYPE=Release', '-DCMAKE_INSTALL_PREFIX='+str(sw/'sdl-install'),
                    '-DCMAKE_INSTALL_LIBDIR=lib', '-DSDL_SHARED=ON', '-DSDL_STATIC=OFF', '-DSDL_TESTS=OFF',
                    '-DSDL_TEST_LIBRARY=OFF', '-DSDL_EXAMPLES=OFF', '-DSDL_UNIX_CONSOLE_BUILD=ON',
                    '-DSDL_X11=OFF', '-DSDL_WAYLAND=OFF', '-DSDL_KMSDRM=OFF', '-DSDL_OFFSCREEN=ON',
                    '-U', 'HAVE_OPENGL', '-DCMAKE_C_FLAGS='+flags], sw)
        # Refuse a build that silently omits desktop GL or EGL.
        cache = (sw/'sdl-build/CMakeCache.txt').read_text(encoding='utf-8')
        if not all(key+'=1' in cache.splitlines() for key in ('HAVE_OPENGL:INTERNAL', 'HAVE_OPENGL_EGL:INTERNAL')):
            raise ValueError('offscreen GL/EGL checks failed')
        stage = 'sdl_build'
        run(stage, ['cmake', '--build', str(sw/'sdl-build'), '--parallel', str(a.jobs)], sw)
        stage = 'sdl_install'
        run(stage, ['cmake', '--install', str(sw/'sdl-build')], sw)
        stage = 'core_runtime'
        tools = Path(__file__).resolve().parent
        if subprocess.run([sys.executable, str(tools/'headless_build.py'), '--generated', str(g),
                           '--runtime', str(rt), '--core-build', str(c), '--build', str(h),
                           '--jobs', str(a.jobs)]).returncode:
            return 1
        stage = 'renderer_link'
        write_changed(b/'build.ninja', render_graph(g, rt, c, h, sw))
        run(stage, ['ninja', '-j', str(a.jobs)], b)
        if not (b/'wiiboot-render').is_file():
            raise ValueError('missing native renderer')
        print('UC_RENDER_LINK passed=1 host=linux_x86_64 sdl3=enabled guest_boot=not_attempted', flush=True)
        return 0
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        print(f'UC_RENDER_FAILED stage={stage} class={type(exc).__name__}', flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
