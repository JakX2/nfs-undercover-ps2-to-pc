#!/usr/bin/env python3
"""Original-free Windows V1040 builder opt-in, scope and predecessor tests."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build, transfer_abi_scope, BuildError
from windows_transfer_abi_full_build_v1040 import main as owner_main
from windows_transfer_abi_v1040 import inspect as audit_abi
from test_windows_transfer_abi_v1040 import sample

HERE=Path(__file__).resolve().parent
VALID=dict(frontier=True,time=True,post_ack=True,second_ack=True,
           native_rfi=True,second_vector=True,second_dispatch=True,
           shared=False,success=False,progression=False,synthetic=False,
           scope='os-si-handler-time')


class WindowsTransferAbiBuilder(unittest.TestCase):
    def test_strict_scope_and_predecessors(self):
        self.assertIsNone(transfer_abi_scope(True,**VALID))
        self.assertIsNone(transfer_abi_scope(False,**VALID))
        self.assertIsNone(transfer_abi_scope(True,**dict(VALID,shared=True,success=True)))
        for key in ('frontier','time','post_ack','second_ack',
                    'native_rfi','second_vector','second_dispatch'):
            with self.subTest(missing=key),self.assertRaises(BuildError):
                transfer_abi_scope(True,**dict(VALID,**{key:False}))
        for key in ('shared','success','progression','synthetic'):
            with self.subTest(forbidden=key),self.assertRaises(BuildError):
                transfer_abi_scope(True,**dict(VALID,**{key:True}))
        with self.assertRaises(BuildError):
            transfer_abi_scope(True,**dict(VALID,scope='startup'))
        with self.assertRaises(BuildError):
            transfer_abi_scope(1,**VALID)
        with self.assertRaises(BuildError):
            transfer_abi_scope(True,**dict(VALID,time='yes'))

    def test_original_v981_source_reused_and_no_call_execution(self):
        src=inspect.getsource(build)
        self.assertIn('owner_native_transfer_abi=False',str(inspect.signature(build)))
        self.assertIn('transfer_abi_scope(',src)
        self.assertIn("run_stage('second_frontier_observer',",src)
        self.assertNotIn("run_stage('transfer_abi_observer',",src)
        self.assertIn("UNDERCOVER_V1034_QUEUE_DETAIL='1'",src)
        self.assertIn("UNDERCOVER_V1040_SIX_ARGS='1'",src)
        self.assertIn("row,ok=inspect_transfer_abi(raw,rc,launch_status['expired'])",src)
        self.assertIn('from windows_transfer_abi_v1040 import diagnostic as handler_time_diagnostic',src)
        self.assertIn("run_stage('post_ack_shared_observer',",src)
        self.assertIn("run_stage('success_frontier_observer',",src)
        self.assertTrue(audit_abi(sample(),0)[1])

    def test_wrapper_is_separate_from_previous_owner_modes(self):
        src=inspect.getsource(owner_main)
        for flag in (
            'owner_native_rfi=True','owner_native_second_vector=True',
            'owner_native_second_dispatch=True','owner_native_second_ack=True',
            'owner_native_post_ack=True','owner_native_second_time=True',
            'owner_native_second_frontier=True','owner_native_transfer_abi=True'):
            self.assertIn(flag,src)
        self.assertIn("scope='os-si-handler-time'",src)
        self.assertIn('V1040_WINDOWS_FAILED reason=host_error',src)
        core=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertNotIn("p.add_argument('--owner-native-transfer-abi'",core)
        for name in ('wii-v981-windows-original-frontier.yml',
                     'wii-v993-windows-original-shared-completion.yml',
                     'wii-v995-windows-original-success.yml'):
            flow=(HERE.parent.parent/'.github/workflows'/name).read_text(encoding='utf-8')
            self.assertNotIn('windows_transfer_abi_full_build_v1040.py',flow)


if __name__=='__main__':
    unittest.main()
