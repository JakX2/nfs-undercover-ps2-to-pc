#!/usr/bin/env python3
"""Fail-closed, original-free V77 early-phase and combined-lane CI guards."""
import re
import subprocess
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
RUNNER=HERE/"run_v77_continuous_ipc_ack.sh"
CHECK=HERE/"boot_progress.py"
CONT=HERE.parents[1]/".github/workflows/wii-continuous-startup.yml"
FOCUSED=HERE.parents[1]/".github/workflows/wii-v77-fast-check.yml"
ABORT=re.compile(r"^V77_RUNNER_ABORT phase=(0[0-9]|1[0-4])$")

class V77Preflight(unittest.TestCase):
    def test_bounded_phases_and_cleanup(self):
        source=RUNNER.read_text(encoding="utf-8")
        self.assertIn("trap cleanup_v77 EXIT",source)
        self.assertIn("if (( status != 0 )); then",source)
        self.assertIn("rm -rf -- \"$work\"",source)
        for stage in range(1,15):
            self.assertEqual(source.count(f"phase={stage}\n"),1)
        self.assertEqual(source.count("phase=0\n"),1)
        self.assertEqual(subprocess.run(["bash","-n",str(RUNNER)],
                                        capture_output=True).returncode,0)
        for n in range(15):
            self.assertIsNotNone(ABORT.fullmatch(f"V77_RUNNER_ABORT phase={n:02d}"))
        for bad in ("V77_RUNNER_ABORT phase=-1",
                    "V77_RUNNER_ABORT phase=15",
                    "V77_RUNNER_ABORT phase=00 owner=/tmp/private",
                    "V77_RUNNER_ABORT phase=abc"):
            self.assertIsNone(ABORT.fullmatch(bad))

    def test_public_diagnostic_is_allowlisted(self):
        source=CHECK.read_text(encoding="utf-8")
        self.assertIn('if prefix == "V77":',source)
        self.assertIn('candidate.fullmatch(line)',source)
        self.assertIn('BOOT_DIAGNOSTIC preflight=V77.',source)
        self.assertIn('candidate = re.compile(r"^V77_RUNNER_ABORT phase=(0[0-9]|1[0-4])$")',source)
        workflow=CONT.read_text(encoding="utf-8")
        self.assertIn("BOOT_DIAGNOSTIC preflight=V77\\.",workflow)
        self.assertIn('"$RUNNER_TEMP/v77-private.log"',workflow)

    def test_focused_shared_source_execution_and_scrub(self):
        workflow=FOCUSED.read_text(encoding="utf-8")
        start=workflow.index("      - name: Verify native V76 then V77 on one reused NWii source tree")
        end=workflow.index("      - name: Remove private originals and generated code")
        block=workflow[start:end]
        for marker in ('run_v76_continuous_irq_dispatch.sh',
                       'run_v77_continuous_ipc_ack.sh',
                       'V77_RUNNER_ABORT phase=',
                       'BOOT_PROGRESS entry=0x8000403C pc=0x80519318 stage=76',
                       'BOOT_PROGRESS entry=0x8000403C pc=0x80529434 stage=77'):
            self.assertIn(marker,block)
        self.assertLess(block.index('run_v76_continuous_irq_dispatch.sh'),
                        block.index('run_v77_continuous_ipc_ack.sh'))
        self.assertIn('"$RUNNER_TEMP/v76-reuse.log"',workflow[end:])
        self.assertIn('"$RUNNER_TEMP/v77-reuse.log"',workflow[end:])
        self.assertNotIn("cat \"$RUNNER_TEMP",block)

if __name__=="__main__":
    unittest.main()
