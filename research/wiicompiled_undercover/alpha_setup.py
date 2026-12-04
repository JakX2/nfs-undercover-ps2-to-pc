#!/usr/bin/env python3
"""Alpha 0.1: build locally from an owner's verified extracted Wii disc."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import struct
import sys
import zipfile

PIN = "a60fb598e1e1482be8e674187b088bc5a81cd4f4"
ELF_SHA = "fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0"
ART_BUNDLE = "undercover_alpha_0.1_artwork.zip"
ART_BUNDLE_SHA = "3309bdfeb08f41e25badb6a8ad051c20f0d43807fe746297cb1052324de9857c"
ART = {
    "undercover_keyboard_v4.rgba": (349524, "4f2480adbc3b1a97afb915dc474e81e9324d5e60dc52de8da05ef950d52ea01f"),
    "undercover_backspace.rgba": (5460, "ea4f77322f76b41511e3e02addc79c13df957501d82f1d22627f586b07259dc1"),
    "undercover_pc_prompts.rgba": (49140, "a760a70257754f7e5b1757447888aea7e88b5ee48201db920eb8f84072f5c961"),
    "undercover_keyboard_wasd.rgba": (349524, "cedd485dd095639350e09993312a92ef9d5714da2a80337d6d4ce117c62b244f"),
    "undercover_pc_prompts_wasd.rgba": (49140, "2cf7a1ec4551289e41941ac331bab2f34a4074e8388d17d3a2e68f622c266dac"),
}
OPTIONS = ("UC_RENDERER_PERF", "UC_EFB_GATHER", "UC_GL_STATE_CACHE",
           "UC_GX_FASTPATH", "UC_GX_SNAPSHOTS", "UC_GX_PARSER_CACHE", "UC_GX_RECORDS",
           "UC_PC_HOST", "UC_PC_CONTROL_OVERRIDE", "UC_PC_CONTROL_TEXT", "UC_PC_TITLE_CLEANUP")
OUTPUTS = ("wiikit", "build-work", "build-integrated", "aems-native",
           "nand-integrated", "undercover_pc.ini", "Play Undercover.cmd", "alpha-install.txt")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_art(root):
    for name, (size, digest) in ART.items():
        path = root / name
        require(path.is_file() and path.stat().st_size == size, "Missing or wrong-size artwork: " + name)
        with path.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == digest, "Wrong artwork revision: " + name)


def read_art_bundle(archive):
    with archive.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == ART_BUNDLE_SHA,
                "Wrong bundled artwork ZIP revision")
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            names = z.namelist()
            require(len(names) == len(ART) + 1 and set(names) == set(ART) | {"ARTWORK_README.txt"},
                    "Unexpected bundled artwork members")
            artwork = {}
            for name, (size, digest) in ART.items():
                require(z.getinfo(name).file_size == size, "Wrong bundled artwork size: " + name)
                data = z.read(name)
                require(len(data) == size and hashlib.sha256(data).hexdigest() == digest,
                        "Wrong bundled artwork revision: " + name)
                artwork[name] = data
    return artwork


def check_art_destinations(root, artwork):
    for name, data in artwork.items():
        path = root / name
        require(not path.is_symlink(), "Redirected artwork destination: " + name)
        if path.exists():
            require(path.is_file() and path.stat().st_size == len(data) and path.read_bytes() == data,
                    "Existing artwork differs; use a fresh root: " + name)


def install_art(root, artwork):
    check_art_destinations(root, artwork)
    for name, data in artwork.items():
        path = root / name
        if not path.exists():
            with path.open("xb") as f:
                f.write(data)
    check_art(root)


def check_fresh(root):
    for name in OUTPUTS:
        path = root / name
        require(not path.exists() and not path.is_symlink(), "Existing installation output; use a fresh root: " + name)


def commands(root, tools, python, jobs):
    # Native Windows Python constructs native paths; CMake receives forward slashes.
    up = root / "wiikit"
    work = root / "build-work"
    gen = work / "generated"
    build = root / "build-integrated"
    banks = root / "aems-native"
    disc = root / "disc"
    return [
        ("clone", ["git", "-c", "core.autocrlf=false", "clone", "--no-checkout", "https://github.com/vs-sr-dev/wiikit.git", str(up)]),
        ("checkout", ["git", "-C", str(up), "-c", "core.autocrlf=false", "checkout", "--detach", PIN]),
        ("translate", [python, "-m", "wiikit.recomp", str(disc / "files/NfsMWRelease.elf"), "--out", str(gen), "--no-comments", "--hooks", str(tools / "aems_hooks.txt")]),
        ("audio", [python, str(tools / "aems_offline.py"), "--upstream", str(up), "--disc-root", str(disc), "--out", str(banks)]),
        ("configure", ["cmake", "-S", gen.as_posix(), "-B", build.as_posix(), "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_COMPILER=clang++", "-DWIIKIT_EXTRA=" + (tools / "wiikit_extra.cmake").as_posix(), "-DUC_AEMS_NATIVE_DIR=" + banks.as_posix(), "-DUC_AEMS_CAPTURE=OFF", "-DUC_PC_TEX_CAPTURE=OFF"] + ["-D" + name + "=ON" for name in OPTIONS]),
        ("build", ["cmake", "--build", str(build), "--target", "linkcheck", "wiiboot", "--parallel", str(jobs)]),
        ("linkcheck", [str(build / "linkcheck.exe")]),
    ]


def run_stage(name, command, root, env):
    log = root / "build-work" / (name + ".private.log")
    print("Alpha setup: " + name, flush=True)
    with log.open("xb") as f:
        subprocess.run(command, cwd=root, env=env, stdout=f, stderr=subprocess.STDOUT, check=True)


def verify_link(root):
    work = root / "build-work"
    report = (work / "generated/report.txt").read_text(encoding="utf-8")
    entries = re.findall(r"^entries\s+(\d+) \(\d+ inside units\)$", report, re.M)
    log = (work / "linkcheck.private.log").read_text(encoding="utf-8").strip()
    m = re.fullmatch(r"linked (\d+) recompiled functions; first [0-9A-Fa-f]{8}, last [0-9A-Fa-f]{8}", log)
    require(len(entries) == 1 and m is not None and int(entries[0]) > 0 and entries[0] == m[1], "Native linkcheck count mismatch")
    for path in (root / "build-integrated/wiiboot.exe", work / "generated/symbols.tsv"):
        require(path.is_file() and path.stat().st_size > 0, "Missing native build output: " + path.name)


def launcher_text(runtime_bin):
    runtime = str(runtime_bin)
    require(not any(c in runtime for c in '%!&|<>^"\r\n'), "Unsupported special character in runtime path")
    return '@echo off\nsetlocal DisableDelayedExpansion\npowershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0port\\research\\wiicompiled_undercover\\undercover_launcher.ps1" -Root "%~dp0." -RuntimeBin "' + runtime + '"\nif errorlevel 1 pause\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    try:
        require(os.name == "nt" and os.environ.get("MSYSTEM") == "CLANG64" and sys.version_info >= (3, 11), "Use native Windows Python 3.11+ in MSYS2 CLANG64")
        require(1 <= args.jobs <= 16, "Choose 1 to 16 build jobs")
        root = args.root.resolve()
        tools = Path(__file__).resolve().parent
        require(tools == root / "port/research/wiicompiled_undercover", "Clone the alpha branch into ROOT/port")
        require(all(shutil.which(x) for x in ("git", "clang++", "cmake", "ninja")), "Missing CLANG64 build dependencies")
        source_rev = subprocess.check_output(["git", "-C", str(root / "port"), "rev-parse", "HEAD"], text=True).strip()
        require(re.fullmatch(r"[0-9a-f]{40}", source_rev) is not None, "Missing source revision")
        dirty = subprocess.check_output(["git", "-C", str(root / "port"), "status", "--porcelain", "--untracked-files=no"], text=True)
        require(not dirty.strip(), "Use a clean release source checkout")
        runtime_bin = Path(shutil.which("clang++")).resolve().parent
        require((runtime_bin / "SDL3.dll").is_file(), "SDL3.dll missing in CLANG64 bin")
        launcher = launcher_text(runtime_bin)
        check_fresh(root)
        artwork = read_art_bundle(tools / "artwork" / ART_BUNDLE)
        check_art_destinations(root, artwork)
        from wiikit_boot import validate_disc
        disc = root / "disc"
        validate_disc(disc)
        require((disc / "sys/boot.bin").read_bytes()[:6] == b"RX9E69", "Unsupported disc ID; RX9E69 required")
        with (disc / "files/NfsMWRelease.elf").open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == ELF_SHA, "Unsupported original ELF revision")
        print("Alpha setup: input validation passed", flush=True)
        if args.check_only:
            return 0
        (root / "build-work").mkdir()
        env = os.environ.copy()
        env.update(PYTHONPATH=str(root), PYTHONNOUSERSITE="1", PYTHONUTF8="1")
        for name, command in commands(root, tools, sys.executable, args.jobs):
            run_stage(name, command, root, env)
        verify_link(root)
        install_art(root, artwork)
        (root / "nand-integrated").mkdir()
        with (root / "undercover_pc.ini").open("xb") as f:
            f.write((tools / "undercover_pc.ini").read_bytes())
        with (root / "Play Undercover.cmd").open("x", encoding="utf-8", newline="\r\n") as f:
            f.write(launcher)
        with (root / "alpha-install.txt").open("x", encoding="utf-8") as f:
            f.write("Alpha 0.1 candidate: native linkcheck passed; gameplay not tested by setup.\nPort " + source_rev + "\nWiiKit " + PIN + "\n")
        print("Alpha setup: native build complete. Open Play Undercover.cmd; verify gameplay locally.")
        return 0
    except (OSError, ValueError, UnicodeError, struct.error, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        print("Alpha setup stopped:", exc, file=sys.stderr)
        print("Keep the existing disc and installation; private build logs are in build-work if it was created.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
