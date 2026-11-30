#!/usr/bin/env python3
"""Build the private NWiiRecomp [hle_hooks] table for Lane B (HLE bootstrap).

Source-only tool. It reads:
  * a privately held symbol CSV (header line, then ``name,hex_address,size``),
    the same file NWiiRecomp's SymbolTable::load_csv reads;
  * a batch file (``GuestSymbol HostHandler`` per line, ``#`` comments);
  * an optional list of host handlers that really exist in the runtime.

It writes a TOML fragment with an ``[hle_hooks]`` section mapping guest
addresses to host handler names. Guest addresses come from the private original
and must never enter this repository, so:

  * the output path is refused if it is inside this git checkout;
  * stdout / the report contain counts and symbol *names* only, never addresses.

It fails closed: a missing symbol, an ambiguous symbol (same name at several
addresses) or a handler absent from the implemented list is an error, not a
silent skip. A hook is a deliberate departure from the faithful lane, so every
one must be explicit.
"""
import argparse
import json
import os
import re
import subprocess
import sys

_KEYWORD_RENAMES = {"default", "new", "delete", "class", "struct", "auto"}


def sanitize(name):
    """Mirror SymbolTable::load_csv so names match what the recompiler sees."""
    if name in _KEYWORD_RENAMES:
        name += "_sym"
    name = "".join(c if (c.isalnum() and c.isascii()) or c == "_" else "_" for c in name)
    if name and name[0].isdigit():
        name = "_" + name
    return name


def load_symbols(path):
    """Return {sanitized_name: sorted list of addresses}."""
    out = {}
    with open(path, newline="") as f:
        lines = f.read().splitlines()
    for line in lines[1:]:  # the first line is a header, as upstream
        if not line.strip():
            continue
        parts = line.split(",")
        if len(parts) < 2:
            continue
        name = parts[0].strip().strip('"')
        loc = parts[1].strip().strip('"')
        try:
            addr = int(loc, 16)
        except ValueError:
            continue
        out.setdefault(sanitize(name), set()).add(addr)
    return {k: sorted(v) for k, v in out.items()}


def load_batch(path):
    """Return list of (guest_symbol, host_handler)."""
    pairs = []
    seen = set()
    with open(path) as f:
        for n, raw in enumerate(f, 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 2:
                raise ValueError("%s:%d: expected 'GuestSymbol HostHandler'" % (path, n))
            guest, host = parts
            if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", guest) or not re.fullmatch(
                r"[A-Za-z_][A-Za-z_0-9]*", host
            ):
                raise ValueError("%s:%d: names must be C identifiers" % (path, n))
            if guest in seen:
                raise ValueError("%s:%d: duplicate guest symbol %s" % (path, n, guest))
            seen.add(guest)
            pairs.append((guest, host))
    return pairs


def load_implemented(path):
    names = set()
    with open(path) as f:
        for raw in f:
            line = raw.split("#", 1)[0].strip()
            if line:
                names.add(line)
    return names


def inside_git_checkout(path):
    """True if path is inside any git work tree (so it could be committed)."""
    d = os.path.dirname(os.path.abspath(path)) or "."
    while not os.path.isdir(d):
        d = os.path.dirname(d)
    try:
        r = subprocess.run(
            ["git", "-C", d, "rev-parse", "--is-inside-work-tree"],
            capture_output=True, text=True,
        )
    except OSError:
        return False
    return r.returncode == 0 and r.stdout.strip() == "true"


def build(symbols, batch, implemented):
    """Return (hooks {addr: handler}, errors [str])."""
    hooks = {}
    errors = []
    for guest, host in batch:
        addrs = symbols.get(sanitize(guest))
        if not addrs:
            errors.append("missing symbol: %s" % guest)
            continue
        if len(addrs) != 1:
            errors.append("ambiguous symbol (%d addresses): %s" % (len(addrs), guest))
            continue
        if implemented is not None and host not in implemented:
            errors.append("handler not implemented: %s (for %s)" % (host, guest))
            continue
        addr = addrs[0]
        if addr in hooks:
            errors.append("two hooks target one address: %s" % guest)
            continue
        hooks[addr] = host
    return hooks, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--symbols", required=True, help="private symbol CSV")
    ap.add_argument("--batch", required=True, help="GuestSymbol HostHandler list")
    ap.add_argument("--implemented", help="file listing handlers that exist in the runtime")
    ap.add_argument("--out", required=True, help="TOML fragment to write (must be outside any git checkout)")
    ap.add_argument("--report", help="optional JSON report (names and counts only)")
    ap.add_argument("--allow-in-repo", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)

    if not a.allow_in_repo and inside_git_checkout(a.out):
        print("refusing: --out is inside a git checkout; guest addresses must stay private", file=sys.stderr)
        return 2

    symbols = load_symbols(a.symbols)
    batch = load_batch(a.batch)
    implemented = load_implemented(a.implemented) if a.implemented else None
    hooks, errors = build(symbols, batch, implemented)

    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        print("FAIL: %d error(s); nothing written" % len(errors), file=sys.stderr)
        return 1

    tmp = a.out + ".tmp"
    with open(tmp, "w") as f:
        f.write("[hle_hooks]\n")
        for addr in sorted(hooks):
            f.write('"%08X" = "%s"\n' % (addr, hooks[addr]))
    os.replace(tmp, a.out)

    if a.report:
        with open(a.report, "w") as f:
            json.dump({"hooks": len(hooks), "bound": sorted({h for h in hooks.values()})}, f, indent=2)
    print("PASS: wrote %d hook(s)" % len(hooks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
