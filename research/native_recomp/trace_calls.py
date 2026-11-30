#!/usr/bin/env python3
"""Bounded, owner-private call-trace audit for NWiiRecomp's existing [CALL] log.

Does not alter execution, claim a return/boot, or emit guest PCs and symbols to
public CI. Raw names and addresses are written only to an explicitly selected
private report. NWiiRecomp traces ordinary translated function *entry* only;
HLE overrides, mid-function resumes, and precise returns need later instrumentation.
"""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
import os
from pathlib import Path
import re
import sys

MAX_LOG = 8 * 1024 * 1024
MAX_SYMBOLS = 100_000
MAX_UNIQUE = 4_096
MAX_FIRST_SEEN = 128
HEAD = 24
TAIL = 24
# Exact pinned NWiiRecomp trace_call() row, not arbitrary guest/debug text.
CALL = re.compile(rb'\[CALL\] 0x([0-9a-fA-F]{1,8}) lr=0x([0-9a-fA-F]{1,8}) r3=0x[0-9a-fA-F]{1,8} r4=0x[0-9a-fA-F]{1,8} r5=0x[0-9a-fA-F]{1,8} r6=0x[0-9a-fA-F]{1,8} r7=0x[0-9a-fA-F]{1,8} r13=0x[0-9a-fA-F]{1,8} r1=0x[0-9a-fA-F]{1,8}')
STOP = b'NATIVE_TRACE_STOP kind=deliberate_exit'
ALARM = b'V1048_THIRD_ALARM_RETURN '
EVENT = re.compile(rb'^V[0-9]{1,5}_[A-Z0-9_]{1,70}(?:\s|$)')
NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]{0,100}$')


@dataclass(frozen=True)
class Entry:
    pc: int
    lr: int
    name: str


@dataclass(frozen=True)
class Trace:
    total: int
    mapped: int
    distinct: int
    unique_overflow: bool
    first: tuple[Entry, ...]
    first_seen: tuple[Entry, ...]
    tail: tuple[Entry, ...]
    termination: str
    last_observer: str
    main_observed: bool
    after_alarm_entries: int

    def public_line(self) -> str:
        # Never disclose original symbol names, registers, addresses or paths.
        return (f'NATIVE_CALL_TRACE status=ok entries={self.total} '
                f'distinct_sample={self.distinct} unique_capped={int(self.unique_overflow)} '
                f'mapped_entries={self.mapped} main_name_seen={int(self.main_observed)} '
                f'after_alarm_entries={self.after_alarm_entries} '
                f'stop={self.termination} boot_verified=0')

    def private_report(self) -> str:
        def line(e: Entry) -> str:
            return f'pc=0x{e.pc:08X} lr=0x{e.lr:08X} symbol={e.name}'
        return ('# PRIVATE OWNER-ONLY. Do not publish, upload, or commit.\n'
                + self.public_line() + '\n'
                + 'last_observer=' + self.last_observer + '\n'
                + 'first_seen:\n' + ''.join(line(e) + '\n' for e in self.first_seen)
                + 'head:\n' + ''.join(line(e) + '\n' for e in self.first)
                + 'tail:\n' + ''.join(line(e) + '\n' for e in self.tail)
                + 'NOTE: entries are not proof of function returns; HLE hooks and '
                  'mid-function resumes are not necessarily traced.\n')


def call_entry(row: bytes) -> tuple[int, int] | None:
    """Parse only canonical translated-function entries from pinned NWiiRecomp."""
    match = CALL.fullmatch(row.removesuffix(b'\r'))
    if match is None:
        return None
    pc, lr = (int(value, 16) for value in match.groups())
    if not (0x80000000 <= pc < 0x94000000) or pc % 4:
        return None
    return pc, lr


def audit_view(raw: bytes) -> bytes:
    """Exclude only canonical runtime trace rows from exact execution auditors.

    The private raw file remains unchanged for diagnostics. Unknown or
    malformed rows are retained so original-game auditors still fail closed.
    """
    if type(raw) is not bytes or len(raw) > MAX_LOG:
        raise ValueError('audit_view_input')
    rows = raw.split(b'\n')
    # Preserve any call entries after the last non-trace log row. An observer
    # success marker is a bounded terminal: execution that continues after
    # it cannot be silently removed from exact-sequence validation.
    last_nontrace = -1
    for i in range(len(rows) - 1, -1, -1):
        if rows[i].removesuffix(b'\r') and call_entry(rows[i]) is None:
            last_nontrace = i
            break
    return b'\n'.join(row for i, row in enumerate(rows)
                      if i > last_nontrace or call_entry(row) is None)


