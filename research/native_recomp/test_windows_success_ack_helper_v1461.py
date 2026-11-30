#!/usr/bin/env python3
"""Original-free Windows V1461 strict third post-ACK helper mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_ack_helper_v1461 import inspect,diagnostic,HELPER
from windows_success_ack_v1460 import ACK
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import ALARM
from test_windows_success_ack_v1460 import SUCCESS as PREFIX

SUCCESS=PREFIX+HELPER+b'\n'
FAULT=b'V1151_HELD_EPILOGUE_FAULT stage=10 reason=14 epilogue=3 reentry=9'

class WindowsThirdAckHelper(unittest.TestCase):
    def test_exact_helper_and_reused_original_proof(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,'V1461_WINDOWS_ACK_HELPER exit=zero '
                         'v1460_ack_prefix_valid=1 original_helper_return=1 '
                         'pi_cleared=1 boot_verified=0')
        self.assertEqual(HELPER,b'V1175_ACK_HELPER_RETURN original_helper=1 '
                         b'visits=130 entries=6 returns=6 msr=2 token=3 '
                         b'saved_fields=38 pi_cleared=1 '
                         b'handler_instruction_executed=0 boot_verified=0')
        for line in (HELPER,FAULT):
            self.assertTrue(diagnostic(line))
            self.assertFalse(diagnostic(line+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(HELPER.replace(b'boot_verified=0',b'boot_verified=1')))
        self.assertFalse(diagnostic('not bytes'))

    def test_ack_prefix_survives_helper_fault_without_fake_success(self):
        cases=[
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (SUCCESS,0xc0000005,False,'exception'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (PREFIX+HELPER+b'\n'+HELPER+b'\n',0,False,'zero'),
            (PREFIX+b'V1175_EARLY\n'+HELPER+b'\n',0,False,'zero'),
        ]
        for a,b in (
            (b'visits=130',b'visits=129'),
            (b'entries=6',b'entries=5'),
            (b'returns=6',b'returns=5'),
            (b'msr=2',b'msr=1'),
            (b'token=3',b'token=2'),
            (b'pi_cleared=1',b'pi_cleared=0'),
            (b'handler_instruction_executed=0',b'handler_instruction_executed=1'),
        ):
            cases.append((PREFIX+HELPER.replace(a,b)+b'\n',0,False,'zero'))
        for raw,rc,expired,reason in cases:
            with self.subTest(tail=raw[-70:],rc=rc,expired=expired):
                row,ok=inspect(raw,rc,expired)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={reason} v1460_ack_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_helper_return=0 pi_cleared=0 boot_verified=0'))

    def test_all_earlier_witnesses_are_strict_and_ordered(self):
        mutations=(
            SUCCESS.replace(ACK,ACK.replace(b'visits=48',b'visits=49')),
            SUCCESS.replace(ACK,ACK.replace(b'pi_cleared=1',b'pi_cleared=0')),
            SUCCESS.replace(ACK,ACK+b'\n'+ACK),
            SUCCESS.replace(ACK,b'V1175_EARLY\n'+ACK),
            SUCCESS.replace(ACK,b'V1461_EARLY\n'+ACK),
            SUCCESS.replace(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=7')),
            SUCCESS.replace(ALARM,ALARM.replace(b'token=3',b'token=2')),
            HELPER+b'\n',
        )
        for raw in mutations:
            with self.subTest(tail=raw[-75:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1460_ack_prefix_valid=0 ',row)

    def test_authenticated_variable_callback_suffix(self):
        for count in (1,3,11,17,256):
            with self.subTest(visits=count):
                marker=CALLBACK.replace(b'suffix_visits=2 ',
                    f'suffix_visits={count} '.encode('ascii'))
                self.assertTrue(inspect(SUCCESS.replace(CALLBACK,marker),0)[1])

    def test_owner_installer_original_ack_predecessor_is_mandatory(self):
        import tempfile
        from unittest.mock import patch
        import prepare_windows_success_ack_helper_v1461 as owner
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            directory=root/'nWiiRuntime/include/undercover'
            directory.mkdir(parents=True)
            private=directory/'v958_private_second_ack.h'
            steps=[]
            def ack(dol,elf,out,host):
                steps.append('V1460')
                private.write_text(owner.ACK_MODE)
            def helper(dol,elf,out,host):
                steps.append('V1176')
                self.assertEqual(private.read_text(),owner.ACK_MODE)
            with patch.object(owner,'preflight',return_value=None), \
                 patch.object(owner,'install_ack',side_effect=ack), \
                 patch.object(owner,'install_helper',side_effect=helper):
                owner.install(b'',b'',root)
            self.assertEqual(steps,['V1460','V1176'])
            for bad in ('',owner.ACK_MODE*2,owner.HELPER_MODE,
                        owner.ACK_MODE+owner.HELPER_MODE):
                with self.subTest(bad=bad):
                    private.write_text(bad)
                    with self.assertRaisesRegex(ValueError,'Windows V1461 private identity'):
                        owner.validate_ack(root)
            private.unlink()
            with self.assertRaisesRegex(ValueError,'Windows V1461 private identity'):
                owner.validate_ack(root)
            with self.assertRaisesRegex(ValueError,'Windows V1461 original input size'):
                owner.install('not bytes',b'',root)
        self.assertIn('Windows V1461 private identity',owner.PUBLIC_REFUSALS)
        self.assertEqual(owner.public_reason(ValueError('guest-private details')),'other')

    def test_native_build_is_default_off_and_private(self):
        import inspect as introspect
        from windows_full_build_v426 import build
        from prepare_windows_success_ack_helper_v1461 import HELPER_MODE
        source=introspect.getsource(build)
        for marker in ('owner_native_success_ack_helper=False',
                       "run_stage('success_ack_helper_observer',",
                       'prepare_windows_success_ack_helper_v1461.py',
                       "env['UNDERCOVER_V1175_ACK_HELPER']='1'",
                       'V1461_EXPECT_HELPER=1',
                       'row,ok=inspect_success_ack_helper(raw,rc'):
            self.assertIn(marker,source)
        self.assertEqual(HELPER_MODE,'#define UNDERCOVER_V1175_PRIVATE_ACK_HELPER 1\n')
        native=(Path(__file__).with_name('wii_second_ack_live_v958.h')
                .read_text(encoding='utf-8'))
        self.assertIn('#error "Original V1461 ACK helper compile activation missing"',native)
        self.assertIn('!defined(UNDERCOVER_V1460_EXPECT_ACK)',native)
        self.assertIn('!defined(UNDERCOVER_V1175_PRIVATE_ACK_HELPER)',native)
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1461-windows-ack-helper-owner.yml').read_text()
        for term in ('needs: source-gates','test_windows_success_ack_helper_v1461.py',
                     'test_v1176_ack_helper.py',
                     "contains(github.event.head_commit.message, '[v1461-owner-run]')",
                     'cancel-in-progress: false','if: always()',
                     'Remove original inputs and generated code',
                     'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID'):
            self.assertIn(term,flow)
        self.assertNotIn('upload-artifact',flow)

    def test_reject_unsafe_inputs(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(short=str(args)[:30]),self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
