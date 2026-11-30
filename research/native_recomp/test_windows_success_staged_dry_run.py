#!/usr/bin/env python3
"""Original-free Windows V1420/V1421/V1422 staged installer contract dry run.

Real successor preflights and macro validators run on synthetic headers in
the builder's sequence. Original-game geometry/translated source work is
mocked. This does NOT verify real game-code installation, execution or boot.
"""
from __future__ import annotations

import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import prepare_windows_success_frontier_v1420 as v20
import prepare_windows_success_wireless_v1421 as v21
import prepare_windows_success_suffix_v1422 as v22
import windows_full_build_v426 as driver
from windows_transfer_prefix_v751 import plan

HERE = Path(__file__).resolve().parent
SUFFIX = "wii_third_alarm_suffix_v1047.h"


def fixture(root):
    d = root / "nWiiRuntime/include/undercover"
    d.mkdir(parents=True)
    for name in ("v831_private_callback_frontier.h",
                 "wii_callback_frontier_v829.h",
                 "v847_private_wireless_wrapper.h",
                 "wii_wireless_wrapper_v844.h"):
        (d / name).write_text("#pragma once\n", encoding="utf-8")
    assert not (d / SUFFIX).exists(), "synthetic tree must begin before V1403"
    private = d / "v958_private_second_ack.h"
    private.write_text(v20.THIRD_ROUTE + v20.GATE + v20.THIRD_MODE
                       + v20.ALARM_MODE + v20.CALLBACK_MODE + v20.TIME_MODE,
                       encoding="utf-8")
    return d, private


class StageOrder(unittest.TestCase):
    def test_owner_builder_executes_legacy_predecessors_before_success_stage(self):
        # The real builder uses handler_return=True for native-RFI owner runs.
        seq = plan("os-si-handler-time", False, False, False,
                   handler_return=True).observers
        needed = (("alarm_suffix_observer", "prepare_v789_alarm_suffix.py"),
                  ("callback_time_observer", "prepare_v813_callback_time.py"),
                  ("callback_frontier_observer", "prepare_v831_callback_frontier.py"),
                  ("wireless_wrapper_observer", "prepare_v847_wireless_wrapper.py"))
        positions = [seq.index(item) for item in needed]
        self.assertEqual(positions, sorted(positions))
        src = inspect.getsource(driver.build)
        base = src.index("for stage,script in transfer_plan.observers:")
        for stage, script in (
            ("success_wireless_frontier_observer", "prepare_windows_success_frontier_v1420.py"),
            ("success_wireless_observer", "prepare_windows_success_wireless_v1421.py"),
            ("success_suffix_observer", "prepare_windows_success_suffix_v1422.py"),
        ):
            self.assertLess(base, src.index("run_stage('" + stage + "',"))
            self.assertIn(script, src)
        self.assertIn("owner_handler_return or owner_progression_matrix or owner_native_rfi", src)

    def simulate(self, version, fault=None):
        events = self.events = []
        with TemporaryDirectory() as td:
            root = Path(td)
            d, private = fixture(root)
            if fault == "missing_v831":
                (d / "v831_private_callback_frontier.h").unlink()
            if fault == "missing_v847":
                (d / "v847_private_wireless_wrapper.h").unlink()
            suffix = d / SUFFIX

            def time_stage(*args):
                self.assertFalse(suffix.exists())
                events.append("V1403")
                if fault != "omit_suffix":
                    content = ((HERE / SUFFIX).read_bytes() if fault != "bad_suffix"
                               else b"incorrect synthetic suffix")
                    suffix.write_bytes(content)

            def frontier_stage(*args):
                events.append("V1113")
                private.write_text(private.read_text() + v20.FRONTIER_MODE
                                   * (2 if fault == "duplicate_frontier" else 1))

            def wireless_stage(*args):
                events.append("V1119")
                private.write_text(private.read_text() + v21.WIRELESS_MODE
                                   * (2 if fault == "duplicate_wireless" else 1))

            def suffix_stage(*args):
                self.assertEqual((d / v22.WITNESS).read_bytes(),
                                 (HERE / v22.WITNESS).read_bytes())
                events.append("V1124")

            # Disable only original-dependent extraction/geometry. Execute
            # actual nested wrappers, preflights, validators and witness copy.
            with (patch.object(v20, "preflight_time", return_value=None),
                  patch.object(v20, "install_time", side_effect=time_stage),
                  patch.object(v20, "install_frontier", side_effect=frontier_stage),
                  patch.object(v21, "install_wireless", side_effect=wireless_stage),
                  patch.object(v22, "install_suffix", side_effect=suffix_stage)):
                {1420: v20.install, 1421: v21.install, 1422: v22.install}[version](
                    b"synthetic-dol", b"synthetic-elf", root, HERE)
        return events

    def test_three_nested_successor_routes(self):
        for version, expected in (
            (1420, ["V1403", "V1113"]),
            (1421, ["V1403", "V1113", "V1119"]),
            (1422, ["V1403", "V1113", "V1119", "V1124"]),
        ):
            with self.subTest(version=version):
                self.assertEqual(self.simulate(version), expected)

    def test_missing_early_prerequisites_abort_before_composition(self):
        for version, fault, message in (
            (1420, "missing_v831", "Windows V1420 frontier predecessor"),
            (1421, "missing_v847", "Windows V1421 wireless predecessor"),
            (1422, "missing_v847", "Windows V1421 wireless predecessor"),
        ):
            with self.subTest(version=version, fault=fault):
                with self.assertRaisesRegex(ValueError, message):
                    self.simulate(version, fault)
                self.assertEqual(self.events, [])

    def test_missing_or_corrupt_late_witness_blocks_next_stage(self):
        for fault in ("omit_suffix", "bad_suffix"):
            with self.subTest(fault=fault):
                with self.assertRaisesRegex(ValueError, "Windows V1420 frontier predecessor"):
                    self.simulate(1422, fault)
                self.assertEqual(self.events, ["V1403"])

    def test_repeated_private_macros_rejected_at_correct_boundary(self):
        with self.assertRaisesRegex(ValueError, "Windows V1421 private identity"):
            self.simulate(1421, "duplicate_frontier")
        self.assertEqual(self.events, ["V1403", "V1113"])
        with self.assertRaisesRegex(ValueError, "Windows V1422 private identity"):
            self.simulate(1422, "duplicate_wireless")
        self.assertEqual(self.events, ["V1403", "V1113", "V1119"])


if __name__ == "__main__":
    unittest.main()
