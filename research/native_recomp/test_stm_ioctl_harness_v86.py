#!/usr/bin/env python3
"""V86 original-free derivation and owner runner syntax regression."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from derive_v85_both_stm_opens_harness import derive as previous
from derive_v86_stm_ioctl_harness import EDITS, derive
from derive_v86_stm_ioctl_runner import derive as runner
HERE=Path(__file__).resolve().parent
class AsyncSubmitTest(unittest.TestCase):
    def test_harness(self):
        base=(HERE/"test_start_to_ipc_ack_v77.cpp").read_text()
        prior=previous(base)
        s=derive(base)
        self.assertEqual(s,derive(base))
        for anchor,_ in EDITS:
            self.assertEqual(prior.count(anchor),1)
        for marker in ("V86_ASYNC_ENTRY","V86_ASYNC_SUBMIT","V86_TRIAL_PASS","POST_OWNER=0x805195ecu"):
            self.assertEqual(s.count(marker),1)
        for marker in ("V85_STM_OPENS","V84_SECOND_ACK","V82_RESUME_STATE","unexpected micro interpreter fallback",
                       "ctx.lr==0x8051a2bcu","I::EventHook"):
            self.assertIn(marker,s)
        self.assertEqual(s.count("ipc70_bus.reset()"),prior.count("ipc70_bus.reset()"))
        self.assertEqual(s.count("ctx.mmu.write"),prior.count("ctx.mmu.write"))
    def test_runner(self):
        s=runner((HERE/"run_v79_continuous_reply_entry.sh").read_text())
        self.assertIn("BOOT_PROGRESS entry=0x8000403C pc=0x805195EC stage=86",s)
        self.assertIn("V86_ASYNC_SUBMIT",s)
        self.assertIn("V85_STM_OPENS",s)
        self.assertIn("derive_v86_stm_ioctl_generator.py",s)
        self.assertLess(s.index("test_v77_continuous_ipc_ack_geometry.py"),s.index("restore_stm_ioctl_v86.py"))
    def test_runner_bash_syntax(self):
        # The portable geometry contract runs regardless of host shell.
        # On Linux CI a real Bash invocation must still check shell syntax.
        bash=shutil.which("bash")
        if bash is None:
            self.skipTest("Bash unavailable; runner geometry checked separately")
        s=runner((HERE/"run_v79_continuous_reply_entry.sh").read_text())
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"run.sh";p.write_text(s)
            subprocess.run([bash,"-n",str(p)],check=True)
    def test_owner_workflow_shared_v85_v86_predecessor_reentry(self):
        wf=(HERE.parent.parent/'.github/workflows/wii-v86-stm-ioctl.yml').read_text()
        a=wf.index('- name: Verify original V85 then V86 on one reused NWii source tree')
        b=wf.index('- name: Remove private originals and generated code',a)
        step=wf[a:b]
        self.assertLess(step.index('run_v85_continuous_both_stm_opens.sh'),
                        step.index('run_v86_continuous_stm_ioctl.sh'))
        for stage,pc in ((85,'0x805265AC'),(86,'0x805195EC')):
            self.assertIn(f'BOOT_PROGRESS entry=0x8000403C pc={pc} stage={stage}',step)
            self.assertIn(f'v{stage}-shared.log',step)
            self.assertIn(f'^V{stage}_STAGE ',step)
            self.assertIn('owner details withheld',step)
            self.assertIn(f'"$RUNNER_TEMP/v{stage}-shared.log"',wf[b:])
        self.assertIn('set -euo pipefail',step)
        # Prevent source surgery from accidentally substituting shell
        # regex end-anchors into workflow YAML (which suppresses all jobs).
        self.assertEqual(wf.count('- name: Remove private originals and generated code'),1)
        self.assertEqual(wf.count('        if: always()'),1)
        self.assertEqual(step.count("native_test_passed)$'"),2)
        self.assertNotIn('native_test_passed)        if: always()',step)
        self.assertIn('> "$RUNNER_TEMP/v85-shared.log" 2>&1',step)
        self.assertIn('> "$RUNNER_TEMP/v86-shared.log" 2>&1',step)
if __name__=="__main__":
    unittest.main()
