#!/usr/bin/env python3
"""Mutation tests for the owner-original successful-response SI return."""
import unittest

import windows_success_third_v1400 as a
from audit_v1031_third_transfer import RESULT as THIRD
from test_windows_success_transfer_abi import sample as v1040_success
from test_windows_transfer_abi_v1040 import DETAIL,HISTORY,ABI,NOT_ADMITTED
from windows_startup_scope_v434 import MAX_LOG


def sample(d=DETAIL,h=HISTORY,f=NOT_ADMITTED,abi=ABI,terminal=THIRD):
    return v1040_success(d,h,f,abi)+terminal+b'\n'


class OwnerSuccessThird(unittest.TestCase):
    def test_strict_original_third_return_after_successful_original_prefix(self):
        row,ok=a.inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1400_WINDOWS_SUCCESS_THIRD exit=zero v1040_success_prefix_valid=1 '
            'mismatch_mask=192 original_transfer_return=1 visits=105 boot_verified=0')
        for mask in (64,128):
            d=DETAIL.replace(b'192',str(mask).encode())
            h=HISTORY.replace(b'192',str(mask).encode())
            self.assertTrue(a.inspect(sample(d,h),0)[1])
        self.assertTrue(a.diagnostic(THIRD))
        self.assertFalse(a.diagnostic(THIRD+b' unexpected=1'))

    def test_no_promoting_admission_without_actual_original_return(self):
        raw=sample()
        negatives=(
            v1040_success(),raw+THIRD+b'\n',
            raw+b'UNRECOGNIZED_HOST_ACTIVITY\n',
            raw.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=1 token=3 pending=0 visits=21 '
                b'entries=4 returns=4 reads=1 writes=3 saved_fields=38 '
                b'handler_instruction_executed=0 boot_verified=0'),
            raw.replace(b'token=3',b'token=2'),
            raw.replace(b'visits=105',b'visits=104'),
            raw.replace(b'entries=5',b'entries=4'),
            raw.replace(b'returns=5',b'returns=4'),
            raw.replace(b'reads=2',b'reads=1'),
            raw.replace(b'writes=3',b'writes=2'),
            raw.replace(b'pending=0',b'pending=1'),
            raw.replace(b'boot_verified=0',b'boot_verified=1'),
            raw.replace(THIRD,THIRD+b'\nV1400_OTHER_STAGE'),
            raw.replace(b'queue_changed=0',b'queue_changed=1'),
            sample(DETAIL,HISTORY,NOT_ADMITTED,
                ABI.replace(b'admission=2 timing_only=1',
                            b'admission=0 timing_only=0')),
            sample(DETAIL,HISTORY,NOT_ADMITTED,
                ABI.replace(b'unchanged_slot=1',b'unchanged_slot=0')),
            sample(DETAIL.replace(b'queue_time_zero=0',b'queue_time_zero=1').replace(
                b'arg_time_zero=0',b'arg_time_zero=1')),
        )
        for bad in negatives:
            with self.subTest(tail=bad[-120:]):
                self.assertFalse(a.inspect(bad,0)[1])
        self.assertFalse(a.inspect(raw,126)[1])
        self.assertFalse(a.inspect(raw,0,True)[1])
        for invalid in (('str',0,False),(b'',0,'false'),(b'',1.0,False),
                        (b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                a.inspect(*invalid)


if __name__=='__main__':
    unittest.main()
