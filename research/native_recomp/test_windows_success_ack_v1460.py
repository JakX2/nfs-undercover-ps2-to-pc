#!/usr/bin/env python3
"""Original-free Windows V1460 third ACK native same-process mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_ack_v1460 import inspect,diagnostic,ACK
from windows_success_dispatch_v1450 import DISPATCH
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import ALARM
from test_windows_success_dispatch_v1450 import SUCCESS as PREFIX,RFI

SUCCESS=PREFIX+ACK+b'\n'
FAULT=b'V1151_HELD_EPILOGUE_FAULT stage=8 reason=10 epilogue=3 reentry=9'

class WindowsThirdAckAudit(unittest.TestCase):
    def test_strict_same_process_ack_terminal_and_bounded_diagnostic(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,'V1460_WINDOWS_THIRD_ACK exit=zero '
                         'v1450_dispatch_prefix_valid=1 original_third_ack=1 '
                         'pi_cleared=1 boot_verified=0')
        self.assertEqual(ACK,
            b'V1167_THIRD_ACK original_w1c=1 next_label=1 token=3 no_response=1 '
            b'visits=48 entries=2 returns=1 reads=3 writes=1 saved_fields=38 '
            b'retired_transfer=1 pi_cleared=1 successor_executed=0 boot_verified=0')
        for line in (ACK,FAULT):
            self.assertTrue(diagnostic(line))
            self.assertFalse(diagnostic(line+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(ACK.replace(b'boot_verified=0',b'boot_verified=1')))
        self.assertFalse(diagnostic('not bytes'))

    def test_dispatch_proof_remains_when_ack_fails(self):
        failures=(
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (SUCCESS,-1,False,'exception'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (PREFIX+ACK+b'\n'+ACK+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'visits=48',b'visits=47')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'entries=2',b'entries=3')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'returns=1',b'returns=0')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'reads=3',b'reads=2')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'writes=1',b'writes=2')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'no_response=1',b'no_response=0')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'pi_cleared=1',b'pi_cleared=0')+b'\n',0,False,'zero'),
            (PREFIX+ACK.replace(b'successor_executed=0',b'successor_executed=1')+b'\n',0,False,'zero'),
            (PREFIX+b'V1167_EARLY\n'+ACK+b'\n',0,False,'zero'),
        )
        for raw,rc,timeout,status in failures:
            with self.subTest(tail=raw[-75:],rc=rc,timeout=timeout):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={status} v1450_dispatch_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_third_ack=0 pi_cleared=0 boot_verified=0'))

    def test_predecessor_cannot_be_forged_or_doubled(self):
        mutations=(
            SUCCESS.replace(DISPATCH,DISPATCH.replace(b'visits=153',b'visits=152')),
            SUCCESS.replace(RFI,RFI.replace(b'visits=82',b'visits=81')),
            SUCCESS.replace(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=7')),
            SUCCESS.replace(ALARM,ALARM.replace(b'token=3',b'token=2')),
            SUCCESS.replace(DISPATCH,DISPATCH+b'\n'+DISPATCH),
            SUCCESS.replace(DISPATCH,b'V1167_EARLY\n'+DISPATCH),
            SUCCESS.replace(DISPATCH,b'V1460_EARLY\n'+DISPATCH),
            ACK+b'\n',
        )
        for raw in mutations:
            with self.subTest(tail=raw[-60:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1450_dispatch_prefix_valid=0 ',row)

    def test_variable_original_callback_suffix_remains_valid(self):
        for count in (1,3,17,256):
            with self.subTest(count=count):
                marker=CALLBACK.replace(b'suffix_visits=2 ',
                    f'suffix_visits={count} '.encode('ascii'))
                self.assertTrue(inspect(SUCCESS.replace(CALLBACK,marker),0)[1])

    def test_source_owner_controls_and_previous_stage_identity(self):
        from prepare_windows_success_ack_v1460 import ACK_MODE
        from windows_full_build_v426 import build
        import inspect as introspect
        host=introspect.getsource(build)
        self.assertIn('owner_native_success_ack=False',host)
        self.assertIn("run_stage('success_ack_observer',",host)
        self.assertIn('prepare_windows_success_ack_v1460.py',host)
        self.assertIn("env['UNDERCOVER_V1167_THIRD_ACK']='1'",host)
        self.assertIn('V1460_EXPECT_ACK=1',host)
        self.assertIn('row,ok=inspect_success_ack(raw,rc',host)
        self.assertEqual(ACK_MODE,
                         '#define UNDERCOVER_V1167_PRIVATE_THIRD_ACK 1\n')
        native=(Path(__file__).with_name('wii_second_ack_live_v958.h')
                .read_text(encoding='utf-8'))
        self.assertIn('#error "Original V1460 third ACK compile activation missing"',native)
        for word in ('UNDERCOVER_V1158_PRIVATE_HELD_DISPATCH',
                     'UNDERCOVER_V1167_PRIVATE_THIRD_ACK'):
            self.assertIn('!defined('+word+')',native)
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1460-windows-ack-owner.yml').read_text(encoding='utf-8')
        for needle in ('needs: source-gates','test_windows_success_ack_v1460.py',
                       'test_v1169_third_ack.py',
                       "contains(github.event.head_commit.message, '[v1460-owner-run]')",
                       'cancel-in-progress: false','if: always()',
                       'Remove original inputs and generated code',
                       'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID'):
            self.assertIn(needle,flow)
        self.assertNotIn('upload-artifact',flow)


    def test_owner_installer_requires_composed_v1450_dispatch_identity(self):
        import tempfile
        from unittest.mock import patch
        import prepare_windows_success_ack_v1460 as owner
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            dest=root/'nWiiRuntime/include/undercover'
            dest.mkdir(parents=True)
            private=dest/'v958_private_second_ack.h'
            observed=[]
            def good_dispatch(dol,elf,out,host):
                observed.append('dispatch')
                private.write_text(owner.DISPATCH_MODE,encoding='utf-8')
                (dest/owner.EPILOGUE_WITNESS).write_bytes((host/owner.EPILOGUE_WITNESS).read_bytes())
            def good_ack(dol,elf,out,host):
                observed.append('ack')
                self.assertEqual(private.read_text(),owner.DISPATCH_MODE)
            with patch.object(owner,'preflight',return_value=None), \
                 patch.object(owner,'install_dispatch',side_effect=good_dispatch), \
                 patch.object(owner,'install_ack',side_effect=good_ack):
                owner.install(b'',b'',root)
            self.assertEqual(observed,['dispatch','ack'])
            for bad in ('',owner.DISPATCH_MODE*2,owner.ACK_MODE,
                        owner.DISPATCH_MODE+owner.ACK_MODE):
                with self.subTest(bad=bad):
                    private.write_text(bad,encoding='utf-8')
                    with self.assertRaisesRegex(ValueError,'Windows V1460 private identity'):
                        owner.validate_dispatch(root)
            private.unlink()
            with self.assertRaisesRegex(ValueError,'Windows V1460 private identity'):
                owner.validate_dispatch(root)
            with self.assertRaisesRegex(ValueError,'Windows V1460 original input size'):
                owner.install('not bytes',b'',root)
        self.assertIn('Windows V1460 private identity',owner.PUBLIC_REFUSALS)
        self.assertEqual(owner.public_reason(ValueError('guest-private details')),
                         'other')

    def test_inputs(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:40]),self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
