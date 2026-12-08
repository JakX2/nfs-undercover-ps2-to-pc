#!/usr/bin/env python3
"""Freeze the pinned WiiKit disc reader into a standalone Windows helper.

Run using official Windows x64 CPython 3.12, with requirements installed.
No game files are read or bundled.
"""
import argparse
import importlib.metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PIN = 'a60fb598e1e1482be8e674187b088bc5a81cd4f4'
PACKAGES = ('pyinstaller', 'pycryptodome', 'zstandard', 'altgraph',
            'packaging', 'pefile', 'pyinstaller-hooks-contrib', 'pywin32-ctypes')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wiikit', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    try:
        if os.name != 'nt' or sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32:
            raise ValueError('Use official Windows x64 CPython 3.12, not MSYS Python')
        wiikit, output = args.wiikit.resolve(), args.output.resolve()
        if wiikit.name != 'wiikit' or not (wiikit / 'disc.py').is_file():
            raise ValueError('Expected pinned wiikit checkout')
        rev = subprocess.check_output(['git', '-C', str(wiikit), 'rev-parse', 'HEAD'], text=True).strip()
        if rev != PIN:
            raise ValueError('Unexpected WiiKit revision')
        if subprocess.check_output(['git', '-C', str(wiikit), 'status', '--porcelain', '--untracked-files=no'], text=True).strip():
            raise ValueError('WiiKit tracked files must be unmodified')
        if output.exists() or output.is_relative_to(ROOT.parents[1]):
            raise ValueError('Use a new output directory outside the repository')
        for package in PACKAGES:
            importlib.metadata.version(package)
        output.mkdir(parents=True)
        dist = output / 'dist'
        subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm',
                        '--onefile', '--console', '--name', 'uc-disc-import',
                        '--paths', str(wiikit.parent), '--paths', str(ROOT),
                        '--collect-all', 'Crypto', '--collect-all', 'zstandard',
                        '--distpath', str(dist), '--workpath', str(output/'work'),
                        '--specpath', str(output), str(ROOT/'offline_disc_import.py')], check=True)
        exe = dist / 'uc-disc-import.exe'
        subprocess.run([str(exe), '--self-test'], check=True)
        licenses = dist / 'extractor-licenses'
        licenses.mkdir()
        shutil.copyfile(wiikit/'LICENSE', licenses/'WiiKit.txt')
        # Preserve distribution license/notice files from frozen dependencies.
        for package in PACKAGES:
            meta = importlib.metadata.distribution(package)
            dest = licenses / package
            dest.mkdir()
            for f in meta.files or ():
                name = Path(str(f)).name.lower()
                if ('license' in name or 'copying' in name or 'notice' in name) and str(f).endswith(('.txt', '.md', 'LICENSE', 'COPYING', 'NOTICE')):
                    src = Path(meta.locate_file(f))
                    if src.is_file():
                        shutil.copyfile(src, dest / (str(f).replace('/', '_').replace('\\', '_')))
        python_license = Path(sys.base_prefix) / 'LICENSE.txt'
        if not python_license.is_file():
            raise ValueError('Missing CPython LICENSE.txt')
        shutil.copyfile(python_license, licenses/'CPython.txt')
        with (dist / 'EXTRACTOR-LICENSES.txt').open('w', encoding='utf-8') as out:
            for file in sorted(licenses.rglob('*')):
                if file.is_file():
                    out.write('\n===== '+file.relative_to(licenses).as_posix()+' =====\n')
                    out.write(file.read_text(encoding='utf-8', errors='replace'))
        print(f'UC_EXTRACTOR_OK: {exe}')
        return 0
    except (OSError, ValueError, subprocess.SubprocessError, importlib.metadata.PackageNotFoundError) as exc:
        p.exit(1, f'UC_EXTRACTOR_FAILED: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
