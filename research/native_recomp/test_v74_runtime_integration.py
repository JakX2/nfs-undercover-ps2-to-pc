#!/usr/bin/env python3
"""Source-only guard: sequential V74 must use the dedicated native IRQ prerequisites.

No owner binaries, disassembly, or game-derived code are loaded by this test.
"""
from pathlib import Path
import unittest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/wii-continuous-startup.yml"
PREP = "      - name: Prepare original-free IRQ SPRG and mtmsr resume semantics (V74)"
PREVIOUS = "      - name: Verify owner-original Wii IPC sleep-queue / thread select entry (V73)"
NEXT = "      - name: Verify owner-original Wii external IRQ vector entry (V74)"
SHELL = (
    "          set -euo pipefail",
    '          python3 research/native_recomp/apply_exception_sprg.py "$RUNNER_TEMP/nwii"',
    '          python3 research/native_recomp/apply_mtmsr_resume_v74.py "$RUNNER_TEMP/nwii"',
    "          python3 research/native_recomp/test_mtmsr_resume_patch_v74.py",
)

def validate(text: str) -> None:
    if type(text) is not str:
        raise ValueError("workflow content")
    for marker in (PREVIOUS, PREP, NEXT):
        if text.count(marker) != 1:
            raise ValueError("missing or duplicate V74 checkpoint step")
    start = text.index(PREP)
    end = text.index(NEXT)
    if not text.index(PREVIOUS) < start < end:
        raise ValueError("V74 runtime setup must follow V73 and precede V74")
    block = text[start:end]
    if not block.startswith(PREP + "\n        run: |\n"):
        raise ValueError("V74 runtime setup must be an executable shell step")
    instructions = block.splitlines()[2:]
    if instructions != list(SHELL):
        raise ValueError("missing, reordered, or additional V74 patch operation")
    if "bash -n research/native_recomp/run_v74_continuous_select_thread.sh" not in text:
        raise ValueError("V74 runner source gate missing")


class V74RuntimeIntegration(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_only_one_ordered_original_free_irq_setup(self):
        validate(self.workflow)

    def test_missing_duplicate_reordered_and_inert_setup_refused(self):
        good = self.workflow
        bad = [
            good.replace(PREP + "\n", "", 1),
            good.replace(PREP, PREP + "\n" + PREP, 1),
            good.replace(SHELL[1] + "\n", "", 1),
            good.replace(SHELL[1], "          echo missing", 1),
            good.replace(SHELL[2] + "\n", "", 1),
            good.replace(SHELL[2], SHELL[3], 1),
            good.replace(PREP + "\n        run: |\n" + SHELL[0],
                         PREP + "\n        run: echo skipped\n" + SHELL[0], 1),
        ]
        for i, source in enumerate(bad):
            with self.subTest(case=i), self.assertRaises(ValueError):
                validate(source)

    def test_guest_binary_is_not_committed_in_runtime_guard(self):
        # The runtime setup is a source patch, not an owner-file transform.
        block = self.workflow.split(PREP, 1)[1].split(NEXT, 1)[0]
        self.assertNotIn("NfsMWRelease.dol", block)
        self.assertNotIn("originals/", block)
        self.assertNotIn("generated/output.cpp", block)


if __name__ == "__main__":
    unittest.main()
