#!/usr/bin/env python3
"""V975 original-free full Windows native-original time-helper audit mutation."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_second_time_v975 import inspect,diagnostic
from test_windows_post_ack_v970 import sample as v970_sample

RESULT=(b'V975_TIME_RESULT original_time=1 original_leaves=3 unchanged_msr=2 '
        b'saved_fields=38 token_preserved=1 visits=31 '
        b'handler_instruction_executed=0 boot_verified=0')

def sample():
    return v970_sample()+RESULT+b'\n'

class WindowsSecondTimeAudit(unittest.TestCase):
    def test_strict_same_process_windows_original_time(self):
        row,ok=inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('v970_prefix_valid=1 original_time_return=1',row)
        self.assertIn('original_leaves=3 unchanged_msr=2',row)
        self.assertIn('saved_fields=38 token_preserved=1 visits=31',row)
        self.assertIn('handler_instruction_executed=0 boot_verified=0',row)

    def test_missing_reordered_forged_and_duplicated_original_proofs(self):
        good=sample()
        negatives=[
            v970_sample(),
            RESULT+b'\n',
            RESULT+b'\n'+v970_sample(),
            good+RESULT+b'\n',
            good+b'EXTRA_NATIVE_ACTIVITY\n',
            good.replace(b'original_time=1',b'original_time=0'),
            good.replace(b'original_leaves=3',b'original_leaves=2'),
            good.replace(b'unchanged_msr=2',b'unchanged_msr=1'),
            good.replace(b'saved_fields=38',b'saved_fields=37'),
            good.replace(b'token_preserved=1',b'token_preserved=0'),
            good.replace(b'visits=31',b'visits=8193'),
            good.replace(b'boot_verified=0',b'boot_verified=1'),
            good.replace(RESULT,b'V958_ACK_INVALID kind=10 stage=4 reason=1 call_reason=0 visits=25\n'+RESULT),
            good.replace(RESULT,b'V975_TIME_RESULT forged=1\n'+RESULT),
            good.replace(RESULT,b'V967_POST_ACK_RESULT original_helper_return=1 saved_fields=38 token_preserved=1 visits=11 handler_instruction_executed=0 boot_verified=0\n'+RESULT),
            good.replace(RESULT,b'V951_DISPATCH_EDGE n=5\n'+RESULT),
            good.replace(RESULT,b'V922_IRQ_RETURN_INVALID kind=1 reason=0 stage=0 visits=3\n'+RESULT),
        ]
        for log in negatives:
            with self.subTest(tail=log[-100:]):
                self.assertFalse(inspect(log,0)[1])

    def test_later_frontier_or_shared_mode_cannot_precede_v975_terminal(self):
        for marker in (
            b'V960_WINDOWS_ACK exit=zero v954_prefix_valid=1',
            b'V970_POST_ACK_SEAM guard=1 saved_frame=1 depth=1 visits=57 boot_verified=0',
            b'V981_TRANSFER_FRONTIER type=1 idle=1 queue_match=1 '
            b'callback_known=1 admitted=1 visits=1 token_preserved=1 '
            b'saved_fields=38 call_executed=0 boot_verified=0',
            b'V989_SHARED_TIME_RESULT original_time=1 leaves=3 '
            b'unchanged_msr=2 visits=31 token_preserved=1 '
            b'saved_fields=38 boot_verified=0',
        ):
            with self.subTest(marker=marker[:16]):
                log=sample().replace(RESULT,marker+b'\n'+RESULT)
                row,ok=inspect(log,0)
                self.assertFalse(ok,row)
                self.assertIn('v970_prefix_valid=1',row)
                self.assertIn('original_time_return=0',row)

    def test_alternative_completion_and_later_abi_markers_never_validate_time(self):
        # The V975 native audit must not launder a marker from a separate
        # shared/error/queue/IOS route, whether before or after the V967
        # prefix. All suffixes here are synthetic, not original execution.
        from test_windows_post_ack_v970 import RESULT as post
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
                tail=v970_sample()+marker+b'\n'+RESULT+b'\n'
                row,ok=inspect(tail,0)
                self.assertFalse(ok,row)
                self.assertIn('v970_prefix_valid=1 original_time_return=0',row)
                early=v970_sample().replace(post,marker+b'\n'+post)+RESULT+b'\n'
                row,ok=inspect(early,0)
                self.assertFalse(ok,row)
                self.assertIn('v970_prefix_valid=0',row)

    def test_timeout_failed_exit_and_diagnostics(self):
        for rc in (1,126,-1073741819):
            row,ok=inspect(sample(),rc)
            self.assertFalse(ok)
            self.assertIn('v970_prefix_valid=1 original_time_return=0',row)
        self.assertFalse(inspect(sample(),0,True)[1])
        self.assertTrue(diagnostic(RESULT))
        self.assertTrue(diagnostic(b'V958_ACK_INVALID kind=10 stage=4 reason=2 call_reason=0 visits=15'))
        self.assertFalse(diagnostic(b'V958_ACK_INVALID kind=11 stage=4 reason=2 call_reason=0 visits=15'))
        for args in (('str',0,False),(b'',1.0,False),(b'',0,'false'),(b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
