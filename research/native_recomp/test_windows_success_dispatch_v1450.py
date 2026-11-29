#!/usr/bin/env python3
"""Original-free Windows V1450 same-process real third dispatcher mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_dispatch_v1450 import inspect,diagnostic,VECTOR,DISPATCH
from test_windows_success_rfi_v1440 import SUCCESS as PREFIX,RFI
from windows_success_handler_return_v1430 import HANDLER_RETURN

SUCCESS=PREFIX+DISPATCH+b'\n'
FAULT=b'V1151_HELD_EPILOGUE_FAULT stage=6 reason=7 epilogue=3 reentry=9'

class WindowsThirdDispatchAudit(unittest.TestCase):
    def test_exact_owner_dispatcher_census(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,'V1450_WINDOWS_THIRD_DISPATCH exit=zero '
                         'v1440_rfi_prefix_valid=1 original_third_dispatcher=1 '
                         'third_handler_instruction_executed=0 boot_verified=0')
        self.assertEqual(DISPATCH,
            b'V1158_HELD_DISPATCH original_dispatcher=1 original_leaves=4 '
            b'original_indirect=1 visits=153 entries=5 pi_reads=2 polls=10 '
            b'token=3 held=1 saved_fields=38 handler_instruction_executed=0 boot_verified=0')
        for line in (DISPATCH,FAULT):
            self.assertTrue(diagnostic(line))
            self.assertFalse(diagnostic(line+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V1450_WINDOWS_THIRD_DISPATCH original_third_dispatcher=1'))
        self.assertFalse(diagnostic('str'))

    def test_rfi_predecessor_cannot_be_substituted_for_dispatch_execution(self):
        for raw,rc,timeout,status in (
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,1,False,'other'),
            (SUCCESS,-1,False,'exception'),
            (SUCCESS,0xc0000005,False,'exception'),
            (SUCCESS,0,True,'timeout'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (SUCCESS+DISPATCH+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'visits=153',b'visits=152')+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'entries=5',b'entries=4')+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'pi_reads=2',b'pi_reads=3')+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'polls=10',b'polls=9')+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'token=3',b'token=2')+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'handler_instruction_executed=0',b'handler_instruction_executed=1')+b'\n',0,False,'zero'),
            (PREFIX+DISPATCH.replace(b'boot_verified=0',b'boot_verified=1')+b'\n',0,False,'zero'),
        ):
            with self.subTest(status=status,tail=raw[-65:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={status} v1440_rfi_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_third_dispatcher=0 third_handler_instruction_executed=0 boot_verified=0'),row)

    def test_forged_predecessors_and_premature_dispatch_are_rejected(self):
        for raw in (
            SUCCESS.replace(RFI,RFI.replace(b'visits=82',b'visits=81')),
            SUCCESS.replace(VECTOR,VECTOR.replace(b'vector_visits=34',b'vector_visits=35')),
            SUCCESS.replace(HANDLER_RETURN,HANDLER_RETURN.replace(b'restored_gprs=15',b'restored_gprs=14')),
            SUCCESS.replace(VECTOR,VECTOR+b'\n'+VECTOR),
            SUCCESS.replace(VECTOR,b'V1158_EARLY\n'+VECTOR),
            SUCCESS.replace(VECTOR,b'V1163_EARLY\n'+VECTOR),
            SUCCESS.replace(VECTOR,b'V1450_EARLY\n'+VECTOR),
            DISPATCH+b'\n',
        ):
            with self.subTest(tail=raw[-75:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1440_rfi_prefix_valid=0 ',row)

    def test_private_workflow_source_only_by_default(self):
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1450-windows-dispatch-owner.yml').read_text(encoding='utf-8')
        for marker in ('os: [windows-2022, ubuntu-latest]',
                       'test_windows_success_dispatch_v1450.py',
                       'test_windows_success_dispatch_owner_build_v1450.py',
                       'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            self.assertIn(marker,flow)

    def test_input_contract(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:40]),self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
