#!/usr/bin/env python3
"""Original-free Windows V949 audit mutation tests."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_second_vector_v949 import inspect,diagnostic,TRAMP
from test_windows_native_rfi_audit_v926 import sample as rfi_sample

RESULT=(b'V939_SECOND_RESULT original_vector=1 original_trampoline=1 '
        b'saved_fields=38 vector_visits=31 trampoline_visits=20 '
        b'second_dispatcher_entry=1 device_held=1 '
        b'dispatcher_instruction_executed=0 boot_verified=0')

def sample():
    return rfi_sample() + TRAMP+b'\n'+RESULT+b'\n'

class WindowsSecondVectorAudit(unittest.TestCase):
    def test_strict_real_rfi_and_second_trampoline(self):
        for changed in (True,False):
            log=rfi_sample(changed)+TRAMP+b'\n'+RESULT+b'\n'
            row,ok=inspect(log,0)
            self.assertTrue(ok,row)
            self.assertIn('rfi_prefix_valid=1 second_vector=1 original_trampoline=1',row)
            self.assertIn('saved_fields=38 vector_visits=31 trampoline_visits=20',row)
            self.assertIn('dispatcher_instruction_executed=0 boot_verified=0',row)

    def test_partial_or_fabricated_trampoline_is_never_success(self):
        valid=sample()
        negatives=[
            rfi_sample(),
            RESULT+b'\n',
            TRAMP+b'\n'+RESULT+b'\n',
            valid+RESULT+b'\n',
            valid+TRAMP+b'\n',
            rfi_sample()+RESULT+b'\n',
            rfi_sample()+RESULT+b'\n'+TRAMP+b'\n',
            valid.replace(TRAMP,b'V939_SECOND_TRAMPOLINE original_vector=0 partial_context=1'),
            valid.replace(b'saved_fields=38',b'saved_fields=37'),
            valid.replace(b'vector_visits=31',b'vector_visits=0'),
            valid.replace(b'vector_visits=31',b'vector_visits=129'),
            valid.replace(b'trampoline_visits=20',b'trampoline_visits=129'),
            valid.replace(b'second_dispatcher_entry=1',b'second_dispatcher_entry=0'),
            valid.replace(b'dispatcher_instruction_executed=0',
                          b'dispatcher_instruction_executed=1'),
            valid.replace(b'boot_verified=0',b'boot_verified=1'),
            TRAMP+b'\n'+rfi_sample()+TRAMP+b'\n'+RESULT+b'\n',
            valid+b'EXTRA_NATIVE_ACTIVITY\n',
        ]
        for log in negatives:
            with self.subTest(tail=log[-85:]):
                self.assertFalse(inspect(log,0)[1])

    def test_exit_and_timeout_fail_closed(self):
        for rc in (1,126,-1073741819):
            row,ok=inspect(sample(),rc)
            self.assertFalse(ok)
            self.assertIn('rfi_prefix_valid=1',row)
            self.assertIn('second_vector=0 original_trampoline=0',row)
        self.assertFalse(inspect(sample(),0,True)[1])

    def test_diagnostics_and_input_contract(self):
        self.assertTrue(diagnostic(
            b'V939_SECOND_INVALID kind=3 reason=2 stage=2 '
            b'vector=31 trampoline=20 gpr_mask=63 special_mask=38'
        ))
        self.assertTrue(diagnostic(
            b'V922_IRQ_RETURN_INVALID kind=4 reason=0 stage=3 visits=86'
        ))
        for line in (
            b'V939_SECOND_INVALID kind=9 reason=2 stage=2 vector=3 '
            b'trampoline=2 gpr_mask=0 special_mask=0',
            b'V939_SECOND_RESULT saved_fields=38',
            b'V939_SECOND_INVALID kind=1 reason=0 stage=0 '
            b'vector=0 trampoline=0 gpr_mask=0 special_mask=0 secret=1',
        ):
            self.assertFalse(diagnostic(line))
        for args in (
            ('str',0,False), (b'',1.0,False), (b'',0,'false'),
            (b'x'*(MAX_LOG+1),0,False),
        ):
            with self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
