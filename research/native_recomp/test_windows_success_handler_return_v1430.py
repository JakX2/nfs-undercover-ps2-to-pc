#!/usr/bin/env python3
"""Original-free Windows V1430 same-process full SI-handler return mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_handler_return_v1430 import (
    inspect, diagnostic, SUFFIX, CALLBACK_RETURN, HANDLER, HANDLER_RETURN,
)
from test_windows_success_suffix_v1422 import SUCCESS as PREFIX
from windows_success_wireless_return_v1421 import WIRELESS

SUCCESS=PREFIX+CALLBACK_RETURN+b'\n'+HANDLER+b'\n'+HANDLER_RETURN+b'\n'
FAULT=b'V1145_POSTALARM_HANDLER_RETURN_FAULT route=28 witness=3 native=1 stage=16'

class WindowsOriginalHandlerReturn(unittest.TestCase):
    def test_exact_original_return_chain_and_public_diagnostics(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,'V1430_WINDOWS_HANDLER_RETURN exit=zero '
                         'v1422_suffix_prefix_valid=1 original_callback_return=1 '
                         'original_si_handler_return=1 '
                         'dispatcher_instruction_executed=0 boot_verified=0')
        self.assertEqual(CALLBACK_RETURN,
            b'V1132_POSTALARM_RETURN original_restore=1 original_return=1 visits=12 '
            b'token=3 held=1 saved_fields=38 handler_instruction_executed=0 boot_verified=0')
        self.assertEqual(HANDLER,
            b'V1139_POSTALARM_HANDLER ordinal=12 branch_taken=1 visits=20 stores=0 '
            b'status_reads=1 status_writes=1 token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0')
        self.assertEqual(HANDLER_RETURN,
            b'V1145_POSTALARM_HANDLER_RETURN original_restore=1 original_return=1 '
            b'visits=21 restored_gprs=15 token=3 held=1 saved_fields=38 '
            b'dispatcher_instruction_executed=0 boot_verified=0')
        for line in (CALLBACK_RETURN,HANDLER,HANDLER_RETURN,FAULT):
            self.assertTrue(diagnostic(line))
            self.assertFalse(diagnostic(line+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic('not bytes'))

    def test_original_suffix_survives_later_failure_without_handler_claim(self):
        for raw,rc,timeout,status in (
            (PREFIX,0,False,'zero'),
            (PREFIX+CALLBACK_RETURN+b'\n',0,False,'zero'),
            (PREFIX+CALLBACK_RETURN+b'\n'+HANDLER+b'\n',0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,1,False,'other'),(SUCCESS,-1,False,'exception'),
            (SUCCESS,0xc0000005,False,'exception'),(SUCCESS,0,True,'timeout'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (SUCCESS+HANDLER_RETURN+b'\n',0,False,'zero'),
            (PREFIX+HANDLER+b'\n'+CALLBACK_RETURN+b'\n'+HANDLER_RETURN+b'\n',0,False,'zero'),
            (PREFIX+CALLBACK_RETURN+b'\n'+HANDLER_RETURN+b'\n',0,False,'zero'),
            # Target the post-suffix record, not coincidental identical fields in the authenticated prefix.
            (SUCCESS.replace(CALLBACK_RETURN,CALLBACK_RETURN.replace(b'visits=12',b'visits=11')),0,False,'zero'),
            (SUCCESS.replace(b'visits=20',b'visits=19'),0,False,'zero'),
            (SUCCESS.replace(b'visits=21',b'visits=20'),0,False,'zero'),
            (SUCCESS.replace(b'restored_gprs=15',b'restored_gprs=14'),0,False,'zero'),
            (SUCCESS.replace(b'branch_taken=1',b'branch_taken=0'),0,False,'zero'),
            (SUCCESS.replace(b'status_reads=1',b'status_reads=0'),0,False,'zero'),
            (SUCCESS.replace(b'status_writes=1',b'status_writes=0'),0,False,'zero'),
            (SUCCESS.replace(HANDLER_RETURN,HANDLER_RETURN.replace(b'dispatcher_instruction_executed=0',b'dispatcher_instruction_executed=1')),0,False,'zero'),
        ):
            with self.subTest(status=status,tail=raw[-70:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={status} v1422_suffix_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_callback_return=0 original_si_handler_return=0 '
                    'dispatcher_instruction_executed=0 boot_verified=0'),row)

    def test_forged_predecessors_and_early_original_return_rejected(self):
        for raw in (
            SUCCESS.replace(SUFFIX,SUFFIX.replace(b'visits=37',b'visits=36')),
            SUCCESS.replace(WIRELESS,WIRELESS.replace(b'stores=12',b'stores=1')),
            SUCCESS.replace(SUFFIX,CALLBACK_RETURN+b'\n'+SUFFIX),
            SUCCESS.replace(SUFFIX,b'V1132_EARLY\n'+SUFFIX),
            SUCCESS.replace(SUFFIX,b'V1139_EARLY\n'+SUFFIX),
            SUCCESS.replace(SUFFIX,b'V1145_EARLY\n'+SUFFIX),
            SUCCESS.replace(SUFFIX,b'V1430_EARLY\n'+SUFFIX),
            SUCCESS.replace(SUFFIX,SUFFIX+b'\n'+SUFFIX),
            CALLBACK_RETURN+b'\n'+HANDLER+b'\n'+HANDLER_RETURN+b'\n',
        ):
            with self.subTest(tail=raw[-80:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1422_suffix_prefix_valid=0 ',row)

    def test_original_free_owner_source_contract(self):
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1430-windows-handler-owner.yml').read_text(encoding='utf-8')
        for marker in ('os: [windows-2022, ubuntu-latest]',
                       'test_windows_success_handler_return_v1430.py',
                       'test_windows_success_handler_owner_build_v1430.py',
                       'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            self.assertIn(marker,flow)

    def test_input_contract(self):
        for values in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                       (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(values)[:45]),self.assertRaises(ValueError):
                inspect(*values)

if __name__=='__main__':
    unittest.main()
