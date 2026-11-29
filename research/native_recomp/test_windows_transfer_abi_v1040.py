#!/usr/bin/env python3
"""V1040 original-free Windows SI queue history, tail-only ABI and mutations."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_transfer_abi_v1040 import inspect, diagnostic
from test_windows_second_time_v975 import sample as v975_sample
from test_windows_second_frontier_v981 import GOOD, NOT_ADMITTED

DETAIL=(b'V1034_QUEUE_DETAIL mismatch_mask=192 slot_kind=1 '
        b'arg_time_zero=0 queue_time_zero=0')
HISTORY=(b'V1037_QUEUE_HISTORY initial_mismatch=192 current_mismatch=192 '
         b'changed=0 initial_slot_kind=1 samples=24')
ABI=(b'V1040_TRANSFER_ABI admission=2 timing_only=1 unchanged_slot=1 '
     b'call_executed=0 boot_verified=0')


def sample(d=DETAIL,h=HISTORY,f=NOT_ADMITTED,a=ABI):
    return v975_sample()+b'\n'.join((d,h,f,a))+b'\n'


class WindowsTransferAbi(unittest.TestCase):
    def test_each_mismatch_transition_requires_a_changed_word(self):
        d=DETAIL.replace(b'mismatch_mask=192',b'mismatch_mask=0')
        h=HISTORY.replace(b'current_mismatch=192',b'current_mismatch=0')
        a=ABI.replace(b'admission=2 timing_only=1 unchanged_slot=1',
                      b'admission=1 timing_only=0 unchanged_slot=0')
        for changed in (1,2,64,128):
            with self.subTest(changed=changed):
                self.assertFalse(inspect(sample(d,h.replace(b'changed=0',f'changed={changed}'.encode()),GOOD,a),0)[1])
        # A real timing-word update can produce a final full match.
        for changed in (192,194):
            self.assertTrue(inspect(sample(d,h.replace(b'changed=0',f'changed={changed}'.encode()),GOOD,a),0)[1])
        d=DETAIL.replace(b'mismatch_mask=192',b'mismatch_mask=193').replace(b'slot_kind=1',b'slot_kind=2')
        h=HISTORY.replace(b'192',b'193').replace(b'initial_slot_kind=1',b'initial_slot_kind=0')
        a=ABI.replace(b'admission=2 timing_only=1 unchanged_slot=1',
                      b'admission=0 timing_only=0 unchanged_slot=0')
        self.assertFalse(inspect(sample(d,h,NOT_ADMITTED,a),0)[1])
        self.assertTrue(inspect(sample(d,h.replace(b'changed=0',b'changed=1'),NOT_ADMITTED,a),0)[1])
        self.assertTrue(inspect(sample(d,h.replace(b'initial_slot_kind=0',b'initial_slot_kind=2'),NOT_ADMITTED,a),0)[1])

    def test_timing_tail_is_a_classification_not_transfer_execution(self):
        row,ok=inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('v975_prefix_valid=1 original_transfer_callsite=1',row)
        self.assertIn('mismatch_mask=192 queue_changed=0 admission=2 timing_only=1',row)
        self.assertIn('call_executed=0 boot_verified=0',row)

    def test_legacy_and_invalid_non_tail_queue(self):
        d0=DETAIL.replace(b'mismatch_mask=192',b'mismatch_mask=0')
        h0=HISTORY.replace(b'initial_mismatch=192 current_mismatch=192',
                           b'initial_mismatch=0 current_mismatch=0')
        a1=ABI.replace(b'admission=2 timing_only=1',b'admission=1 timing_only=0')
        self.assertTrue(inspect(sample(d0,h0,GOOD,a1),0)[1])
        d1=DETAIL.replace(b'mismatch_mask=192',b'mismatch_mask=2')
        h1=HISTORY.replace(b'initial_mismatch=192 current_mismatch=192',
                           b'initial_mismatch=2 current_mismatch=2')
        a0=ABI.replace(b'admission=2 timing_only=1',b'admission=0 timing_only=0')
        self.assertTrue(inspect(sample(d1,h1,NOT_ADMITTED,a0),0)[1])
        for bad in (
            sample(DETAIL,HISTORY,NOT_ADMITTED,a1),
            sample(d1,h1,NOT_ADMITTED,a1),
            sample(DETAIL.replace(b'slot_kind=1',b'slot_kind=2')),
            sample(DETAIL,HISTORY.replace(b'changed=0',b'changed=1')),
            sample(DETAIL,HISTORY.replace(b'initial_slot_kind=1',b'initial_slot_kind=0')),
            sample(DETAIL,HISTORY.replace(b'initial_mismatch=192',b'initial_mismatch=64')),
        ):
            self.assertFalse(inspect(bad,0)[1])

    def test_occupied_slot_masks_and_time_zeros_are_self_consistent(self):
        # A first-word mismatch cannot have a slot whose first word is
        # channel; initial and current history must obey the same rule.
        for change in (
            lambda d,h:(d.replace(b'mismatch_mask=192',b'mismatch_mask=193'),h),
            lambda d,h:(d,h.replace(b'initial_mismatch=192',b'initial_mismatch=193')),
            lambda d,h:(d.replace(b'slot_kind=1',b'slot_kind=0'),h),
            lambda d,h:(d,h.replace(b'initial_slot_kind=1',b'initial_slot_kind=0')),
            lambda d,h:(d.replace(b'arg_time_zero=0 queue_time_zero=0',
                                  b'arg_time_zero=1 queue_time_zero=1'),h),
            lambda d,h:(d,h.replace(b'initial_mismatch=192',b'initial_mismatch=64')),
        ):
            d,h=change(DETAIL,HISTORY)
            with self.subTest(detail=d,history=h):
                self.assertFalse(inspect(sample(d,h),0)[1])

        # An exact queue match also requires matching timing-zero
        # summaries, independently of its admission category.
        d0=DETAIL.replace(b'mismatch_mask=192',b'mismatch_mask=0')
        h0=HISTORY.replace(b'initial_mismatch=192 current_mismatch=192',
                           b'initial_mismatch=0 current_mismatch=0')
        a1=ABI.replace(b'admission=2 timing_only=1',b'admission=1 timing_only=0')
        self.assertTrue(inspect(sample(d0,h0,GOOD,a1),0)[1])
        inconsistent=d0.replace(b'arg_time_zero=0 queue_time_zero=0',
                                b'arg_time_zero=1 queue_time_zero=0')
        self.assertFalse(inspect(sample(inconsistent,h0,GOOD,a1),0)[1])

    def test_duplicate_reordered_forged_and_early_markers(self):
        good=sample()
        negatives=(
            v975_sample(),GOOD+b'\n',good+ABI+b'\n',
            good+b'EXTRA_NATIVE_ACTIVITY\n',
            good.replace(DETAIL,DETAIL+b'\n'+DETAIL),
            good.replace(HISTORY,HISTORY+b'\n'+HISTORY),
            good.replace(ABI,ABI+b'\n'+ABI),
            good.replace(DETAIL+b'\n'+HISTORY,HISTORY+b'\n'+DETAIL),
            good.replace(b'mismatch_mask=192',b'mismatch_mask=256'),
            good.replace(b'current_mismatch=192',b'current_mismatch=191'),
            good.replace(b'samples=24',b'samples=0'),
            good.replace(b'samples=24',b'samples=8193'),
            good.replace(b'admission=2',b'admission=1'),
            good.replace(b'timing_only=1',b'timing_only=0'),
            good.replace(b'unchanged_slot=1',b'unchanged_slot=0'),
            good.replace(b'call_executed=0',b'call_executed=1'),
            good.replace(b'boot_verified=0',b'boot_verified=1'),
            good.replace(DETAIL,b'GUEST_NATIVE_ACTIVITY\n'+DETAIL),
            v975_sample().replace(
                b'V975_TIME_RESULT',DETAIL+b'\nV975_TIME_RESULT'
            )+b'\n'.join((DETAIL,HISTORY,NOT_ADMITTED,ABI))+b'\n',
        )
        for log in negatives:
            with self.subTest(tail=log[-90:]):
                self.assertFalse(inspect(log,0)[1])

    def test_exits_diagnostic_redaction_and_input_contract(self):
        for rc in (1,126,-1073741819):
            self.assertFalse(inspect(sample(),rc)[1])
        self.assertFalse(inspect(sample(),0,True)[1])
        for line in (DETAIL,HISTORY,ABI,NOT_ADMITTED,
                     b'V958_ACK_INVALID kind=18 stage=4 reason=0 call_reason=0 visits=91'):
            self.assertTrue(diagnostic(line))
        for line in (DETAIL+b' private_pc=0x80000000',
                     b'V1037_QUEUE_HISTORY original_packet=0x11111111',
                     ABI.replace(b'admission=2',b'admission=3')):
            self.assertFalse(diagnostic(line))
        for args in (('str',0,False),(b'',1.0,False),
                     (b'',0,'false'),(b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*args)


if __name__=='__main__':
    unittest.main()
