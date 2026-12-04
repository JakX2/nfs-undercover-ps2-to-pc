#!/usr/bin/env python3
"""Stage imported CLANG64 DLLs beside an owner-local Windows executable.

Run on the BUILD computer, using the same toolchain that built wiiboot.
No game files, Windows system DLLs or network downloads are copied.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

IMPORT = re.compile(r"^\s*DLL Name:\s*([A-Za-z0-9_.+-]+\.dll)\s*$", re.I | re.M)


def imported_dlls(image, objdump):
    result = subprocess.run([str(objdump), "-p", str(image)], check=True,
                            capture_output=True, text=True, errors="replace")
    names = {m.casefold() for m in IMPORT.findall(result.stdout)}
    if "DLL Name:" in result.stdout and not names:
        raise ValueError("Unrecognized import output: " + image.name)
    return names


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").digest()


def plan_dlls(exe, runtime_bin, system_dir, read_imports):
    pending = [exe]
    seen = set()
    copies = {}
    while pending:
        for name in sorted(read_imports(pending.pop())):
            name = name.casefold()
            if not re.fullmatch(r"[a-z0-9_.+-]+\.dll", name):
                raise ValueError("Unexpected DLL import name")
            if name in seen:
                continue
            seen.add(name)
            if name.startswith(("api-ms-win-", "ext-ms-win-")) or (system_dir / name).is_file():
                continue
            source = runtime_bin / name
            destination = exe.parent / name
            if not source.is_file():
                raise ValueError("Unresolved non-system DLL: " + name)
            if destination.is_symlink() or (destination.exists() and
                    (not destination.is_file() or digest(destination) != digest(source))):
                raise ValueError("Existing DLL differs: " + name)
            copies[name] = source
            pending.append(source)
    if "sdl3.dll" not in copies:
        raise ValueError("SDL3 import not found; review dependency scan")
    return copies


def stage_runtime(root, runtime_bin, objdump, system_dir):
    exe = root / "build-integrated/wiiboot.exe"
    if not exe.is_file():
        raise ValueError("Missing compiled wiiboot.exe")
    copies = plan_dlls(exe, runtime_bin, system_dir,
                       lambda image: imported_dlls(image, objdump))
    for name, source in sorted(copies.items()):
        destination = exe.parent / name
        if not destination.exists():
            with source.open("rb") as src, destination.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        if digest(destination) != digest(source):
            raise ValueError("Copied DLL hash mismatch: " + name)
        print("Runtime DLL: " + name)
    return len(copies)


def launcher_text():
    return ('@echo off\nsetlocal DisableDelayedExpansion\n'
            'powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File '
            '"%~dp0port\\research\\wiicompiled_undercover\\undercover_launcher.ps1" '
            '-Root "%~dp0." -RuntimeBin "%~dp0build-integrated"\n'
            'if errorlevel 1 pause\n')


def repair_launcher(root):
    path = root / "Play Undercover.cmd"
    backup = root / "Play Undercover.cmd.pre-portable.bak"
    if path.exists() and not backup.exists():
        with backup.open("xb") as f:
            f.write(path.read_bytes())
    tmp = root / "Play Undercover.cmd.portable.tmp"
    with tmp.open("x", encoding="utf-8", newline="\r\n") as f:
        f.write(launcher_text())
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    try:
        if os.name != "nt" or os.environ.get("MSYSTEM") != "CLANG64":
            raise ValueError("Run from MSYS2 CLANG64 on the build PC")
        clang = shutil.which("clang++")
        if not clang:
            raise ValueError("clang++ not found")
        runtime = Path(clang).resolve().parent
        objdump = runtime / "llvm-objdump.exe"
        if not objdump.is_file():
            raise ValueError("llvm-objdump missing: install mingw-w64-clang-x86_64-llvm")
        root = args.root.resolve()
        if not (root / "port/research/wiicompiled_undercover/undercover_launcher.ps1").is_file():
            raise ValueError("Missing alpha launcher checkout under ROOT/port")
        system = Path(os.environ["SystemRoot"]) / "System32"
        if not system.is_dir():
            raise ValueError("Windows system directory missing")
        count = stage_runtime(root, runtime, objdump, system)
        repair_launcher(root)
        print(f"Portable launcher prepared: {count} runtime DLLs. No rebuild needed.")
        print("Test on a PC without MSYS2; static imports do not prove all runtime dependencies.")
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print("Portable setup failed:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
