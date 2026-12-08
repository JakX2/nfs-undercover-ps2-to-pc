#!/usr/bin/env python3
"""Resolve explicit imported DLLs for the private offline package.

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

