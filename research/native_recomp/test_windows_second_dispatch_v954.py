#!/usr/bin/env python3
"""Original-free Windows V954 dispatcher audit mutation tests."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_second_dispatch_v954 import inspect,diagnostic,BEGIN,EDGES
from test_windows_second_vector_v949 import sample as v949_sample

RESULT=(b'V951_DISPATCH_RESULT original_dispatcher=1 original_leaves=4 '
        b'pi_reads=1 handler_entry=1 saved_fields=38 visits=154 '
        b'device_held=1 handler_instruction_executed=0 boot_verified=0')
def sample():
    return v949_sample()+b'\n'.join((BEGIN,*EDGES,RESULT))+b'\n'

class WindowsSecondDispatcherAudit(unittest.TestCase):
    def test_strict_windows_rfi_vector_and_dispatch(self):
        row,ok=inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('v949_prefix_valid=1 original_dispatcher=1 handler_entry=1',row)
        self.assertIn('visits=154 handler_instruction_executed=0 boot_verified=0',row)
    def test_partial_or_fabricated_dispatcher_is_rejected(self):
        valid=sample()
        negatives=[
            v949_sample(),
            b'\n'.join((BEGIN,*EDGES,RESULT))+b'\n',
            valid+RESULT+b'\n',
            valid+b'EXTRA_NATIVE_ACTIVITY\n',
            valid.replace(EDGES[1],EDGES[2]),
            valid.replace(EDGES[3],b'V951_DISPATCH_EDGE n=9'),
            valid.replace(BEGIN,b'V951_DISPATCH_BEGIN captured_context=0 held_token=1'),
            valid.replace(b'visits=154',b'visits=0'),
            valid.replace(b'visits=154',b'visits=2049'),
            valid.replace(b'handler_entry=1',b'handler_entry=0'),
            valid.replace(b'handler_instruction_executed=0',b'handler_instruction_executed=1'),
            valid.replace(b'boot_verified=0',b'boot_verified=1'),
            BEGIN+b'\n'+valid,
            valid.replace(RESULT,b'V951_DISPATCH_INVALID kind=1 stage=2 reason=1 visits=52\n'+RESULT),
            valid.replace(RESULT,b'V939_SECOND_TRAMPOLINE original_vector=1 partial_context=1\n'+RESULT),
        ]
        for log in negatives:
            with self.subTest(tail=log[-100:]):
                self.assertFalse(inspect(log,0)[1])
    def test_exit_timeout_diagnostics_and_types(self):
        for rc in (1,126,-1073741819):
            row,ok=inspect(sample(),rc)
            self.assertFalse(ok)
            self.assertIn('v949_prefix_valid=1',row)
        self.assertFalse(inspect(sample(),0,True)[1])
        self.assertTrue(diagnostic(RESULT))
        self.assertTrue(diagnostic(EDGES[0]))
        self.assertTrue(diagnostic(b'V951_DISPATCH_INVALID kind=1 stage=2 reason=1 visits=52'))
        self.assertFalse(diagnostic(b'V951_DISPATCH_INVALID kind=9 stage=2 reason=1 visits=52'))
        for args in (('str',0,False),(b'',1.0,False),(b'',0,'false'),(b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*args)
if __name__=='__main__':
    unittest.main()
