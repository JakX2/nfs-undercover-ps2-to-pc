#!/usr/bin/env python3
"""Validate an owner-local Wii disc extraction and probe the linked WiiKit runtime."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import struct
import subprocess
import time

DOL_SHA = "16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4"


class DiscValidationError(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise DiscValidationError(reason)


def u32(blob, offset):
    return struct.unpack_from(">I", blob, offset)[0]


def member(root, parts, directory=False):
    p = root.joinpath(*parts)
    require(p.resolve() == p, "symlink_or_redirected_path")
    require(p.is_dir() if directory else p.is_file(), "missing_disc_member")
    return p


def validate_disc(root, dol_sha=DOL_SHA):
    root = root.resolve()
    boot_path = member(root, ("sys", "boot.bin"))
    require(boot_path.stat().st_size == 0x440, "not_wii_boot_header")
    boot = boot_path.read_bytes()
    require(u32(boot, 0x18) == 0x5D1C9EA3, "not_wii_boot_header")
    require(member(root, ("sys", "bi2.bin")).stat().st_size == 0x2000, "bad_bi2_size")
    require(member(root, ("sys", "apploader.img")).stat().st_size >= 0x20, "bad_apploader_size")
    dol = member(root, ("sys", "main.dol"))
    with dol.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == dol_sha, "disc_dol_identity_mismatch")
    f = member(root, ("sys", "fst.bin"))
    require(12 <= f.stat().st_size <= 16 * 1024 * 1024, "bad_fst_size")
    fst = f.read_bytes()
    require(len(fst) == u32(boot, 0x428) * 4 <= u32(boot, 0x42c) * 4, "fst_header_size_mismatch")
    total = u32(fst, 8)
    require(1 <= total <= len(fst) // 12 and fst[0] == 1 and u32(fst, 4) == 0, "bad_fst_root")
    names = fst[total * 12:]
    files_root = member(root, ("files",), directory=True)
    stack = [(total, 0, ())]
    seen = set()
    count = size = 0
    for i in range(1, total):
        while i == stack[-1][0]:
            stack.pop()
        end, parent, parts = stack[-1]
        tag, a, b = struct.unpack_from(">III", fst, i * 12)
        off = tag & 0xFFFFFF
        stop = names.find(b"\0", off)
        require(off < len(names) and stop > off, "bad_fst_name")
        name = names[off:stop].decode("utf-8")
        require(name not in (".", "..") and not re.search(r'[\\/:*?"<>|\x00-\x1f]', name)
                and not name.endswith((".", " ")), "unsafe_fst_name")
        require(not re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", name, re.I), "unsafe_device_name")
        path = parts + (name,)
        key = tuple(x.casefold() for x in path)
        require(key not in seen, "duplicate_fst_path")
        seen.add(key)
        kind = tag >> 24
        if kind == 1:
            require(a == parent and i < b <= end, "bad_fst_directory")
            member(files_root, path, directory=True)
            stack.append((b, i, path))
        else:
            require(kind == 0, "bad_fst_type")
            p = member(files_root, path)
            require(p.stat().st_size == b, "disc_member_size_mismatch")
            count += 1
            size += b
    return {"files": count, "bytes": size, "tmd": int((root / "tmd.bin").is_file()),
            "region": int((root / "disc/region.bin").is_file())}


def counters(log):
    gx = re.findall(r"^gx: (\d+) commands, (\d+) draws \((\d+) vertices\), (\d+) display lists, (\d+) EFB copies \((\d+) frames\),", log, re.M)
    video = re.findall(r"^video: (\d+) frames, (\d+) presents, (\d+) draws,", log, re.M)
    if len(gx) > 1 or len(video) > 1:
        raise ValueError("duplicate_summary")
    result = {"gx_report": int(bool(gx)), "gx_draws": int(gx[0][1]) if gx else 0,
              "guest_frames": int(gx[0][5]) if gx else 0,
              "video_report": int(bool(video)), "presents": int(video[0][1]) if video else 0}
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--disc-root", required=True, type=Path)
    p.add_argument("--exe", type=Path, help="optional owner-local linked wiiboot executable")
    p.add_argument("--work", type=Path, help="new private directory for raw runtime log")
    p.add_argument("--seconds", type=int, default=30)
    p.add_argument("--video", action="store_true", help="enable visible graphics on a desktop")
    a = p.parse_args()
    try:
        c = validate_disc(a.disc_root)
        print("UC_DISC_VERIFIED " + " ".join(f"{k}={v}" for k, v in c.items()), flush=True)
        if a.exe is None:
            return 0
        require(a.work is not None and not a.work.exists() and 1 <= a.seconds <= 300, "invalid_probe_work")
        work = a.work.resolve()
        work.mkdir(parents=True)
        cmd = [str(a.exe.resolve()), str(a.disc_root.resolve()), "--no-audio", "--watch", str(a.seconds), "--quit-after", str(a.seconds)]
        if not a.video:
            cmd.append("--no-video")
        start = time.monotonic()
        log = work / "boot.private.log"
        with log.open("wb") as stream:
            try:
                rc = subprocess.run(cmd, cwd=work, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=a.seconds + 60).returncode
            except subprocess.TimeoutExpired:
                rc = 124
        evidence = counters(log.read_text(encoding="utf-8", errors="replace"))
        print(f"UC_WIIKIT_BOOT_PROBE rc={rc} seconds={int(time.monotonic()-start)} " +
              " ".join(f"{k}={v}" for k, v in evidence.items()) + " frontend=not_verified", flush=True)
        # Timed exit alone is not a boot pass, and GX frames are not visual proof.
        return 0 if rc == 0 and evidence["guest_frames"] > 0 else 1
    except DiscValidationError as exc:
        # Only fixed reason strings from require() can reach this branch.
        print("UC_BOOT_PROBE_FAILED reason=" + str(exc), flush=True)
        return 1
    except (OSError, ValueError, UnicodeError, struct.error) as exc:
        print("UC_BOOT_PROBE_FAILED class=" + type(exc).__name__, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
