#!/usr/bin/env python3
"""V981 original-free chained Windows frontier audit and mutation tests."""
import unittest
from itertools import product
from windows_startup_scope_v434 import MAX_LOG
from windows_second_frontier_v981 import inspect,diagnostic,RESULT
from test_windows_second_time_v975 import sample as v975_sample

GOOD=(b'V981_TRANSFER_FRONTIER type=1 idle=1 queue_match=1 '
      b'callback_known=1 admitted=1 visits=13 token_preserved=1 '
      b'saved_fields=38 call_executed=0 boot_verified=0')
NOT_ADMITTED=GOOD.replace(b'queue_match=1',b'queue_match=0').replace(
    b'admitted=1',b'admitted=0')

def sample():
    return v975_sample()+GOOD+b'\n'

class WindowsSecondFrontier(unittest.TestCase):
    def test_strict_same_process_original_time_prefix(self):
        row,ok=inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('v975_prefix_valid=1 original_transfer_callsite=1',row)
        self.assertIn('admitted=1 visits=13 call_executed=0 boot_verified=0',row)
        row,ok=inspect(v975_sample()+NOT_ADMITTED+b'\n',0)
        self.assertTrue(ok,row)
        self.assertIn('admitted=0 visits=13',row)

    def test_exact_four_flag_admission_truth_table(self):
        # The original callsite may be reached with an unadmitted transfer.
        # Its flag census is still valid, but admission must match the
        # exact AND of type, idle, queue match, and callback identity.
        for flags in product((0,1), repeat=4):
            t,idl,q,cb=flags
            admitted=int(all(flags))
            marker=GOOD
            for key,v in (('type',t),('idle',idl),('queue_match',q),
                          ('callback_known',cb),('admitted',admitted)):
                marker=marker.replace((key+'=1').encode(),(key+'='+str(v)).encode())
            with self.subTest(flags=flags):
                row,ok=inspect(v975_sample()+marker+b'\n',0)
                self.assertTrue(ok,row)
                self.assertIn('admitted='+str(admitted),row)
                forged=marker.replace(
                    ('admitted='+str(admitted)).encode(),
                    ('admitted='+str(1-admitted)).encode())
                self.assertFalse(inspect(v975_sample()+forged+b'\n',0)[1])

    def test_forgery_duplicate_and_unwitnessed_call_rejected(self):
        good=sample()
        negatives=[
            v975_sample(),GOOD+b'\n',GOOD+b'\n'+v975_sample(),
            good+GOOD+b'\n',good+b'EXTRA_NATIVE_ACTIVITY\n',
            good.replace(GOOD,b'V981_TRANSFER_FRONTIER forged=1\n'+GOOD),
            good.replace(b'type=1',b'type=2'),
            good.replace(b'idle=1',b'idle=2'),
            good.replace(b'queue_match=1',b'queue_match=9'),
            good.replace(b'callback_known=1',b'callback_known=2'),
            good.replace(b'admitted=1',b'admitted=0'),
            good.replace(b'visits=13',b'visits=0'),
            good.replace(b'visits=13',b'visits=8193'),
            good.replace(b'token_preserved=1',b'token_preserved=0'),
            good.replace(b'saved_fields=38',b'saved_fields=37'),
            good.replace(b'call_executed=0',b'call_executed=1'),
            good.replace(b'boot_verified=0',b'boot_verified=1'),
            good.replace(GOOD,b'V958_ACK_INVALID kind=11 stage=4 reason=1 call_reason=0 visits=42\n'+GOOD),
            good.replace(GOOD,b'V1034_QUEUE_DETAIL mismatch_mask=0 slot_kind=1 arg_time_zero=1 queue_time_zero=1\n'+GOOD),
            good.replace(GOOD,b'V975_TIME_RESULT original_time=1 original_leaves=3 unchanged_msr=2 saved_fields=38 token_preserved=1 visits=13 handler_instruction_executed=0 boot_verified=0\n'+GOOD),
            good.replace(GOOD,b'V951_DISPATCH_EDGE n=5\n'+GOOD),
            good.replace(GOOD,b'V981_TRANSFER_FRONTIER bogus=1\n'+GOOD),
            good+ b'V1040_TRANSFER_ABI admission=1 timing_only=0 unchanged_slot=1 call_executed=0 boot_verified=0\n',
        ]
        for log in negatives:
            with self.subTest(tail=log[-115:]):
                self.assertFalse(inspect(log,0)[1])

    def test_cross_mode_records_cannot_be_ignored_before_frontier(self):
        # Do not accept a later frontier after a second, intervening phase
        # marker that is outside the expected V975 -> V981 sequence.
        for marker in (
            b'V960_WINDOWS_ACK exit=zero v954_prefix_valid=1',
            b'V970_POST_ACK_SEAM guard=1 saved_frame=1 depth=1 visits=57 boot_verified=0',
            b'V989_SHARED_TIME_RESULT original_time=1 leaves=3',
        ):
            with self.subTest(marker=marker[:16]):
                row,ok=inspect(sample().replace(GOOD,marker+b'\n'+GOOD),0)
                self.assertFalse(ok,row)
                self.assertIn('v975_prefix_valid=1',row)
                self.assertIn('original_transfer_callsite=0',row)

    def test_unrelated_future_markers_cannot_precede_transfer_callsite(self):
        from test_windows_second_time_v975 import RESULT as time
        for marker in (
            b'V993_WINDOWS_SHARED exit=zero original_shared_time=1',
            b'V1015_ERROR_HELPER_RETURN original_helper_return=1 no_response=1',
            b'V1021_ERROR_FRONTIER branch=4 visits=78',
            b'V1034_QUEUE_DETAIL mismatch_mask=0 slot_kind=1',
            b'V1037_QUEUE_HISTORY initial_mismatch=0 current_mismatch=0',
            b'V1040_TRANSFER_ABI admission=1 timing_only=0',
            b'V1240_ACK_STM_OPEN original_bridge=1',
            b'V1247_ACK_OPEN_VECTOR native_entry=1',
        ):
            with self.subTest(marker=marker[:16]):
                tail=v975_sample()+marker+b'\n'+GOOD+b'\n'
                row,ok=inspect(tail,0)
                self.assertFalse(ok,row)
                self.assertIn('v975_prefix_valid=1 original_transfer_callsite=0',row)
                early=v975_sample().replace(time,marker+b'\n'+time)+GOOD+b'\n'
                row,ok=inspect(early,0)
                self.assertFalse(ok,row)
                self.assertIn('v975_prefix_valid=0',row)

    def test_bad_exits_timeout_and_category_only_diagnostics(self):
        for rc in (1,126,-1073741819):
            row,ok=inspect(sample(),rc)
            self.assertFalse(ok)
            self.assertIn('v975_prefix_valid=1 original_transfer_callsite=0',row)
        self.assertFalse(inspect(sample(),0,True)[1])
        self.assertTrue(diagnostic(GOOD))
        self.assertTrue(diagnostic(b'V958_ACK_INVALID kind=11 stage=4 reason=2 call_reason=0 visits=42'))
        self.assertFalse(diagnostic(b'V958_ACK_INVALID kind=12 stage=4 reason=2 call_reason=0 visits=42'))
        self.assertFalse(diagnostic(b'V981_TRANSFER_FRONTIER private=1'))
        self.assertTrue(RESULT.fullmatch(GOOD))
        for args in (('str',0,False),(b'',1.0,False),(b'',0,'false'),
                     (b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
