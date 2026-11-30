#!/usr/bin/env python3
"""Install the in-process call tracer into a pinned NWiiRecomp tree.

  apply_call_trace.py <nwii_root>             patch recompiler.cpp + install call_trace.h
  apply_call_trace.py --rewrite-exits <dir>   std::_Exit(N) -> NWII_TRACE_EXIT(N) in generated sources

Both steps are default-off at compile time (call_trace.h turns every macro into
a no-op unless NWII_CALL_TRACE is defined), exact-match, idempotent and fail
closed: if an anchor is missing or duplicated the tree is left untouched. No
guest address is embedded. Written in the style of the repo's apply_*.py patches.
"""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECOMPILER = Path("nWiiRecomp/src/recompiler.cpp")
HEADER_DST = Path("nWiiRuntime/include/runtime/call_trace.h")


class SeamError(Exception):
    pass


def _addr(expr):  # C++ that prints a hex address into the emitted code
    return ('<< std::hex << std::uppercase << %s << std::dec' % expr)


# (old, new, expected occurrences). `new` always contains `old` or replaces it
# one-for-one, so a patched file is recognised by `new` alone.
EDITS = [
    # 1. every generated shard sees the tracer macros (no-ops when disabled)
    ('    out << "#include <cstdlib>\\n\\n";\n',
     '    out << "#include <cstdlib>\\n";\n'
     '    out << "#include \\"runtime/call_trace.h\\"\\n\\n";\n', 1),
    # 2. config-hook (Lane B) wrapper
    ('    out << "    " << hook->second << "(ctx);\\n";\n',
     '    out << "    NWII_TRACE_SCOPE(0x" ' + _addr('func.start_address') + ' << ", ctx, 1);\\n";\n'
     '    out << "    " << hook->second << "(ctx);\\n";\n', 1),
    # 3. ordinary translated function entry/leave
    ('  out << "    if (nwii::runtime::g_trace_calls && ctx.pc == 0x" << std::hex\n',
     '  out << "    NWII_TRACE_SCOPE(0x" ' + _addr('func.start_address') + ' << ", ctx, 0);\\n";\n'
     '  out << "    if (nwii::runtime::g_trace_calls && ctx.pc == 0x" << std::hex\n', 1),
    # 4a. name-wrapper around a differently named HLE handler
    ('          out << "    " << target << "(ctx);\\n";\n',
     '          out << "    NWII_TRACE_SCOPE(0x" ' + _addr('func.start_address') + ' << ", ctx, 1);\\n";\n'
     '          out << "    " << target << "(ctx);\\n";\n', 1),
    # 4b. dispatcher case that calls an HLE handler directly
    ('              << start_addr << std::dec << ": " << hle_target\n'
     '              << "(ctx); ctx.pc = ctx.lr; break;\\n";\n',
     '              << start_addr << std::dec << ": { NWII_TRACE_SCOPE(0x" ' + _addr('start_addr') + '\n'
     '              << ", ctx, 1); " << hle_target\n'
     '              << "(ctx); ctx.pc = ctx.lr; break; }\\n";\n', 2),
    # 5. mid-function resume (guest thread switch)
    ('    out << "        switch (ctx.pc) {\\n";\n',
     '    out << "        NWII_TRACE_RESUME(0x" ' + _addr('func.start_address') + ' << ", ctx);\\n";\n'
     '    out << "        switch (ctx.pc) {\\n";\n', 1),
    # 6a/6b. unknown dispatch target (both dispatcher variants)
    ('    out << "            default: {\\n";\n    out << "                bool found = false;\\n";\n',
     '    out << "            default: {\\n";\n    out << "                NWII_TRACE_UNKNOWN(target, ctx);\\n";\n'
     '    out << "                bool found = false;\\n";\n', 1),
    ('    out << "            default: {\\n";\n    out << "                std::cerr << \\"UNKNOWN DISPATCH TO 0x\\" << "\n',
     '    out << "            default: {\\n";\n    out << "                NWII_TRACE_UNKNOWN(target, ctx);\\n";\n'
     '    out << "                std::cerr << \\"UNKNOWN DISPATCH TO 0x\\" << "\n', 1),
    # 6c. the only fatal unknown-dispatch exit
    ('    out << "                if (!found) std::exit(1);\\n";\n',
     '    out << "                if (!found) NWII_TRACE_FATAL_UNKNOWN(target, 1);\\n";\n', 1),
]


def patch_source(src):
    if all(src.count(new) == n for _, new, n in EDITS):
        return src  # already installed
    out = src
    for old, new, n in EDITS:
        if out.count(old) != n or new in out:
            raise SeamError("source_seam")
        out = out.replace(old, new)
    return out


def apply(root):
    root = Path(root)
    rec = root / RECOMPILER
    rec.write_text(patch_source(rec.read_text(encoding="utf-8")), encoding="utf-8")
    dst = root / HEADER_DST
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "call_trace.h", dst)


_EXIT = re.compile(r"std::_Exit\((\d+)\)")
_INCLUDE = '#include "runtime/call_trace.h"'
_SUFFIXES = {".h", ".hpp", ".cpp", ".cc"}


def rewrite_text(text):
    new, n = _EXIT.subn(r"NWII_TRACE_EXIT(\1)", text)
    if n and _INCLUDE not in new:
        lines = new.split("\n")
        for i, line in enumerate(lines):
            if line.startswith("#include"):
                lines.insert(i + 1, _INCLUDE)
                break
        else:
            lines.insert(0, _INCLUDE)
        new = "\n".join(lines)
    return new, n


def rewrite_exits(directory):
    """Returns (files_changed, exits_rewritten, exits_left_unrewritten)."""
    files = rewritten = left = 0
    for p in sorted(Path(directory).rglob("*")):
        if p.suffix not in _SUFFIXES or p.name == "call_trace.h" or not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="strict")
        if "std::_Exit(" not in text:
            continue
        new, n = rewrite_text(text)
        left += new.count("std::_Exit(")
        if n:
            p.write_text(new, encoding="utf-8")
            files += 1
            rewritten += n
    return files, rewritten, left


def main(argv):
    try:
        if len(argv) == 3 and argv[1] == "--rewrite-exits":
            f, r, left = rewrite_exits(argv[2])
            print("PASS: call-trace exit rewrite files=%d rewritten=%d left=%d" % (f, r, left))
        elif len(argv) == 2 and not argv[1].startswith("-"):
            apply(argv[1])
            print("PASS: call-trace patch installed")
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except SeamError as e:
        print("FAIL: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
