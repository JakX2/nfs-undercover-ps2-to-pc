#!/usr/bin/env python3
"""Mutation tests for the Windows V960 chained owner-original ACK audit."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_second_ack_v960 import inspect,diagnostic,BEGIN
from test_windows_second_dispatch_v954 import sample as v954_sample

RESULT=(b'V958_ACK_RESULT original_w1c=1 next_label=1 saved_fields=38 '
        b'token_preserved=1 visits=152 reads=2 writes=1 boot_verified=0')

def sample():
    return v954_sample()+BEGIN+b'\n'+RESULT+b'\n'

class WindowsSecondAckAudit(unittest.TestCase):
    def test_strict_original_windows_complete_prefix(self):
        row,ok=inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('v954_prefix_valid=1 original_w1c=1 next_label=1',row)
        self.assertIn('saved_fields=38 token_preserved=1 visits=152 reads=2 writes=1',row)

    def test_forgery_reordering_duplicate_and_overrun_rejected(self):
        good=sample()
        negatives=[
            v954_sample(),
            BEGIN+b'\n'+RESULT+b'\n',
            good+RESULT+b'\n',
            good+b'EXTRA_NATIVE_ACTIVITY\n',
            v954_sample()+RESULT+b'\n'+BEGIN+b'\n',
            good.replace(BEGIN,b'V958_ACK_BEGIN original_handler=0 exclusive_device=1'),
            good.replace(b'original_w1c=1',b'original_w1c=0'),
            good.replace(b'next_label=1',b'next_label=0'),
            good.replace(b'saved_fields=38',b'saved_fields=37'),
            good.replace(b'token_preserved=1',b'token_preserved=0'),
            good.replace(b'visits=152',b'visits=8193'),
            good.replace(b'reads=2',b'reads=0'),
            good.replace(b'writes=1',b'writes=0'),
            good.replace(b'boot_verified=0',b'boot_verified=1'),
            BEGIN+b'\n'+good,
            good.replace(RESULT,b'V958_ACK_INVALID kind=3 stage=2 reason=4 call_reason=0 visits=91\n'+RESULT),
            good.replace(RESULT,b'V951_DISPATCH_EDGE n=5\n'+RESULT),
        ]
        for log in negatives:
            with self.subTest(tail=log[-100:]):
                self.assertFalse(inspect(log,0)[1])

    def test_failure_diagnostics_and_input_contract(self):
        for rc in (1,126,-1073741819):
            row,ok=inspect(sample(),rc)
            self.assertFalse(ok)
            self.assertIn('v954_prefix_valid=1 original_w1c=0',row)
        self.assertFalse(inspect(sample(),0,True)[1])
        self.assertTrue(diagnostic(RESULT))
        self.assertTrue(diagnostic(BEGIN))
        self.assertTrue(diagnostic(b'V958_ACK_INVALID kind=3 stage=2 reason=4 call_reason=0 visits=91'))
        self.assertFalse(diagnostic(b'V958_ACK_INVALID kind=9 stage=2 reason=4 call_reason=0 visits=91'))
        for args in (('str',0,False),(b'',1.0,False),(b'',0,'false'),(b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
