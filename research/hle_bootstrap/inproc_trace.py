#!/usr/bin/env python3
"""Summarize the in-process tracer's stdout rows (call_trace.h).

Public output is one line of counts and a stop kind. Guest addresses appear only
in the optional private report, which is refused inside a git checkout.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

MAX_LOG = 8 * 1024 * 1024
TOTALS = re.compile(r"^NATIVE_TRACE_TOTALS ((?:[a-z_]+=\d+ ?)+)$")
DETAIL = re.compile(r"^NATIVE_TRACE_STOP_DETAIL kind=([a-z_]+) code=(-?\d+) site=(\S+)$")
EVENT = re.compile(r"^NATIVE_TRACE_EVENT part=(head|first_seen|tail) seq=\d+ pc=0x[0-9a-f]{8} lr=0x[0-9a-f]{8}$")
KINDS = {"deliberate_exit", "unknown_dispatch", "crash", "process_exit", "running", "stalled"}
FIELDS = ("entries", "distinct", "hle_distinct", "nonnormal_leaves", "resumes",
          "unknown_dispatch", "coalesced", "ring_wrapped", "table_overflow", "foreign")


def parse(data):
    if len(data) > MAX_LOG:
        raise ValueError("log_too_large")
    totals, detail, events = None, None, []
    for raw in data.decode("utf-8", "replace").splitlines():
        m = TOTALS.match(raw)
        if m:
            totals = dict(kv.split("=") for kv in m.group(1).split())
            continue
        m = DETAIL.match(raw)
        if m:
            detail = (m.group(1), int(m.group(2)), m.group(3))
            continue
        if EVENT.match(raw):
            events.append(raw)
    if totals is None or detail is None or detail[0] not in KINDS:
        raise ValueError("no_trace_rows")
    return totals, detail, events


def public_line(totals, detail, exit_code=None):
    kind = detail[0]
    f = " ".join("%s=%d" % (k, int(totals.get(k, 0))) for k in FIELDS)
    # site is a source location of the harness/runtime, never a guest address
    site = " site=%s" % detail[2] if kind == "deliberate_exit" else ""
    return "NATIVE_INPROC_TRACE status=ok %s stop=%s%s boot_verified=0" % (f, kind, site)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--private-report")
    a = ap.parse_args(argv)
    try:
        totals, detail, events = parse(Path(a.log).read_bytes())
    except (ValueError, OSError) as e:
        print("NATIVE_INPROC_TRACE status=fail reason=%s boot_verified=0" % e)
        return 1
    if a.private_report:
        out = Path(a.private_report).resolve()
        top = subprocess.run(["git", "-C", str(out.parent), "rev-parse", "--show-toplevel"],
                             capture_output=True)
        if top.returncode == 0:
            print("NATIVE_INPROC_TRACE status=fail reason=private_report_in_checkout boot_verified=0")
            return 2
        out.write_text("# PRIVATE OWNER-ONLY. Do not publish or commit.\n"
                       + public_line(totals, detail) + "\n" + "\n".join(events) + "\n")
    print(public_line(totals, detail))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
