#!/usr/bin/env python3
"""Original-free chained Windows V970 post-second-ACK audit mutations."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_post_ack_v970 import inspect,diagnostic
from test_windows_second_ack_v960 import sample as v960_sample

RESULT=(b'V967_POST_ACK_RESULT original_helper_return=1 saved_fields=38 '
        b'token_preserved=1 visits=11 handler_instruction_executed=0 boot_verified=0')
def sample():
    return v960_sample()+RESULT+b'\n'

class WindowsPostAckAudit(unittest.TestCase):
    def test_strict_windows_original_ack_prefix(self):
        row,ok=inspect(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('v960_prefix_valid=1 original_helper_return=1',row)
        self.assertIn('token_preserved=1 visits=11',row)
        self.assertIn('handler_instruction_executed=0 boot_verified=0',row)

    def test_forgery_partial_reordered_and_extra_rejected(self):
        good=sample()
        negatives=[
            v960_sample(),
            RESULT+b'\n',
            RESULT+b'\n'+v960_sample(),
            good+RESULT+b'\n',
            good+b'EXTRA_NATIVE_ACTIVITY\n',
            good.replace(b'original_helper_return=1',b'original_helper_return=0'),
            good.replace(b'saved_fields=38',b'saved_fields=37'),
            good.replace(b'token_preserved=1',b'token_preserved=0'),
            good.replace(b'visits=11',b'visits=8193'),
            good.replace(b'boot_verified=0',b'boot_verified=1'),
            RESULT+b'\n'+good,
            good.replace(RESULT,b'V958_ACK_INVALID kind=9 stage=4 reason=2 call_reason=0 visits=12\n'+RESULT),
            good.replace(RESULT,b'V958_ACK_BEGIN original_handler=1 exclusive_device=1\n'+RESULT),
        ]
        for log in negatives:
            with self.subTest(tail=log[-100:]):
                self.assertFalse(inspect(log,0)[1])

    def test_missing_nested_os_leaves_are_not_accepted_as_helper_return(self):
        # The V970 source route now requires six genuine call entries,
        # six matched returns and exactly two MSR writes before the V967
        # terminal. An early BLR must remain a bounded stage-4 refusal.
        invalid=(b'V958_ACK_INVALID kind=9 stage=4 reason=0 '
                 b'call_reason=0 visits=10\n')
        self.assertTrue(diagnostic(invalid.strip()))
        good=sample()
        forged=good.replace(RESULT,invalid+RESULT)
        for log in (v960_sample()+invalid,
                    v960_sample()+invalid+RESULT+b'\n',
                    forged):
            for rc in (0,126):
                with self.subTest(rc=rc,bytes=len(log)):
                    row,ok=inspect(log,rc)
                    self.assertFalse(ok,row)
                    self.assertIn('v960_prefix_valid=1',row)
                    self.assertIn('original_helper_return=0',row)
        self.assertFalse(diagnostic(
            b'V958_ACK_INVALID kind=9 stage=4 reason=0 call_reason=0 '
            b'visits=10 raw_pc=0x80000000'))

    def test_future_original_modes_cannot_precede_v970_terminal(self):
        # Even a well-formed later original event must not be silently
        # ignored between V960's ACK and the V967 helper-return witness.
        for marker in (
            b'V975_TIME_RESULT original_time=1 original_leaves=3 unchanged_msr=2 '
            b'saved_fields=38 token_preserved=1 visits=31 '
            b'handler_instruction_executed=0 boot_verified=0',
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
                self.assertIn('v960_prefix_valid=1',row)
                self.assertIn('original_helper_return=0',row)

    def test_future_stage_marker_before_original_ack_refused(self):
        # The predecessor audit alone ignores some later-stage namespaces.
        # Chaining must not launder them into a V970 original return.
        ack=b'V958_ACK_BEGIN original_handler=1 exclusive_device=1'
        for marker in (
            b'V960_WINDOWS_ACK exit=zero v954_prefix_valid=1',
            b'V975_TIME_RESULT original_time=1 original_leaves=3',
            b'V981_TRANSFER_FRONTIER type=1 idle=1',
            b'V989_SHARED_TIME_RESULT original_time=1 leaves=3',
        ):
            with self.subTest(marker=marker[:16]):
                prefix=v960_sample().replace(ack,marker+b'\n'+ack)
                row,ok=inspect(prefix+RESULT+b'\n',0)
                self.assertFalse(ok,row)
                self.assertIn('v960_prefix_valid=0',row)

    def test_timeout_nonzero_and_diagnostics(self):
        for rc in (1,126,-1073741819):
            row,ok=inspect(sample(),rc)
            self.assertFalse(ok)
            self.assertIn('v960_prefix_valid=1',row)
        self.assertFalse(inspect(sample(),0,True)[1])
        self.assertTrue(diagnostic(RESULT))
        self.assertTrue(diagnostic(
            b'V970_POST_ACK_SEAM guard=1 saved_frame=1 depth=1 visits=57 boot_verified=0'))
        self.assertTrue(diagnostic(
            b'V970_POST_ACK_SEAM guard=0 saved_frame=0 depth=2 visits=57 boot_verified=0'))
        self.assertFalse(diagnostic(b'V970_POST_ACK_SEAM pc=0x80531b34'))
        self.assertFalse(diagnostic(
            b'V970_POST_ACK_SEAM guard=2 saved_frame=1 depth=1 visits=57 boot_verified=0'))
        self.assertFalse(diagnostic(
            b'V970_POST_ACK_SEAM guard=1 saved_frame=1 depth=99 visits=57 boot_verified=0'))
        seam=(b'V970_POST_ACK_SEAM guard=1 saved_frame=1 '
              b'depth=1 visits=57 boot_verified=0\n')
        self.assertFalse(inspect(v960_sample()+seam+RESULT+b'\n',0)[1])
        self.assertTrue(diagnostic(b'V958_ACK_INVALID kind=9 stage=4 reason=2 call_reason=0 visits=12'))
        self.assertFalse(diagnostic(b'V958_ACK_INVALID kind=10 stage=4 reason=2 call_reason=0 visits=12'))
        for args in (('str',0,False),(b'',1.0,False),(b'',0,'false'),(b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*args)

if __name__=='__main__':
    unittest.main()
