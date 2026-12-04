#!/usr/bin/env python3
"""Independent WiiKit ELF -> native Windows link experiment.

No WiiCompiled or NWiiRecomp ABI is mixed into generated code. Keep the
work directory, game inputs, native binary and all raw logs private.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

from run_translation import ELF_SHA, DOL_SHA, run_stage
from wii_recomp_preflight import parse_elf, parse_dol, verify_elf_dol

PIN = "a60fb598e1e1482be8e674187b088bc5a81cd4f4"


def parse_report(report, table, expected):
    def one(pattern, value=report):
        matches = re.findall(pattern, value, re.MULTILINE)
        if len(matches) != 1:
            raise ValueError("unexpected WiiKit report")
        return matches[0]

    units = int(one(r"^units\s+(\d+) \(\d+ gaps\)$"))
    entries = int(one(r"^entries\s+(\d+) \(\d+ inside units\)$"))
    instructions = int(one(r"^instructions\s+(\d+)$"))
    resolved, unresolved = map(int, one(r"^switch tables\s+(\d+) resolved, (\d+) unresolved$"))
    bad = int(one(r"^bad targets\s+(\d+)$"))
    hooks, data = map(int, one(r"^hooks\s+(\d+) functions, (\d+) data symbols$"))
    unsupported = one(r"^unsupported\s+(.+)$")
    if unsupported == "none":
        unsupported_count = 0
    else:
        values = ast.literal_eval(unsupported)
        if not isinstance(values, dict) or not values or any(
                type(k) is not str or type(v) is not int or v <= 0 for k, v in values.items()):
            raise ValueError("invalid unsupported-instruction counts")
        unsupported_count = sum(values.values())
    files = int(one(r"^files\s+(\d+)$"))
    addresses = [int(a, 16) for a in re.findall(
        r"^\s*\{0x([0-9A-Fa-f]{8})u,\s+[A-Za-z_][A-Za-z0-9_]*\},\s*$", table, re.MULTILINE)]
    declared = int(one(r"^extern const size_t g_ppc_nfuncs = (\d+);$", table))
    if not units or not instructions or not files or not entries or (
            len(addresses) != entries or declared != entries or
            addresses != sorted(set(addresses))):
        raise ValueError("dispatch table/report mismatch")
    return dict(units=units, entries=entries, instructions=instructions,
                mapped=len(expected & set(addresses)), missing=len(expected - set(addresses)),
                switch_resolved=resolved, switch_unresolved=unresolved, bad_targets=bad,
                hooks=hooks, data_symbols=data, unsupported=unsupported_count, files=files)


def validate_linkcheck(log, expected_count):
    match = re.fullmatch(r"linked (\d+) recompiled functions; first [0-9A-Fa-f]{8}, last [0-9A-Fa-f]{8}",
                         log.strip())
    if not match or int(match[1]) != expected_count:
        raise ValueError("linkcheck count mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--elf", type=Path, required=True)
    parser.add_argument("--dol", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--aems-capture", action="store_true", help="enable optional original bank capture")
    a = parser.parse_args()
    work, upstream = a.work.resolve(), a.upstream.resolve()
    stage = "preflight"
    if work.exists() or a.jobs < 1 or upstream.name != "wiikit":
        print("UC_WIIKIT_FAILED reason=invalid_work_or_upstream", flush=True)
        return 1
    try:
        # Original verified inputs, not a substituted executable or invented FST.
        elf, dol = a.elf.read_bytes(), a.dol.read_bytes()
        if hashlib.sha256(elf).hexdigest() != ELF_SHA or hashlib.sha256(dol).hexdigest() != DOL_SHA:
            raise ValueError("unapproved input")
        rev = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"],
                                      stderr=subprocess.DEVNULL, text=True).strip()
        if rev != PIN:
            raise ValueError("unapproved upstream")
        e, d = parse_elf(elf), parse_dol(dol)
        verify_elf_dol(e, d)
        expected = {f[0] for f in e["functions"]}
        if not expected:
            raise ValueError("empty original symbol inventory")
        expected.add(e["entry"])
        work.mkdir(parents=True)
        generated, build = work / "generated", work / "build"
        env = {k: v for k, v in os.environ.items()
               if k not in ("WII_ORIGINAL_DOL_ID", "WII_ORIGINAL_ELF_ID", "GITHUB_TOKEN", "GH_TOKEN")}
        env["PYTHONPATH"] = str(upstream.parent)
        env["PYTHONNOUSERSITE"] = "1"
        print("UC_WIIKIT_PREFLIGHT named=%d identity=verified" % len(expected), flush=True)
        stage = "wiikit_translate"
        translation = [sys.executable, "-m", "wiikit.recomp", str(a.elf.resolve()),
                       "--out", str(generated), "--no-comments"]
        if a.aems_capture:
            translation += ["--hooks", str(Path(__file__).resolve().with_name("aems_hooks.txt"))]
        if not run_stage(stage, translation, work, env, 2400):
            return 1
        stage = "report"
        counts = parse_report((generated / "report.txt").read_text(encoding="utf-8"),
                              (generated / "table.cpp").read_text(encoding="utf-8"), expected)
        print("UC_WIIKIT_COVERAGE " + " ".join("%s=%d" % kv for kv in counts.items()), flush=True)
        # Even a partial translation may be linkable; label that separately.
        # Nothing in this probe executes original guest instructions.
        stage = "wiikit_configure"
        if not run_stage(stage, ["cmake", "-S", str(generated), "-B", str(build), "-G", "Ninja",
                                 "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_COMPILER=clang++",
                                 "-DWIIKIT_EXTRA=" + str(Path(__file__).resolve().with_name("wiikit_extra.cmake")),
                                 "-DUC_AEMS_CAPTURE=" + ("ON" if a.aems_capture else "OFF")],
                         work, env, 600):
            return 1
        stage = "wiikit_native_build"
        if not run_stage(stage, ["cmake", "--build", str(build), "--target", "linkcheck", "wiiboot",
                                 "--parallel", str(a.jobs)], work, env, 5400):
            return 1
        suffix = ".exe" if os.name == "nt" else ""
        for executable in (build / ("linkcheck" + suffix), build / ("wiiboot" + suffix)):
            if not executable.is_file() or executable.stat().st_size == 0:
                raise ValueError("missing linked executable")
        stage = "wiikit_linkcheck"
        if not run_stage(stage, [str(build / ("linkcheck" + suffix))], work, env, 60):
            return 1
        validate_linkcheck((work / (stage + ".private.log")).read_text(encoding="utf-8"),
                           counts["entries"])
        incomplete = any(counts[k] for k in ("missing", "unsupported", "bad_targets", "switch_unresolved"))
        print("UC_WIIKIT_RESULT native_link=passed translation_gaps=%d boot=not_attempted" %
              int(incomplete), flush=True)
        return 0
    except (OSError, ValueError, SyntaxError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print("UC_WIIKIT_FAILED stage=%s class=%s" % (stage, type(exc).__name__), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
