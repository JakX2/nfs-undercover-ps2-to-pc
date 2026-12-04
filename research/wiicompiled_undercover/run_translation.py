#!/usr/bin/env python3
"""Private full-DOL WiiCompiled translation/build-graph experiment.

Run outside the repository. No game-derived files or raw tool output are
published. The generic profile deliberately registers no Mario Kart hooks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "native_recomp"))
from wii_recomp_preflight import emit, parse_elf  # noqa: E402

PIN = "6b06f7303ae63a4d74c61e33a018f71ecd9dcf56"
ELF_SHA = "fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0"
DOL_SHA = "16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4"
THUNK = re.compile(r"_(?:save|rest)_(?:gpr|fpr)_(?:1[4-9]|2[0-9]|3[01])\Z")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,239}\Z")


def write_map(functions, path):
    """WiiCompiled's FunctionMap.Parse expects bare hex, not 0x-prefixed hex.
    Prefer exact CodeWarrior thunk names and otherwise safe symbol spelling.
    Every admitted address remains an authoritative seed; aliases collapse.
    """
    names = {}
    for address, _size, name, binding in functions:
        score = (bool(THUNK.fullmatch(name)), bool(IDENT.fullmatch(name)),
                 binding == 1, -len(name), name)
        if address not in names or score > names[address][0]:
            names[address] = (score, name)
    if not names:
        raise ValueError("empty function map")
    with path.open("w", encoding="utf-8", newline="\n") as out:
        for address, (_, name) in sorted(names.items()):
            safe = name if IDENT.fullmatch(name) else "func_%08X" % address
            out.write("%08X %s\n" % (address, safe))
    return set(names)


def prepare(elf, dol, work):
    """Preserve the audited identity/SDA preflight; adapt only its outputs."""
    summary = emit(elf, dol, work)
    addresses = write_map(parse_elf(elf)["functions"], work / "private_function_map.txt")
    if len(addresses) != summary["unique_function_addresses"]:
        raise ValueError("function-map count mismatch")
    (work / "empty-native" / "src").mkdir(parents=True)
    manifest = work / "undercover-wii-generic.yml"
    text = manifest.read_text(encoding="utf-8")
    old = "  native_abi_directories: []\n"
    if text.count(old) != 1:
        raise ValueError("unexpected preflight manifest")
    text = text.replace(old, old +
                        "  native_registration_root: empty-native/src\n"
                        "  native_index: empty-native/native-index.json\n")
    manifest.write_text(text, encoding="utf-8")
    return summary, addresses, manifest


def metadata_counts(path, addresses):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["format"] != "mkw-base-translation-output" or data["formatVersion"] != 2:
        raise ValueError("unexpected metadata version")
    entries = [item["entryPoint"] for item in data["functions"]]
    if not entries or len(entries) != len(set(entries)):
        raise ValueError("empty or duplicate translation entries")
    if any(type(x) is not int or not 0 <= x <= 0xffffffff for x in entries):
        raise ValueError("invalid translation entry")
    quality = data["quality"]
    unsupported = quality["unsupportedInstructionCount"]
    invalid_ssa = quality["invalidSsaFunctionCount"]
    if any(type(n) is not int or n < 0 for n in (unsupported, invalid_ssa)):
        raise ValueError("invalid quality counts")
    actual = set(entries)
    return dict(translated=len(actual), mapped=len(addresses & actual),
                missing=len(addresses - actual), unsupported=unsupported,
                invalid_ssa=invalid_ssa)


def run_stage(name, command, work, env, timeout):
    start = time.monotonic()
    try:
        with (work / (name + ".private.log")).open("wb") as log:
            result = subprocess.run(command, cwd=work, env=env, stdout=log,
                                    stderr=subprocess.STDOUT, timeout=timeout)
        rc = result.returncode
    except subprocess.TimeoutExpired:
        rc = 124
    except OSError:
        rc = 125
    print("UC_WIICOMP_STAGE name=%s rc=%d seconds=%d" %
          (name, rc, time.monotonic() - start), flush=True)
    return rc == 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--upstream", type=Path, required=True)
    p.add_argument("--elf", type=Path, required=True)
    p.add_argument("--dol", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--threads", type=int, default=2)
    a = p.parse_args()
    work = a.work.resolve()
    upstream = a.upstream.resolve()
    stage = "preflight"
    if a.threads < 1 or work.exists():
        print("UC_WIICOMP_FAILED reason=invalid_or_existing_work", flush=True)
        return 1
    try:
        elf, dol = a.elf.read_bytes(), a.dol.read_bytes()
        if hashlib.sha256(elf).hexdigest() != ELF_SHA or hashlib.sha256(dol).hexdigest() != DOL_SHA:
            raise ValueError("unapproved input")
        rev = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"],
                                      stderr=subprocess.DEVNULL, text=True).strip()
        if rev != PIN:
            raise ValueError("unapproved upstream")
        summary, addresses, manifest = prepare(elf, dol, work)
        print("UC_WIICOMP_PREFLIGHT named=%d regions=%d identity=verified" %
              (len(addresses), summary["dol_regions"]), flush=True)
        # Keep child processes free of owner Drive credentials and other
        # unnecessary workflow secrets. PATH and normal toolchain environment
        # are retained; the original staging step is a separate process.
        env = {k: v for k, v in os.environ.items()
               if k not in ("WII_ORIGINAL_DOL_ID", "WII_ORIGINAL_ELF_ID", "GITHUB_TOKEN", "GH_TOKEN")}
        env["RECOMP_UC_WII_DOL"] = str(a.dol.resolve())
        env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
        env["DOTNET_NOLOGO"] = "1"
        proj = upstream / "translator/src/Translator.Cli/Translator.Cli.csproj"
        cli = proj.parent / "bin/Release/net8.0/Translator.Cli.dll"
        generated = work / "build/undercover-wii"
        metadata = generated / "base_translation_output.json"
        native = work / "empty-native/src"
        shards = generated / "build_shards"
        base = ["dotnet", str(cli)]
        common = ["--project", str(manifest)]
        steps = [
            ("translator_build", ["dotnet", "build", str(proj), "-c", "Release"], 1200),
            ("manifest_info", base + ["info"] + common, 120),
            ("translate", base + ["translate-recursive", summary["elf_entry"]] + common +
             ["--threads", str(a.threads), "--output-metadata", str(metadata), "--bounded-ir"], 5400),
        ]
        for stage, cmd, timeout in steps:
            if not run_stage(stage, cmd, work, env, timeout):
                return 1
        stage = "translation_coverage"
        counts = metadata_counts(metadata, addresses)
        print("UC_WIICOMP_COVERAGE " + " ".join("%s=%d" % kv for kv in counts.items()), flush=True)
        if counts["unsupported"] or counts["invalid_ssa"] or counts["missing"]:
            print("UC_WIICOMP_FAILED reason=incomplete_translation", flush=True)
            return 1
        steps = [
            ("data_init", base + ["generate-data-init"] + common, 1200),
            ("build_shards", base + ["emit-build-shards"] + common +
             ["--base-metadata", str(metadata), "--base-functions-dir", str(generated / "functions"),
              "--out", str(shards), "--native-source-dir", str(native)], 1800),
        ]
        for stage, cmd, timeout in steps:
            if not run_stage(stage, cmd, work, env, timeout):
                return 1
        stage = "output_check"
        for path in (generated / "RuntimeConfig.h", generated / "data_sections_init.cpp",
                     shards / "shards.cmake"):
            if not path.is_file() or path.stat().st_size == 0:
                raise ValueError("missing output")
        print("UC_WIICOMP_RESULT translation=passed build_graph=passed native_link=not_attempted boot=not_attempted",
              flush=True)
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        # Never echo exception text: it can contain game symbols or private paths.
        print("UC_WIICOMP_FAILED stage=%s class=%s" % (stage, type(exc).__name__), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
