#!/usr/bin/env python3
"""Original-free Windows V1462 genuine post-ACK callback strict mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_ack_callback_v1462 import (
    inspect, diagnostic, CALLBACK, CALLBACK_DIAG, CALLBACK_REFUSAL,
    callback_line_valid,
)
from windows_success_ack_helper_v1461 import HELPER
from windows_success_ack_v1460 import ACK
from windows_success_callback_v1402 import CALLBACK as EARLY_CALLBACK
from test_windows_success_ack_helper_v1461 import SUCCESS as PREFIX

SUCCESS=PREFIX+CALLBACK+b'\n'
PATH=CALLBACK.replace(b'visits=71 ',b'visits=71 path_verified=1 nested_calls=4 nested_msr=2 ')


class WindowsThirdAckCallback(unittest.TestCase):
    def test_exact_native_frontier_and_extended_original_paths(self):
        for terminal in (CALLBACK, PATH,
                         PATH.replace(b'visits=71 ',b'visits=1 '),
                         PATH.replace(b'visits=71 ',b'visits=11 '),
                         PATH.replace(b'visits=71 ',b'visits=256 '),
                         PATH.replace(b' nested_calls=4 nested_msr=2',b'')):
            with self.subTest(terminal=terminal):
                self.assertTrue(callback_line_valid(terminal))
                row,ok=inspect(PREFIX+terminal+b'\n',0)
                self.assertTrue(ok,row)
                self.assertEqual(row,'V1462_WINDOWS_ACK_CALLBACK exit=zero '
                                 'v1461_helper_prefix_valid=1 '
                                 'original_callback_frontier=1 '
                                 'indirect_call_executed=0 boot_verified=0')
                self.assertTrue(diagnostic(terminal))
        self.assertIn(b'visits=71 ',CALLBACK)
        self.assertIn(b'call_executed=0 boot_verified=0',CALLBACK)

    def test_missing_corrupt_extra_or_reordered_callback_is_refused(self):
        tests=[
            (PREFIX,0,False,'zero'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (SUCCESS,-1,False,'exception'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (PREFIX+CALLBACK+b'\n'+CALLBACK+b'\n',0,False,'zero'),
            (PREFIX+b'V1180_EARLY\n'+CALLBACK+b'\n',0,False,'zero'),
            (PREFIX+b'V1182_FAULT\n'+CALLBACK+b'\n',0,False,'zero'),
        ]
        for a,b in (
            (b'target_class=2',b'target_class=3'),
            (b'aligned=1',b'aligned=0'),
            (b'visits=71',b'visits=0'),
            (b'visits=71',b'visits=257'),
            (b'token=3',b'token=2'),
            (b'saved_fields=38',b'saved_fields=37'),
            (b'pi_cleared=1',b'pi_cleared=0'),
            (b'call_executed=0',b'call_executed=1'),
        ):
            tests.append((PREFIX+CALLBACK.replace(a,b)+b'\n',0,False,'zero'))
        for raw,rc,expired,reason in tests:
            with self.subTest(tail=raw[-70:],rc=rc,expired=expired):
                row,ok=inspect(raw,rc,expired)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={reason} v1461_helper_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_callback_frontier=0 indirect_call_executed=0 boot_verified=0'))

    def test_original_predecessor_tampering_is_not_hidden(self):
        mutations=(
            SUCCESS.replace(HELPER,HELPER.replace(b'visits=130',b'visits=129')),
            SUCCESS.replace(ACK,ACK.replace(b'writes=1',b'writes=2')),
            SUCCESS.replace(EARLY_CALLBACK,EARLY_CALLBACK.replace(b'writes=8',b'writes=7')),
            SUCCESS.replace(HELPER,HELPER+b'\n'+HELPER),
            SUCCESS.replace(HELPER,b'V1180_EARLY\n'+HELPER),
            SUCCESS.replace(HELPER,b'V1462_EARLY\n'+HELPER),
            CALLBACK+b'\n',
        )
        for raw in mutations:
            with self.subTest(tail=raw[-65:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1461_helper_prefix_valid=0 ',row)

    def test_owner_installer_uses_single_pass_with_callback_enabled(self):
        import tempfile
        from unittest.mock import patch
        import prepare_windows_success_ack_callback_v1462 as owner
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            directory=root/'nWiiRuntime/include/undercover'
            directory.mkdir(parents=True)
            private=directory/'v958_private_second_ack.h'
            helper=directory/'v1175_private_ack_helper.h'
            observed=[]
            def ack(dol,elf,out,host):
                observed.append('ack')
                private.write_text(owner.ACK_MODE)
            def extended(dol,elf,out,host,callback=False):
                observed.append('extended')
                self.assertTrue(callback)
                self.assertEqual(private.read_text(),owner.ACK_MODE)
                helper.write_text('inline constexpr HeldAckCallbackExpectation callback_expected{test};\n'
                                  'inline constexpr auto callback_words=v958::success_callback_words;\n'
                                  'inline constexpr auto callback_sites=v958::success_callback_sites;\n')
                private.write_text(owner.ACK_MODE+owner.HELPER_MODE+owner.CALLBACK_MODE)
            with patch.object(owner,'preflight',return_value=None), \
                 patch.object(owner,'install_ack',side_effect=ack), \
                 patch.object(owner,'install_helper',side_effect=extended):
                owner.install(b'',b'',root)
            self.assertEqual(observed,['ack','extended'])
            for bad in ('',owner.ACK_MODE*2,owner.ACK_MODE+owner.HELPER_MODE,
                        owner.ACK_MODE+owner.CALLBACK_MODE,
                        owner.ACK_MODE+owner.HELPER_MODE+owner.CALLBACK_MODE*2):
                private.write_text(bad)
                with self.subTest(bad=bad), \
                     self.assertRaisesRegex(ValueError,'Windows V1462 callback activation'):
                    owner.validate_result(root)
            helper.write_text('generic helper without original callback metadata')
            private.write_text(owner.ACK_MODE+owner.HELPER_MODE+owner.CALLBACK_MODE)
            with self.assertRaisesRegex(ValueError,'Windows V1462 callback activation'):
                owner.validate_result(root)
            private.unlink()
            with self.assertRaisesRegex(ValueError,'Windows V1462 callback activation'):
                owner.validate_result(root)
            with self.assertRaisesRegex(ValueError,'Windows V1462 original input size'):
                owner.install('not bytes',b'',root)
        self.assertIn('Windows V1462 callback activation',owner.PUBLIC_REFUSALS)
        self.assertEqual(owner.public_reason(ValueError('guest-private details')),'other')

    def test_activation_guards_are_owner_only(self):
        import inspect as introspect
        from windows_full_build_v426 import build
        source=introspect.getsource(build)
        for marker in ('owner_native_success_ack_callback=False',
                       "run_stage('success_ack_callback_observer',",
                       'prepare_windows_success_ack_callback_v1462.py',
                       "env['UNDERCOVER_V1180_ACK_CALLBACK']='1'",
                       'V1462_EXPECT_ACK_CALLBACK=1',
                       'row,ok=inspect_success_ack_callback(raw,rc'):
            self.assertIn(marker,source)
        native=(Path(__file__).with_name('wii_second_ack_live_v958.h')
                .read_text(encoding='utf-8'))
        for marker in ('#error "Original V1462 ACK callback compile activation missing"',
                       '!defined(UNDERCOVER_V1461_EXPECT_HELPER)',
                       '!defined(UNDERCOVER_V1180_PRIVATE_ACK_CALLBACK)'):
            self.assertIn(marker,native)
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1462-windows-ack-callback-owner.yml').read_text()
        for marker in ('needs: source-gates','test_windows_success_ack_callback_v1462.py',
                       'test_v1176_ack_helper.py',
                       "contains(github.event.head_commit.message, '[v1462-owner-run]')",
                       'cancel-in-progress: false','if: always()',
                       'Remove original inputs and generated code',
                       'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID'):
            self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)

    def test_diagnostic_refuses_guest_data_and_wrong_witness(self):
        for line in (CALLBACK,PATH):
            self.assertTrue(diagnostic(line))
            self.assertFalse(diagnostic(line+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V1180_ACK_CALLBACK_FRONTIER visits=0 guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V1263_ACK_CALLBACK_REFUSAL kind=12 visits=10 expected=71 identity=2'))
        self.assertFalse(diagnostic(CALLBACK.replace(b'boot_verified=0',b'boot_verified=1')))
        self.assertFalse(diagnostic('not bytes'))
        self.assertIsNotNone(CALLBACK_DIAG)
        self.assertIsNotNone(CALLBACK_REFUSAL)

    def test_input_types(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:35]),self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
