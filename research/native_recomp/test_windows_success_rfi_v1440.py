#!/usr/bin/env python3
"""Original-free Windows V1440 same-process real RFI and vector mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_rfi_v1440 import (
    inspect,diagnostic,RFI,VECTOR,HANDLER_RETURN,
)
from test_windows_success_handler_return_v1430 import SUCCESS as PREFIX
from windows_success_suffix_v1422 import SUFFIX

SUCCESS=PREFIX+RFI+b'\n'+VECTOR+b'\n'
FAULT=b'V1151_HELD_EPILOGUE_FAULT stage=4 reason=2 epilogue=3 reentry=9'

class WindowsThirdRfiAudit(unittest.TestCase):
    def test_exact_original_rfi_vector_and_public_diagnostics(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,'V1440_WINDOWS_THIRD_RFI exit=zero '
                         'v1430_handler_prefix_valid=1 original_third_rfi=1 '
                         'original_vector_join=1 resumed_instruction_executed=0 boot_verified=0')
        self.assertEqual(RFI,b'V1151_HELD_PENDING_RFI native_rfi=1 pending_exception=1 '
                             b'visits=82 token=3 held=1 resumed_instruction_executed=0 boot_verified=0')
        self.assertEqual(VECTOR,b'V1151_HELD_VECTOR_JOIN original_vector=1 original_trampoline=1 '
                                b'saved_fields=38 vector_visits=34 trampoline_visits=20 token=3 held=1 '
                                b'dispatcher_instruction_executed=0 boot_verified=0')
        for line in (RFI,VECTOR,FAULT):
            self.assertTrue(diagnostic(line))
            self.assertFalse(diagnostic(line+b' guest_pc=0x80000000'))
        for malformed in (b'V1151_HELD_EPILOGUE_FAULT stage=9 reason=2 epilogue=3 reentry=9',
                          b'V1151_HELD_EPILOGUE_FAULT stage=4 reason=8 epilogue=3 reentry=9',
                          b'V1440_WINDOWS_THIRD_RFI original_third_rfi=1','str'):
            self.assertFalse(diagnostic(malformed))

    def test_preserve_original_handler_but_never_fake_third_rfi(self):
        cases=(
            (PREFIX,0,False,'zero'),
            (PREFIX+RFI+b'\n',0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,1,False,'other'),
            (SUCCESS,-1,False,'exception'),
            (SUCCESS,0xc0000005,False,'exception'),
            (SUCCESS,0,True,'timeout'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (SUCCESS+VECTOR+b'\n',0,False,'zero'),
            (PREFIX+VECTOR+b'\n'+RFI+b'\n',0,False,'zero'),
            (PREFIX+RFI.replace(b'visits=82',b'visits=81')+b'\n'+VECTOR+b'\n',0,False,'zero'),
            (PREFIX+RFI.replace(b'native_rfi=1',b'native_rfi=0')+b'\n'+VECTOR+b'\n',0,False,'zero'),
            (PREFIX+RFI.replace(b'token=3',b'token=2')+b'\n'+VECTOR+b'\n',0,False,'zero'),
            (PREFIX+RFI.replace(b'boot_verified=0',b'boot_verified=1')+b'\n'+VECTOR+b'\n',0,False,'zero'),
            (PREFIX+RFI+b'\n'+VECTOR.replace(b'vector_visits=34',b'vector_visits=35')+b'\n',0,False,'zero'),
            (PREFIX+RFI+b'\n'+VECTOR.replace(b'trampoline_visits=20',b'trampoline_visits=19')+b'\n',0,False,'zero'),
            (PREFIX+RFI+b'\n'+VECTOR.replace(b'dispatcher_instruction_executed=0',b'dispatcher_instruction_executed=1')+b'\n',0,False,'zero'),
        )
        for raw,rc,timeout,status in cases:
            with self.subTest(status=status,tail=raw[-70:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={status} v1430_handler_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_third_rfi=0 original_vector_join=0 '
                    'resumed_instruction_executed=0 boot_verified=0'),row)

    def test_mutated_predecessor_and_early_vector_rejected(self):
        for raw in (
            SUCCESS.replace(SUFFIX,SUFFIX.replace(b'visits=37',b'visits=36')),
            SUCCESS.replace(HANDLER_RETURN,HANDLER_RETURN.replace(b'restored_gprs=15',b'restored_gprs=14')),
            SUCCESS.replace(HANDLER_RETURN,b'V1151_EARLY\n'+HANDLER_RETURN),
            SUCCESS.replace(HANDLER_RETURN,b'V1156_EARLY\n'+HANDLER_RETURN),
            SUCCESS.replace(HANDLER_RETURN,b'V1440_EARLY\n'+HANDLER_RETURN),
            SUCCESS.replace(HANDLER_RETURN,HANDLER_RETURN+b'\n'+HANDLER_RETURN),
            RFI+b'\n'+VECTOR+b'\n',
        ):
            with self.subTest(tail=raw[-65:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1430_handler_prefix_valid=0 ',row)

    def test_source_ci_is_private_default_off(self):
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1440-windows-rfi-owner.yml').read_text(encoding='utf-8')
        for required in ('os: [windows-2022, ubuntu-latest]',
                         'test_windows_success_rfi_v1440.py',
                         'test_windows_success_rfi_owner_build_v1440.py',
                         'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            self.assertIn(required,flow)

    def test_input_contract(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:40]),self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
