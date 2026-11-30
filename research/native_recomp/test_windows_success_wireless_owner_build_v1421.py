#!/usr/bin/env python3
"""Original-free Windows V1420/V1421 private owner route source gates."""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import windows_full_build_v426 as driver

from windows_full_build_v426 import build
import windows_success_wireless_frontier_full_build_v1420 as owner20
import windows_success_wireless_full_build_v1421 as owner21
import windows_success_wireless_frontier_v1420 as audit20
import windows_success_wireless_return_v1421 as audit21

HERE=Path(__file__).resolve().parent


class WindowsWirelessOwner(unittest.TestCase):
    def test_scopes_and_dispatch_remain_default_off_and_separate(self):
        src=inspect.getsource(build)
        for marker in (
            'owner_native_success_wireless_frontier=False',
            'owner_native_success_wireless=False',
            "raise BuildError('success_wireless_frontier_scope')",
            "raise BuildError('success_wireless_scope')",
            'not owner_native_success_time',
            'not owner_native_success_wireless_frontier',
            "run_stage('success_wireless_frontier_observer',",
            "run_stage('success_wireless_observer',",
            'prepare_windows_success_frontier_v1420.py',
            'prepare_windows_success_wireless_v1421.py',
            "env['UNDERCOVER_V1111_POSTALARM_FRONTIER']='1'",
            "env['UNDERCOVER_V1118_POSTALARM_WIRELESS']='1'",
            'row,ok=inspect_success_wireless_frontier(raw,rc',
            'row,ok=inspect_success_wireless(raw,rc',
            'from windows_success_wireless_frontier_v1420 import diagnostic as handler_time_diagnostic',
            'from windows_success_wireless_return_v1421 import diagnostic as handler_time_diagnostic',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)
        self.assertFalse(audit20.inspect(b'',0)[1])
        self.assertFalse(audit21.inspect(b'',0)[1])

    def test_owner_modes_fail_closed_before_preparing_private_inputs(self):
        # Exercise the actual build guard, not just its source spelling.
        # Patching os.name here affects only the early Windows platform check;
        # use existing PosixPath/WindowsPath instances and sibling paths.
        cases=(
            ({'owner_native_success_wireless_frontier': True}, 'success_wireless_frontier_scope'),
            ({'owner_native_success_wireless': True}, 'success_wireless_scope'),
            ({'owner_native_success_wireless_frontier': 1}, 'success_wireless_frontier_scope'),
            ({'owner_native_success_wireless': '1'}, 'success_wireless_scope'),
            ({'owner_native_success_wireless_frontier': True,
              'owner_native_success_wireless': True}, 'success_wireless_frontier_scope'),
        )
        with TemporaryDirectory() as td:
            root=Path(td)/'upstream'
            work=Path(td)/'unused-output'
            for kwargs,reason in cases:
                with self.subTest(kwargs=kwargs):
                    with patch.object(driver.os,'name','nt'):
                        with self.assertRaisesRegex(driver.BuildError,reason):
                            driver.build(root,work,b'original-free-test',b'elf-test',
                                         scope='os-si-handler-time',**kwargs)
                    self.assertFalse(work.exists(), 'invalid flags prepared an output tree')
            # The wireless stages cannot be silently enabled in synthetic
            # startup mode or in the wrong owner-original scope.
            with patch.object(driver.os,'name','nt'):
                with self.assertRaisesRegex(driver.BuildError,'success_wireless_frontier_scope'):
                    driver.build(root,work,scope='os-si-handler-time',
                                 owner_native_success_wireless_frontier=True)
                with self.assertRaisesRegex(driver.BuildError,'success_wireless_frontier_scope'):
                    driver.build(root,work,b'original-free-test',b'elf-test',
                                 scope='startup',owner_native_success_wireless_frontier=True)
            self.assertFalse(work.exists())

    def test_wrappers_require_strict_predecessors(self):
        for version,fn in ((1420,owner20.main),(1421,owner21.main)):
            with self.subTest(version=version):
                src=inspect.getsource(fn)
                for marker in (
                    'owner_native_success_time=True',
                    'owner_native_success_callback=True',
                    'owner_native_success_alarm=True',
                    'owner_native_success_third=True',
                    'owner_native_transfer_abi=True',
                    'owner_native_success_wireless_frontier=True',
                    "scope='os-si-handler-time'",
                ):
                    self.assertIn(marker,src)
                self.assertEqual('owner_native_success_wireless=True' in src,version==1421)
                self.assertNotIn('--successful-response',src)

    def test_v1420_owner_uses_proven_v1403_debug_launch_without_weakening_audit(self):
        flow=(HERE.parents[1]/'.github/workflows/wii-v1420-windows-frontier-owner.yml').read_text(encoding='utf-8')
        marker=("UNDERCOVER_NATIVE_TRACE_SUMMARY: ${{ github.event_name == 'push' "
                "&& contains(github.event.head_commit.message, '[v1420-owner-run]') "
                "&& '1' || '0' }}")
        self.assertEqual(flow.count(marker),1)
        self.assertLess(flow.index('needs: source-gates'),flow.index(marker))
        self.assertLess(flow.index('Authenticate private DOL and ELF'),flow.index(marker))
        from windows_full_build_v426 import native_call_trace_launch_flag
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'1'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'1')
            self.assertEqual(native_call_trace_launch_flag(False,True),'0')
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'0'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'0')
        src=inspect.getsource(build)
        self.assertIn("if not synthetic and env.get('NWII_TRACE_CALLS')=='1':",src)
        self.assertIn('raw=audit_view(raw)',src)
        from trace_calls import audit_view
        from test_windows_success_wireless_frontier_v1420 import SUCCESS, PREFIX, FRONTIER
        from windows_success_wireless_frontier_v1420 import inspect as strict_frontier
        canonical=(b'[CALL] 0x8000403C lr=0x8000401C '
                   b'r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 '
                   b'r13=0x0 r1=0x80000000'+bytes([10]))
        interleaved=PREFIX+canonical+FRONTIER+bytes([10])
        self.assertFalse(strict_frontier(interleaved,0)[1])
        self.assertTrue(strict_frontier(audit_view(interleaved),0)[1])
        self.assertTrue(strict_frontier(audit_view(SUCCESS),0)[1])
        self.assertFalse(strict_frontier(audit_view(SUCCESS+canonical),0)[1])
        self.assertFalse(strict_frontier(audit_view(SUCCESS+b'[CALL] malformed'+bytes([10])),0)[1])
        self.assertFalse(strict_frontier(audit_view(SUCCESS+b'UNRECOGNIZED'+bytes([10])),0)[1])


    def test_v1421_owner_preserves_last_verified_debug_call_mode(self):
        flow = (HERE.parents[1] /
                '.github/workflows/wii-v1421-windows-wireless-owner.yml'
                ).read_text(encoding='utf-8')
        marker = ("UNDERCOVER_NATIVE_TRACE_SUMMARY: ${{ github.event_name == 'push' "
                  "&& contains(github.event.head_commit.message, '[v1421-owner-run]') "
                  "&& '1' || '0' }}")
        self.assertEqual(flow.count(marker), 1)
        self.assertLess(flow.index('needs: source-gates'), flow.index(marker))
        self.assertLess(flow.index('Authenticate private DOL and ELF'), flow.index(marker))
        self.assertLess(flow.index(marker), flow.index(
            'windows_success_wireless_full_build_v1421.py (Join-Path'))
        self.assertNotIn('UNDERCOVER_NATIVE_TRACE_CAPTURE:', flow)
        from windows_full_build_v426 import native_call_trace_launch_flag
        with patch.dict(driver.os.environ, {'UNDERCOVER_NATIVE_TRACE_SUMMARY': '1'}):
            self.assertEqual(native_call_trace_launch_flag(False, False), '1')
            self.assertEqual(native_call_trace_launch_flag(False, True), '0')
        with patch.dict(driver.os.environ, {'UNDERCOVER_NATIVE_TRACE_SUMMARY': '0'}):
            self.assertEqual(native_call_trace_launch_flag(False, False), '0')
        from trace_calls import audit_view
        from test_windows_success_wireless_return_v1421 import (
            SUCCESS, PREFIX, WIRELESS,
        )
        from windows_success_wireless_return_v1421 import inspect as verify
        canonical = (b'[CALL] 0x8000403C lr=0x8000401C '
                     b'r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 '
                     b'r13=0x0 r1=0x80000000' + bytes([10]))
        interleaved = PREFIX + canonical + WIRELESS + bytes([10])
        self.assertFalse(verify(interleaved, 0)[1])
        self.assertTrue(verify(audit_view(interleaved), 0)[1])
        self.assertTrue(verify(audit_view(SUCCESS), 0)[1])
        self.assertFalse(verify(audit_view(SUCCESS + canonical), 0)[1])
        self.assertFalse(verify(audit_view(SUCCESS + b'[CALL] invalid' + bytes([10])), 0)[1])
        self.assertFalse(verify(audit_view(SUCCESS + b'UNRECOGNIZED' + bytes([10])), 0)[1])


    def test_v1421_first_original_failure_emits_only_redacted_metadata(self):
        from windows_success_wireless_return_v1421 import (
            refusal_category,wireless_metadata_mask,
        )
        from test_windows_success_wireless_return_v1421 import PREFIX,WIRELESS
        altered=PREFIX+WIRELESS.replace(b'visits=66',b'visits=82')+b'\n'
        self.assertEqual(refusal_category(altered,0,False),'wireless_metadata')
        self.assertEqual(wireless_metadata_mask(altered,0,False),1)
        self.assertFalse(audit21.inspect(altered,0,False)[1])
        src=inspect.getsource(build)
        for marker in (
            'if (owner_native_success_wireless and',
            'not (owner_native_success_suffix or',
            'wireless_refusal_category(raw,rc',
            'wireless_metadata_mask(raw,rc',
            'V1421_WINDOWS_WIRELESS_DIAG reason=',
            'V1421_WINDOWS_WIRELESS_FIELDS mismatch_mask=',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)

    def test_private_owner_timing_is_observational_only(self):
        flow = (HERE.parents[1] /
                '.github/workflows/wii-v1421-windows-wireless-owner.yml'
                ).read_text(encoding='utf-8')
        self.assertEqual(flow.count("UNDERCOVER_PRIVATE_BUILD_TIMING: '1'"), 1)
        self.assertIn("'test_private_build_timing.py',",flow)
        self.assertIn("'research/native_recomp/private_build_timing.py'",flow)
        src=inspect.getsource(build)
        self.assertIn("private_timing_begin('native_execution')",src)
        self.assertIn("private_timing_finish('native_execution',launch_timer,",src)
        self.assertIn("rc=command([exe,dol,config]",src)
        self.assertIn("run_stage('native_build',['cmake','--build',out",src)

    def test_owner_workflows_keep_private_inputs_separate(self):
        for version,name,entry,mode in (
            (1420,'wii-v1420-windows-frontier-owner.yml',
             'windows_success_wireless_frontier_full_build_v1420.py',
             'V1420_WINDOWS_SUCCESS_FRONTIER_ROUTE'),
            (1421,'wii-v1421-windows-wireless-owner.yml',
             'windows_success_wireless_full_build_v1421.py',
             'V1421_WINDOWS_SUCCESS_WIRELESS_ROUTE'),
        ):
            with self.subTest(version=version):
                flow=(HERE.parents[1]/'.github/workflows'/name).read_text(encoding='utf-8')
                for marker in (
                    'needs: source-gates',
                    "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
                    "contains(github.event.head_commit.message, '[v"+str(version)+"-owner-run]')",
                    'cancel-in-progress: false',
                    'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
                    '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                    entry,mode,
                    'test_windows_success_wireless_owner_build_v1421.py',
                    'Remove original inputs and generated code',
                    'if: always()',
                ):
                    self.assertIn(marker,flow)
                self.assertNotIn('upload-artifact',flow)
                self.assertNotIn('download-artifact',flow)
        for prev in ('wii-v1401-windows-alarm-owner.yml',
                     'wii-v1402-windows-callback-owner.yml',
                     'wii-v1403-windows-time-owner.yml'):
            flow=(HERE.parents[1]/'.github/workflows'/prev).read_text(encoding='utf-8')
            self.assertNotIn('windows_success_wireless_full_build_v1421.py (Join-Path',flow)
            self.assertNotIn('windows_success_wireless_frontier_full_build_v1420.py (Join-Path',flow)

    def test_wireless_return_selects_existing_zero_id_fixture(self):
        from write_sram_profile_v536 import sram_fixture,wireless_zero_fixture
        from windows_full_build_v426 import select_sram_profile
        pattern=sram_fixture()
        zero=wireless_zero_fixture()
        self.assertEqual(len(pattern),64)
        self.assertEqual(len(zero),64)
        self.assertTrue(all(int.from_bytes(pattern[i:i+2],'big') != 0
                            for i in range(48,56,2)))
        self.assertEqual(zero[48:56],bytes(8))
        self.assertEqual(zero[:48]+zero[56:],pattern[:48]+pattern[56:])
        self.assertEqual(select_sram_profile('os-si-handler-time',True),
                         (zero,'wireless-zero'))
        self.assertEqual(select_sram_profile('os-si-handler-time',False),
                         (pattern,None))
        self.assertEqual(select_sram_profile('os-sram',False),(pattern,None))
        self.assertEqual(select_sram_profile('os-exi-id',False),(bytes(64),None))
        for scope,mode in (('os-sram',True),('startup',True),
                           ('os-si-handler-time',1)):
            with self.subTest(scope=scope,mode=mode):
                with self.assertRaisesRegex(driver.BuildError,'sram_profile_mode'):
                    select_sram_profile(scope,mode)
        src=inspect.getsource(build)
        self.assertIn('select_sram_profile(scope,owner_native_success_wireless)',src)
        self.assertIn("env['UNDERCOVER_V1224_SRAM_EXPECT']=sram_mode",src)
        self.assertIn("encode_exi_profile(0xbeef0010,1,0x12345678,8,sram)",src)
        # Existing C++ SRAM observer must validate the exact selected fixture.
        witness=(HERE/'wii_sram_read_witness_v534.h').read_text(encoding='utf-8')
        self.assertIn('std::getenv("UNDERCOVER_V1224_SRAM_EXPECT")',witness)
        self.assertIn('std::string_view(mode)=="wireless-zero"',witness)


if __name__=='__main__':
    unittest.main()
