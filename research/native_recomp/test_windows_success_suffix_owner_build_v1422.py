#!/usr/bin/env python3
"""Original-free Windows V1422 private owner source and fail-closed tests."""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import prepare_windows_success_suffix_v1422 as a
import windows_success_suffix_full_build_v1422 as owner
import windows_full_build_v426 as driver
import windows_success_suffix_v1422 as audit

HERE=Path(__file__).resolve().parent

def fixture(root):
    d=root/'nWiiRuntime/include/undercover'
    d.mkdir(parents=True)
    for n in ('v847_private_wireless_wrapper.h','wii_wireless_wrapper_v844.h',
              'v831_private_callback_frontier.h'):
        (d/n).write_text('#pragma once\n')
    name='wii_third_alarm_suffix_v1047.h'
    (d/name).write_bytes((HERE/name).read_bytes())
    private=d/'v958_private_second_ack.h'
    private.write_text(a.THIRD_ROUTE+a.GATE+a.THIRD_MODE+a.ALARM_MODE+
                       a.CALLBACK_MODE+a.TIME_MODE+a.FRONTIER_MODE+a.WIRELESS_MODE)
    return d,private

class WindowsSuffixOwner(unittest.TestCase):
    def test_existing_original_installer_is_reused_and_guarded(self):
        import prepare_v1124_postalarm_suffix as original
        src=inspect.getsource(original.install)
        for marker in ('verify_direct','verify_indirect','audit_native',
                       'patch_label','postalarm suffix geometry','postalarm suffix identity'):
            self.assertIn(marker,src)

    def test_preflight_requires_original_wireless_predecessor(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,_=fixture(root)
            with patch.object(a,'preflight_wireless',return_value=None):
                a.preflight(root,HERE)
                (d/'v847_private_wireless_wrapper.h').unlink()
                with self.assertRaisesRegex(ValueError,'Windows V1422 suffix predecessor'):
                    a.preflight(root,HERE)
                (d/'v847_private_wireless_wrapper.h').write_text('#pragma once\n')
                suffix=d/'wii_third_alarm_suffix_v1047.h'
                suffix.unlink()
                a.preflight(root,HERE)
                with self.assertRaisesRegex(ValueError,'Windows V1422 suffix predecessor'):
                    a.validate_wireless(root,HERE)
                suffix.write_bytes((HERE/suffix.name).read_bytes())
                a.validate_wireless(root,HERE)
                suffix.write_text('#pragma once\n')
                with self.assertRaisesRegex(ValueError,'Windows V1422 suffix predecessor'):
                    a.validate_wireless(root,HERE)

    def test_composition_and_private_modes(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,private=fixture(root);order=[]
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_wireless',side_effect=lambda *v:order.append('V1421')),
                  patch.object(a,'install_suffix',side_effect=lambda *v:
                      (order.append('V1124'),a.validate_wireless(root)))):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1421','V1124'])
            self.assertEqual((d/a.WITNESS).read_bytes(),(HERE/a.WITNESS).read_bytes())
            baseline=private.read_text()
            for variant in (baseline.replace(a.WIRELESS_MODE,''),
                            baseline.replace(a.FRONTIER_MODE,''),
                            baseline.replace(a.CALLBACK_MODE,''),
                            baseline.replace(a.GATE,''),
                            baseline+a.WIRELESS_MODE,baseline+a.SUFFIX_MODE):
                private.write_text(variant)
                with self.assertRaisesRegex(ValueError,'Windows V1422 private identity'):
                    a.validate_wireless(root)
            private.write_text(baseline)
            a.validate_wireless(root)

    def test_witness_never_overwrites_tampered_header(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,_=fixture(root)
            a.ensure_witness(root,HERE)
            a.ensure_witness(root,HERE)
            bad=b'corrupt original-free header'
            (d/a.WITNESS).write_bytes(bad)
            with self.assertRaisesRegex(ValueError,'Windows V1422 source witness'):
                a.ensure_witness(root,HERE)
            self.assertEqual((d/a.WITNESS).read_bytes(),bad)

    def test_default_off_driver_and_owner_workflow(self):
        src=inspect.getsource(driver.build)
        self.assertIs(inspect.signature(driver.build).parameters['owner_native_success_suffix'].default,False)
        for marker in ("raise BuildError('success_suffix_scope')",
                       "run_stage('success_suffix_observer',",
                       'prepare_windows_success_suffix_v1422.py',
                       "env['UNDERCOVER_V1123_POSTALARM_SUFFIX']='1'",
                       'inspect_success_suffix(raw,rc',
                       'from windows_success_suffix_v1422 import diagnostic as handler_time_diagnostic'):
            self.assertIn(marker,src)
        owner_src=inspect.getsource(owner.main)
        for marker in ('owner_native_success_suffix=True',
                       'owner_native_success_wireless=True',
                       'owner_native_success_time=True',
                       'owner_native_success_callback=True',
                       'owner_native_success_alarm=True',
                       'owner_native_success_third=True'):
            self.assertIn(marker,owner_src)
        self.assertFalse(audit.inspect(b'',0)[1])
        flow=(HERE.parents[1]/'.github/workflows/wii-v1422-windows-suffix-owner.yml').read_text()
        for marker in ('needs: source-gates',"vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
                       "'[v1422-owner-run]'",'595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                       'test_windows_success_suffix_owner_build_v1422.py',
                       'windows_success_suffix_full_build_v1422.py',
                       'if: always()','cancel-in-progress: false'):
            self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)


    def test_v1422_tagged_owner_preserves_last_verified_debug_call_route(self):
        flow=(HERE.parents[1]/
              '.github/workflows/wii-v1422-windows-suffix-owner.yml'
              ).read_text(encoding='utf-8')
        marker=("UNDERCOVER_NATIVE_TRACE_SUMMARY: ${{ github.event_name == 'push' "
                "&& contains(github.event.head_commit.message, '[v1422-owner-run]') "
                "&& '1' || '0' }}")
        self.assertEqual(flow.count(marker),1)
        self.assertLess(flow.index('needs: source-gates'),flow.index(marker))
        self.assertLess(flow.index('Authenticate private DOL and ELF'),flow.index(marker))
        self.assertLess(flow.index(marker),flow.index(
            'windows_success_suffix_full_build_v1422.py (Join-Path'))
        self.assertNotIn('UNDERCOVER_NATIVE_TRACE_CAPTURE:',flow)
        from windows_full_build_v426 import native_call_trace_launch_flag
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'1'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'1')
            self.assertEqual(native_call_trace_launch_flag(False,True),'0')
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'0'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'0')
        # Pinned NWiiRecomp's canonical [CALL] lines may occur before the
        # terminal. The immutable original suffix auditor must still reject
        # malformed, duplicate, or after-terminal records.
        from test_windows_success_suffix_v1422 import PREFIX,SUFFIX,SUCCESS
        from trace_calls import audit_view
        canonical=(b'[CALL] 0x8000403C lr=0x8000401C '
                   b'r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 '
                   b'r13=0x0 r1=0x80000000' + bytes([10]))
        original=PREFIX+canonical+SUFFIX+bytes([10])
        self.assertFalse(audit.inspect(original,0)[1])
        self.assertTrue(audit.inspect(audit_view(original),0)[1])
        self.assertTrue(audit.inspect(audit_view(SUCCESS),0)[1])
        for bad in (SUCCESS+canonical,
                    SUCCESS+b'[CALL] malformed'+bytes([10]),
                    SUCCESS+b'UNRECOGNIZED'+bytes([10])):
            with self.subTest(bad=bad[-42:]):
                self.assertFalse(audit.inspect(audit_view(bad),0)[1])

    def test_bad_owner_modes_and_public_reason(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('postalarm suffix identity')),'postalarm_suffix_identity')
        with TemporaryDirectory() as td:
            root=Path(td)/'owner-root';root.mkdir();fixture(root);work=Path(td)/'owner-work'
            with patch.object(driver.os,'name','nt'):
                for value in (True,1):
                    with self.assertRaisesRegex(driver.BuildError,'success_suffix_scope'):
                        driver.build(root,work,b'not-game',b'fixture',scope='os-si-handler-time',
                                     owner_native_success_suffix=value)
            self.assertFalse(work.exists())
            # A build under its upstream checkout must still be rejected first.
            with patch.object(driver.os,'name','nt'):
                with self.assertRaisesRegex(driver.BuildError,'fresh_work'):
                    driver.build(root,root/'nested-work',b'not-game',b'elf',
                                 scope='os-si-handler-time',owner_native_success_suffix=True)

            with self.assertRaisesRegex(ValueError,'Windows V1422 original input size'):
                a.install('untrusted',b'elf',root,HERE)

if __name__=='__main__':
    unittest.main()
