#!/usr/bin/env python3
"""Synthetic Windows V995 same-process branch and mutation regressions."""
import unittest
from itertools import product
from windows_startup_scope_v434 import MAX_LOG
from windows_success_frontier_v995 import inspect, diagnostic, CALLBACK_RESULT
from test_windows_shared_completion_v993 import (
    sample as v993_sample, SHARED_LINE, POST_LINE,
)
from test_windows_second_time_v975 import RESULT as TIME
from test_windows_second_frontier_v981 import GOOD as FRONTIER

CALLBACK = (
    b'V995_CALLBACK_FRONTIER target_class=2 aligned=1 visits=71 '
    b'token_preserved=1 saved_fields=38 call_executed=0 boot_verified=0'
)


def callback_sample():
    return v993_sample() + CALLBACK + b'\n'


def transfer_sample():
    return v993_sample() + TIME + b'\n' + FRONTIER + b'\n'


class WindowsSuccessFrontierAudit(unittest.TestCase):
    def test_exact_branches_after_authentic_shared_prefix_shape(self):
        for log, branch in ((callback_sample(), 6), (transfer_sample(), 4)):
            with self.subTest(branch=branch):
                row, ok = inspect(log, 0)
                self.assertTrue(ok, row)
                self.assertIn('v993_prefix_valid=1 original_branch=' + str(branch), row)
                self.assertIn('admitted=1', row)
                self.assertIn('call_executed=0 boot_verified=0', row)
        self.assertIn('original_callback_frontier=1', inspect(callback_sample(), 0)[0])
        self.assertIn('original_transfer_callsite=1', inspect(transfer_sample(), 0)[0])
        # These exact two native terminal shapes must remain accepted.
        self.assertTrue(inspect(callback_sample(), 0)[1])
        self.assertTrue(inspect(transfer_sample(), 0)[1])

    def test_callback_identity_and_alignment_are_classified(self):
        for cls, aligned in product(range(1, 5), (0, 1)):
            suffix = CALLBACK.replace(b'target_class=2', f'target_class={cls}'.encode())
            suffix = suffix.replace(b'aligned=1', f'aligned={aligned}'.encode())
            row, ok = inspect(v993_sample() + suffix + b'\n', 0)
            self.assertTrue(ok, row)
            self.assertIn(f'admitted={int(cls == 2 and aligned == 1)}', row)

    def test_transfer_admission_truth_table(self):
        for flags in product((0, 1), repeat=4):
            admitted = int(all(flags))
            suffix = FRONTIER
            for key, value in zip(
                ('type', 'idle', 'queue_match', 'callback_known', 'admitted'),
                (*flags, admitted),
            ):
                suffix = suffix.replace(
                    (key + '=1').encode(), (key + '=' + str(value)).encode()
                )
            row, ok = inspect(v993_sample() + TIME + b'\n' + suffix + b'\n', 0)
            self.assertTrue(ok, row)
            self.assertIn('original_branch=4', row)
            self.assertIn(f'admitted={admitted}', row)
            forged = suffix.replace(
                ('admitted=' + str(admitted)).encode(),
                ('admitted=' + str(1 - admitted)).encode(),
            )
            self.assertFalse(inspect(v993_sample() + TIME + b'\n' + forged + b'\n', 0)[1])

    def test_missing_reordered_duplicates_and_corrupt_branches_fail(self):
        good, direct = callback_sample(), transfer_sample()
        negatives = (
            v993_sample(), CALLBACK + b'\n', FRONTIER + b'\n',
            v993_sample() + FRONTIER + b'\n', v993_sample() + TIME + b'\n',
            v993_sample() + FRONTIER + b'\n' + TIME + b'\n',
            direct + FRONTIER + b'\n', direct + CALLBACK + b'\n',
            good + CALLBACK + b'\n', good + TIME + b'\n',
            good + b'EXTRA_NATIVE_ACTIVITY\n', direct + b'EXTRA_NATIVE_ACTIVITY\n',
            v993_sample() + b'EXTRA_NATIVE_ACTIVITY\n' + CALLBACK + b'\n',
            v993_sample() + TIME + b'\n' + b'EXTRA_NATIVE_ACTIVITY\n' + FRONTIER + b'\n',
            v993_sample() + b'\n' + CALLBACK + b'\n',
            v993_sample() + b' \n' + TIME + b'\n' + FRONTIER + b'\n',
            v993_sample() + b'GUEST_NATIVE_EVENT\n' + CALLBACK + b'\n',
            good.replace(b'target_class=2', b'target_class=0'),
            good.replace(b'target_class=2', b'target_class=5'),
            good.replace(b'aligned=1', b'aligned=2'),
            good.replace(b'visits=71', b'visits=0'),
            good.replace(b'visits=71', b'visits=8193'),
            good.replace(b'saved_fields=38', b'saved_fields=37'),
            good.replace(b'token_preserved=1', b'token_preserved=0'),
            good.replace(b'call_executed=0', b'call_executed=1'),
            good.replace(b'boot_verified=0', b'boot_verified=1'),
            direct.replace(b'original_leaves=3', b'original_leaves=2'),
            direct.replace(b'admitted=1', b'admitted=0'),
            direct.replace(b'queue_match=1', b'queue_match=2'),
            direct.replace(b'visits=13', b'visits=8193'),
            good.replace(SHARED_LINE, SHARED_LINE + b'\n' + SHARED_LINE),
            good.replace(POST_LINE, POST_LINE + b'\n' + POST_LINE),
        )
        for log in negatives:
            with self.subTest(tail=log[-100:]):
                self.assertFalse(inspect(log, 0)[1])

    def test_strict_ack_shared_post_interval_rejects_unscoped_activity(self):
        # The older V993 checker may ignore unscoped records here. V995
        # deliberately applies an additional, stronger interval contract.
        for marker in (b'EXTRA_NATIVE_ACTIVITY', b'GUEST_NATIVE_EVENT',
                       b'host diagnostic not part of SI', b' ', b''):
            for needle in (SHARED_LINE, POST_LINE):
                with self.subTest(marker=marker, before=needle[:9]):
                    modified = v993_sample().replace(
                        needle, marker + b'\n' + needle
                    )
                    self.assertFalse(inspect(modified + CALLBACK + b'\n', 0)[1])
                    self.assertFalse(inspect(
                        modified + TIME + b'\n' + FRONTIER + b'\n', 0
                    )[1])
        # Exact two-record successful completion remains accepted.
        self.assertTrue(inspect(callback_sample(), 0)[1])
        self.assertTrue(inspect(transfer_sample(), 0)[1])

    def test_early_intervening_and_later_stages_cannot_be_laundered(self):
        foreign = (
            b'V975_TIME_RESULT forged=1',
            b'V981_TRANSFER_FRONTIER forged=1',
            b'V995_CALLBACK_FRONTIER forged=1',
            b'V1009_CALLBACK_SAVE_RETURN forged=1',
            b'V1015_ERROR_HELPER_RETURN original_helper_return=1 no_response=1',
            b'V1034_QUEUE_DETAIL mismatch_mask=0 slot_kind=1',
            b'V1040_TRANSFER_ABI admission=1 timing_only=0',
            b'V1247_ACK_OPEN_VECTOR native_entry=1',
        )
        for marker in foreign:
            early = v993_sample().replace(POST_LINE, marker + b'\n' + POST_LINE)
            between = v993_sample() + marker + b'\n' + CALLBACK + b'\n'
            after = callback_sample() + marker + b'\n'
            with self.subTest(marker=marker[:16]):
                row, ok = inspect(early + CALLBACK + b'\n', 0)
                self.assertFalse(ok, row)
                self.assertIn('v993_prefix_valid=0', row)
                self.assertFalse(inspect(between, 0)[1])
                self.assertFalse(inspect(after, 0)[1])

    def test_public_original_count_envelope_not_boot_or_transfer_execution(self):
        # A shape regression based only on previously published V981 Windows
        # audit counts. The V989 successful-return suffix here is synthetic
        # even though authenticated original Windows V993 has since passed.
        from test_windows_second_ack_v960 import RESULT as ACK
        self.assertIn(ACK, v993_sample())
        prior = (v993_sample()
                 .replace(ACK, ACK.replace(
                     b'visits=152 reads=2 writes=1',
                     b'visits=48 reads=3 writes=1'))
                 .replace(SHARED_LINE, SHARED_LINE.replace(
                     b'visits=12', b'visits=44'))
                 .replace(POST_LINE, POST_LINE.replace(
                     b'visits=15', b'visits=167')))
        self.assertNotIn(ACK, prior)
        self.assertIn(b'visits=48 reads=3 writes=1', prior)
        self.assertIn(b'visits=44 token_preserved=1 saved_fields=38', prior)
        callback = prior + CALLBACK + b'\n'
        # The actual V981 transfer reached the original callsite but its
        # queue did not match; the V995 success branch must still distinguish
        # a witnessed callsite from an admitted or executed transfer.
        transfer = (FRONTIER.replace(b'queue_match=1', b'queue_match=0')
                    .replace(b'admitted=1', b'admitted=0')
                    .replace(b'visits=13', b'visits=15'))
        after_time = TIME.replace(b'visits=31', b'visits=44')
        direct = prior + after_time + b'\n' + transfer + b'\n'
        row, ok = inspect(callback, 0)
        self.assertTrue(ok, row)
        self.assertIn('original_branch=6', row)
        self.assertIn('admitted=1', row)
        row, ok = inspect(direct, 0)
        self.assertTrue(ok, row)
        self.assertIn('original_branch=4', row)
        self.assertIn('admitted=0', row)
        self.assertIn('call_executed=0 boot_verified=0', row)
        self.assertFalse(inspect(direct.replace(b'admitted=0', b'admitted=1'), 0)[1])
        self.assertFalse(inspect(
            prior + b'UNSCOPED_LOG_ACTIVITY\n' + after_time + b'\n' + transfer + b'\n',
            0,
        )[1])

    def test_v1040_timing_only_class_is_not_v995_transfer_execution(self):
        # The authenticated V1040 original witness classified an unchanged
        # queue with mismatch 0xC0 as timing-only (admission class 2).
        # V995 has a different strict terminal grammar and cannot treat
        # that read-only classification as an executed or admitted call.
        mismatched = (FRONTIER.replace(b'queue_match=1', b'queue_match=0')
                      .replace(b'admitted=1', b'admitted=0')
                      .replace(b'visits=13', b'visits=15'))
        log = v993_sample() + TIME + b'\\n' + mismatched + b'\\n'
        row, ok = inspect(log, 0)
        self.assertTrue(ok, row)
        self.assertIn('original_transfer_callsite=1', row)
        self.assertIn('admitted=0', row)
        self.assertIn('call_executed=0 boot_verified=0', row)
        v1040 = (b'V1040_TRANSFER_ABI admission=2 timing_only=1 '
                 b'unchanged_slot=1 call_executed=0 boot_verified=0')
        self.assertFalse(inspect(log + v1040 + b'\\n', 0)[1])
        self.assertFalse(inspect(v993_sample() + TIME + b'\\n' +
                                 v1040 + b'\\n', 0)[1])
        self.assertFalse(inspect(log.replace(b'admitted=0',
                                             b'admitted=1'), 0)[1])

    def test_exits_and_redacted_diagnostics(self):
        for rc in (1, 126, -1073741819):
            for log in (callback_sample(), transfer_sample()):
                row, ok = inspect(log, rc)
                self.assertFalse(ok, row)
                self.assertIn('original_branch=0', row)
        self.assertFalse(inspect(callback_sample(), 0, True)[1])
        self.assertTrue(CALLBACK_RESULT.fullmatch(CALLBACK))
        for line in (CALLBACK, TIME, FRONTIER,
                     b'V958_ACK_INVALID kind=13 stage=4 reason=0 call_reason=4 visits=71'):
            self.assertTrue(diagnostic(line))
        self.assertFalse(diagnostic(CALLBACK + b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V995_CALLBACK_FRONTIER unredacted=1'))
        for args in (('str', 0, False), (b'', 1.0, False),
                     (b'', 0, 'false'), (b'x' * (MAX_LOG + 1), 0, False)):
            with self.assertRaises(ValueError):
                inspect(*args)


if __name__ == '__main__':
    unittest.main()
