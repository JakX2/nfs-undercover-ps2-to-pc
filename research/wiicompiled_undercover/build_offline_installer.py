#!/usr/bin/env python3
"""Stage and compile an OFFLINE owner-local installer; never download or rebuild the game."""
from __future__ import annotations
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from offline_runtime import imported_dlls, plan_dlls

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LAUNCHER = ("undercover_launcher.ps1", "undercover_pc_keys.txt", "undercover_pc_keys_wasd.txt")
ART = {"undercover_keyboard_wasd.rgba": 349524, "undercover_pc_prompts_wasd.rgba": 49140,
       "undercover_backspace.rgba": 5460}

def checked(path, size=None):
    if not path.is_file() or path.is_symlink() or path.resolve() != path:
        raise ValueError(f"Missing or redirected file: {path}")
    if path.stat().st_size == 0 or (size is not None and path.stat().st_size != size):
        raise ValueError(f"Unexpected size: {path}")
    return path

def new_private(path):
    path = path.resolve()
    if path.exists() or path.is_relative_to(REPO):
        raise ValueError(f"Use a new private directory outside the checkout: {path}")
    return path

def copy(source, dest):
    checked(source)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as src, dest.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    if dest.stat().st_size != source.stat().st_size:
        raise ValueError(f"Incomplete copy: {source}")

def command(switch):
    return ('@echo off\r\nsetlocal DisableDelayedExpansion\r\n'
            'powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0offline_start.ps1" ' + switch +
            '\r\nif errorlevel 1 pause\r\n')

def prepare(root, exe, extractor, payload, runtime, system_dir, read_imports, here=HERE):
    if payload.exists():
        raise ValueError("Payload already exists")
    base = Path("port/research/wiicompiled_undercover")
    entries = [(checked(exe), Path("build-integrated/nfs.exe")),
               (checked(root / "build-work/generated/symbols.tsv"), Path("build-work/generated/symbols.tsv")),
               (checked(extractor), Path("uc-disc-import.exe")),
               (checked(extractor.parent / "EXTRACTOR-LICENSES.txt"), Path("EXTRACTOR-LICENSES.txt")),
               (checked(here / "offline_start.ps1"), Path("offline_start.ps1")),
               (checked(here / "third_party/smaa/LICENSE.txt"), Path("SMAA-LICENSE.txt")),
               (checked(here / "undercover_pc.ini"), Path("undercover_pc.ini"))]
    entries += [(checked(here / name), base / name) for name in LAUNCHER]
    for name, size in ART.items():
        entries.append((checked(root / name, size), Path(name)))
    keyboard = next((root / n for n in ("undercover_keyboard_v4.rgba", "undercover_keyboard_v3.rgba")
                     if (root / n).is_file() and (root / n).stat().st_size == 349524), None)
    if keyboard is None:
        raise ValueError("Missing arrow-key artwork (v4 or v3)")
    entries.append((checked(keyboard, 349524), Path(keyboard.name)))
    prompts = checked(root / "undercover_pc_prompts.rgba")
    if prompts.stat().st_size not in (27300, 43680, 49140):
        raise ValueError("Unexpected arrow-key prompt size")
    entries.append((prompts, Path(prompts.name)))
    # Optional owner-local replacements. Never copy a directory recursively.
    for name, size in (("nfsuc.ico", None), ("porsche_hero_inverse_probe.rgba", 1048576)):
        src = root / name
        if src.exists():
            entries.append((checked(src, size), Path(name)))
    payload.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".uc-payload-", dir=payload.parent) as tmp:
        stage = Path(tmp) / "payload"
        stage.mkdir()
        for src, dst in entries:
            copy(src, stage / dst)
        for name, src in plan_dlls(stage / "build-integrated/nfs.exe", runtime, system_dir, read_imports).items():
            copy(checked(src), stage / "build-integrated" / name)
        (stage / "build-integrated/uc_pc_executable.txt").write_text("nfs.exe\n", encoding="ascii")
        for name, switch in (("Play Undercover.cmd", "-PlayNow"),
                             ("Undercover Settings.cmd", ""),
                             ("Import Game Data.cmd", "-ImportOnly")):
            (stage / name).write_bytes(command(switch).encode("ascii"))
        with exe.open("rb") as stream:
            sha = hashlib.file_digest(stream, "sha256").hexdigest()
        with (stage / "build-integrated/nfs.exe").open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                raise ValueError("Game executable copy hash mismatch")
        (stage / "PRIVATE-BUILD.txt").write_text(
            "Owner-local native build, not cleared for redistribution.\n"
            "Original disc files and saves are not included.\n"
            "Game executable SHA256: " + sha + "\n"
            "Requires Windows x64, compatible OpenGL 4.5 driver and PowerShell 5.1.\n"
            "Review all runtime library and artwork rights before redistribution.\n",
            encoding="utf-8")
        if payload.exists():
            raise ValueError("Payload appeared during preparation")
        stage.rename(payload)
    return sha

def find_iscc(explicit):
    if explicit:
        return checked(explicit.resolve())
    found = shutil.which("ISCC.exe")
    if found:
        return Path(found).resolve()
    for var in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        if os.environ.get(var):
            for folder in ("Inno Setup 6", "Inno Setup 7", "Programs/Inno Setup 6", "Programs/Inno Setup 7"):
                candidate = Path(os.environ[var]) / folder / "ISCC.exe"
                if candidate.is_file():
                    return candidate
    raise ValueError("Install Inno Setup 6.3+ on build PC or pass --iscc")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("C:/UC-private"))
    parser.add_argument("--exe", type=Path, required=True, help="Known-working owner-local PGO executable")
    parser.add_argument("--extractor", type=Path, required=True)
    parser.add_argument("--payload", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runtime-bin", type=Path, default=Path("C:/msys64/clang64/bin"))
    parser.add_argument("--iscc", type=Path)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    try:
        if os.name != "nt":
            raise ValueError("Run on Windows build PC")
        root, exe, extractor, runtime = (x.resolve() for x in (args.root, args.exe, args.extractor, args.runtime_bin))
        payload, output = new_private(args.payload), new_private(args.output)
        if payload.is_relative_to(output) or output.is_relative_to(payload):
            raise ValueError("Use separate payload and output directories")
        system = Path(os.environ["SystemRoot"]).resolve() / "System32"
        if not system.is_dir():
            raise ValueError("System32 not found")
        objdump = checked(runtime / "llvm-objdump.exe")
        compiler = None if args.prepare_only else find_iscc(args.iscc)
        subprocess.run([str(checked(extractor)), "--self-test"], check=True)
        sha = prepare(root, exe, extractor, payload, runtime, system,
                      lambda image: imported_dlls(image, objdump))
        print(f"UC_PAYLOAD_OK: {payload}; nfs.exe SHA256={sha}", flush=True)
        if compiler:
            output.mkdir(parents=True)
            subprocess.run([str(compiler), f"/DPayloadDir={payload}", f"/O{output}",
                            str(HERE / "UndercoverOffline.iss")], check=True)
            setup = checked(output / "Undercover-PC-Preview-Setup.exe")
            print(f"UC_INSTALLER_OK: {setup} (unsigned, private owner-local only)")
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"UC_INSTALLER_FAILED: {exc}\n")

if __name__ == "__main__":
    raise SystemExit(main())
