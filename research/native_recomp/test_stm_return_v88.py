#!/usr/bin/env python3
"""V88 original-free active-thread IRQ derivation and runner guard."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from derive_v87_stm_event_harness import derive as previous
from derive_v88_stm_return_harness import EDITS, derive
from derive_v88_stm_return_runner import derive as runner
HERE=Path(__file__).resolve().parent
class StmReturnTest(unittest.TestCase):
    def test_harness(self):
        base=(HERE/"test_start_to_ipc_ack_v77.cpp").read_text()
        prior=previous(base)
        s=derive(base)
        self.assertEqual(s,derive(base))
        for anchor,_ in EDITS:
            self.assertEqual(prior.count(anchor),1)
        for marker in ("V88_ACTIVE_VECTOR","V88_ACTIVE_ACK","V88_ACTIVE_RFI","V88_STM_RETURN","V88_TRIAL_PASS","POST_OWNER=0x80520968u"):
            self.assertEqual(s.count(marker),1)
        for marker in ("V87_DEFERRED","V86_ASYNC_SUBMIT","V85_STM_OPENS","V82_RESUME_STATE","unexpected micro interpreter fallback",
                       "ctx.gpr[4]==THREAD","ctx.srr0==async88_resume"):
            self.assertIn(marker,s)
        self.assertEqual(s.count("ipc70_bus.reset()"),prior.count("ipc70_bus.reset()"))
        self.assertEqual(s.count("ctx.mmu.write"),prior.count("ctx.mmu.write"))
    def test_runner(self):
        s=runner((HERE/"run_v79_continuous_reply_entry.sh").read_text())
        self.assertIn("BOOT_PROGRESS entry=0x8000403C pc=0x80520968 stage=88",s)
        self.assertIn("V88_STM_RETURN",s)
        self.assertIn("restore_stm_ioctl_v86.py",s)
    def test_runner_bash_syntax(self):
        # Structural regression always runs; Bash syntax requires Bash.
        bash=shutil.which("bash")
        if bash is None:
            self.skipTest("Bash unavailable; runner geometry checked separately")
        s=runner((HERE/"run_v79_continuous_reply_entry.sh").read_text())
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"run.sh";p.write_text(s)
            subprocess.run([bash,"-n",str(p)],check=True)
    def test_owner_workflow_shared_v87_v88_predecessor_reentry(self):
        wf=(HERE.parent.parent/".github/workflows/wii-v88-stm-return.yml").read_text()
        a=wf.index("- name: Verify original V87 then V88 on one reused NWii source tree")
        b=wf.index("- name: Remove private originals and generated code",a)
        step=wf[a:b]
        self.assertLess(step.index("run_v87_continuous_stm_event.sh"),
                        step.index("run_v88_continuous_stm_return.sh"))
        for stage,pc in ((87,"0x805265D4"),(88,"0x80520968")):
            self.assertIn(f"BOOT_PROGRESS entry=0x8000403C pc={pc} stage={stage}",step)
            self.assertIn(f"v{stage}-shared.log",step)
            self.assertIn(f"^V{stage}_STAGE ",step)
            self.assertIn("owner details withheld",step)
            self.assertIn(f'"$RUNNER_TEMP/v{stage}-shared.log"',wf[b:])
        self.assertIn("set -euo pipefail",step)
        self.assertEqual(step.count("native_test_passed)$'"),2)
        self.assertEqual(wf.count("- name: Remove private originals and generated code"),1)
        self.assertEqual(wf.count("        if: always()"),1)
        self.assertNotIn("native_test_passed)        if: always()",step)
if __name__=="__main__":
    unittest.main()