def load_symbols(csv_source: str) -> dict[int, str]:
    if type(csv_source) is not str or len(csv_source) > 16 * 1024 * 1024:
        raise ValueError('symbols_input')
    rows = csv_source.splitlines()
    if not rows or rows[0].strip().lower() != 'name,location,size' or len(rows) > MAX_SYMBOLS + 1:
        raise ValueError('symbols_header')
    out: dict[int, str] = {}
    for row in rows[1:]:
        if not row.strip():
            continue
        fields = row.split(',')
        if len(fields) != 3:
            raise ValueError('symbols_row')
        name, loc, size = (f.strip() for f in fields)
        if not NAME.fullmatch(name) or not re.fullmatch(r'(?:0x)?[0-9A-Fa-f]{1,8}', loc):
            raise ValueError('symbols_identity')
        pc = int(loc, 16)
        if not (0x80000000 <= pc < 0x94000000) or pc % 4:
            raise ValueError('symbols_pc')
        if not size.isdecimal() or not (0 < int(size) <= 64 * 1024 * 1024):
            raise ValueError('symbols_size')
        if pc in out and out[pc] != name:
            # Never silently choose an arbitrary label for duplicate addresses.
            out[pc] = 'ambiguous'
        else:
            out[pc] = name
    if not out:
        raise ValueError('symbols_empty')
    return out


def analyze(raw: bytes, csv_source: str, rc: int, timed_out: bool = False) -> Trace:
    if (type(raw) is not bytes or len(raw) > MAX_LOG or type(rc) is not int
            or type(timed_out) is not bool):
        raise ValueError('trace_input')
    names = load_symbols(csv_source)
    first: list[Entry] = []
    first_seen: list[Entry] = []
    tail: deque[Entry] = deque(maxlen=TAIL)
    unique: set[int] = set()
    total = mapped = after_alarm_entries = 0
    overflow = main_seen = deliberate = alarm_seen = False
    last_observer = 'none'
    for row in raw.splitlines():
        entry_pc = call_entry(row)
        if entry_pc is not None:
            pc, lr = entry_pc
            name = names.get(pc, 'unmapped')
            total += 1
            if alarm_seen:
                after_alarm_entries += 1
            mapped += int(name not in ('unmapped', 'ambiguous'))
            main_seen |= name == 'main'
            if pc not in unique:
                if len(unique) < MAX_UNIQUE:
                    unique.add(pc)
                    if len(first_seen) < MAX_FIRST_SEEN:
                        first_seen.append(Entry(pc, lr, name))
                else:
                    overflow = True
            entry = Entry(pc, lr, name)
            if len(first) < HEAD:
                first.append(entry)
            tail.append(entry)
        elif row.startswith(ALARM):
            alarm_seen = True
            if EVENT.match(row):
                last_observer = row.split(b' ', 1)[0].decode('ascii')
        elif row == STOP:
            deliberate = True
        elif EVENT.match(row):
            # The marker label is safe in the private file, but cannot prove
            # a normal return or a faithful boot.
            last_observer = row.split(b' ', 1)[0].decode('ascii')
    if timed_out:
        termination = 'timeout'
    elif rc < 0 or rc >= 0xC0000000:
        termination = 'exception'
    elif rc != 0:
        termination = 'nonzero_exit'
    elif deliberate:
        termination = 'deliberate_exit'
    else:
        termination = 'zero_ambiguous'
    return Trace(total, mapped, len(unique), overflow, tuple(first), tuple(first_seen), tuple(tail),
                 termination, last_observer, main_seen, after_alarm_entries)


def private_output(path: Path, text: str) -> None:
    # Never stage owner addresses inside a git worktree. Refuse symlink targets.
    if path.exists() or path.is_symlink():
        raise ValueError('private_target_exists')
    current = path.parent.resolve()
    while True:
        if (current / '.git').exists():
            raise ValueError('private_target_checkout')
        if current == current.parent:
            break
        current = current.parent
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as output:
        output.write(text)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--log', required=True, type=Path)
    ap.add_argument('--symbols', required=True, type=Path)
    ap.add_argument('--exit-code', required=True, type=int)
    ap.add_argument('--timed-out', action='store_true')
    ap.add_argument('--private-report', type=Path)
    a = ap.parse_args(argv)
    try:
        if a.log.stat().st_size > MAX_LOG or a.symbols.stat().st_size > 16 * 1024 * 1024:
            raise ValueError('size')
        report = analyze(a.log.read_bytes(), a.symbols.read_text(encoding='utf-8'),
                         a.exit_code, a.timed_out)
        if a.private_report:
            private_output(a.private_report, report.private_report())
    except (OSError, ValueError, UnicodeError):
        print('NATIVE_CALL_TRACE status=invalid boot_verified=0')
        return 1
    print(report.public_line())
    return 0


if __name__ == '__main__':
    sys.exit(main())
