#!/usr/bin/env python3
"""Original-free Windows V993 same-process shared completion mutations."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_shared_completion_v993 import inspect, diagnostic, SHARED, PREDICATES, PRELUDE
from test_windows_second_ack_v960 import sample as v960_sample

SHARED_LINE = (
    b'V989_SHARED_TIME_RESULT original_time=1 leaves=3 unchanged_msr=2 '
    b'visits=12 token_preserved=1 saved_fields=38 boot_verified=0'
)
POST_LINE = (
    b'V967_POST_ACK_RESULT original_helper_return=1 saved_fields=38 '
    b'token_preserved=1 visits=15 handler_instruction_executed=0 boot_verified=0'
)


def sample():
    return v960_sample() + SHARED_LINE + b'\n' + POST_LINE + b'\n'


class WindowsSharedCompletionAudit(unittest.TestCase):
    def test_strict_same_process_shared_return(self):
        row, ok = inspect(sample(), 0)
        self.assertTrue(ok, row)
        self.assertIn('v960_prefix_valid=1 original_shared_time=1 original_helper_return=1', row)
        self.assertIn('shared_visits=12 helper_visits=15', row)
        self.assertIn('unchanged_msr=2 saved_fields=38 token_preserved=1', row)
        self.assertIn('boot_verified=0', row)

    def test_authenticated_v960_windows_counts_as_shared_predecessor(self):
        # Actual public V960/V970 Windows owner evidence from run 46255546507.
        # The shared/time suffix remains synthetic until the V993 owner job.
        prefix = v960_sample()
        original_ack = b'visits=152 reads=2 writes=1'
        real_ack = b'visits=48 reads=3 writes=1'
        self.assertEqual(prefix.count(original_ack), 1)
        prefix = prefix.replace(original_ack, real_ack)
        candidate = prefix + SHARED_LINE + b'\n' + POST_LINE + b'\n'
        row, verified = inspect(candidate, 0)
        self.assertTrue(verified, row)
        self.assertIn('v960_prefix_valid=1 original_shared_time=1', row)
        # V960 permits bounded additional real SI writes (r+w<=128):
        # its W1C proof is the original_w1c=1 field, not writes==1.
        bounded = candidate.replace(real_ack, b'visits=48 reads=3 writes=2')
        self.assertTrue(inspect(bounded, 0)[1])
        for tampered in (
            candidate.replace(real_ack, b'visits=48 reads=0 writes=1'),
            candidate.replace(real_ack, b'visits=48 reads=3 writes=0'),
            candidate.replace(real_ack, b'visits=48 reads=3 writes=126'),
            candidate.replace(SHARED_LINE, SHARED_LINE + b'\n' + SHARED_LINE),
            candidate.replace(POST_LINE, POST_LINE + b'\n' + POST_LINE),
        ):
            with self.subTest(tail=tampered[-100:]):
                self.assertFalse(inspect(tampered, 0)[1])

    def test_missing_duplicate_reordered_and_forged_records_fail(self):
        good = sample()
        bad = [
            v960_sample(), SHARED_LINE + b'\n' + POST_LINE + b'\n',
            v960_sample() + POST_LINE + b'\n' + SHARED_LINE + b'\n',
            good + POST_LINE + b'\n', good + SHARED_LINE + b'\n',
            good + b'EXTRA_NATIVE_ACTIVITY\n',
            good.replace(SHARED_LINE, SHARED_LINE + b'\n' + SHARED_LINE),
            good.replace(SHARED_LINE, b'V989_SHARED_TIME_RESULT forged=1\n' + SHARED_LINE),
            good.replace(b'leaves=3', b'leaves=2'),
            good.replace(b'unchanged_msr=2', b'unchanged_msr=1'),
            good.replace(b'visits=12', b'visits=15'),
            good.replace(b'visits=15', b'visits=12'),
            good.replace(b'visits=12', b'visits=8193'),
            good.replace(b'saved_fields=38', b'saved_fields=37'),
            good.replace(b'token_preserved=1', b'token_preserved=0'),
            good.replace(b'boot_verified=0', b'boot_verified=1'),
            good.replace(POST_LINE, b'V958_ACK_INVALID kind=12 stage=4 reason=0 call_reason=0 visits=57\n' + POST_LINE),
            good.replace(POST_LINE, b'V989_SHARED_REFUSAL guard=1 frame=1 depth=1 visits=57\n' + POST_LINE),
            good.replace(POST_LINE, b'V975_TIME_RESULT original_time=1 original_leaves=3\n' + POST_LINE),
            good.replace(POST_LINE, b'V981_TRANSFER_FRONTIER type=1 idle=1\n' + POST_LINE),
            good.replace(POST_LINE, b'V970_POST_ACK_SEAM guard=1 saved_frame=1 depth=2 visits=57 boot_verified=0\n' + POST_LINE),
            v960_sample().replace(
                b'V958_ACK_BEGIN original_handler=1 exclusive_device=1',
                SHARED_LINE + b'\nV958_ACK_BEGIN original_handler=1 exclusive_device=1',
            ) + SHARED_LINE + b'\n' + POST_LINE + b'\n',
        ]
        for log in bad:
            with self.subTest(tail=log[-80:]):
                self.assertFalse(inspect(log, 0)[1])

    def test_foreign_stage_records_never_launder_shared_completion(self):
        # A later error/queue/IPC marker at any position invalidates the
        # exact continuous ACK -> shared-time -> helper-return witness.
        ack = b'V958_ACK_BEGIN original_handler=1 exclusive_device=1'
        for marker in (
            b'V1015_ERROR_HELPER_RETURN original_helper_return=1 no_response=1',
            b'V1021_ERROR_FRONTIER branch=4 visits=78',
            b'V1034_QUEUE_DETAIL mismatch_mask=0 slot_kind=1',
            b'V1037_QUEUE_HISTORY initial_mismatch=0 current_mismatch=0',
            b'V1040_TRANSFER_ABI admission=1 timing_only=0',
            b'V1240_ACK_STM_OPEN original_bridge=1',
            b'V1247_ACK_OPEN_VECTOR native_entry=1',
        ):
            prefix = v960_sample().replace(ack, marker + b'\n' + ack)
            candidates = (
                (prefix + SHARED_LINE + b'\n' + POST_LINE + b'\n', 0),
                (v960_sample() + marker + b'\n' + SHARED_LINE + b'\n'
                 + POST_LINE + b'\n', 1),
                (v960_sample() + SHARED_LINE + b'\n' + marker + b'\n'
                 + POST_LINE + b'\n', 1),
                (sample() + marker + b'\n', 1),
            )
            for log, expected_prefix in candidates:
                with self.subTest(marker=marker[:16], expected_prefix=expected_prefix,
                                  placement=log.find(marker)):
                    row, ok = inspect(log, 0)
                    self.assertFalse(ok, row)
                    self.assertIn('v960_prefix_valid=' + str(expected_prefix), row)
                    self.assertIn('original_shared_time=0', row)

    def test_exit_timeout_and_redacted_diagnostics(self):
        for rc in (1, 126, -1073741819):
            row, ok = inspect(sample(), rc)
            self.assertFalse(ok, row)
            self.assertIn('original_shared_time=0', row)
        self.assertFalse(inspect(sample(), 0, True)[1])
        self.assertIsNotNone(SHARED.fullmatch(SHARED_LINE))
        for line in (
            SHARED_LINE, POST_LINE,
            b'V989_SHARED_PRELUDE prior_class=2 leaf_ok=1 msr_ok=1 extra_edge=0',
            b'V989_SHARED_PRELUDE prior_class=1 leaf_ok=0 msr_ok=1 extra_edge=0',
            b'V958_ACK_INVALID kind=12 stage=4 reason=0 call_reason=0 visits=57',
            b'V989_SHARED_DETAIL phase=1 depth=2 started=1 seen=0 post=0 held=1 entries=2 returns=2 msr=0 visits=57',
            b'V989_SHARED_REFUSAL guard=1 frame=1 depth=2 visits=57',
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=0 progress_ok=1 edge_bits=243 msr_bits=1',
            b'V989_SHARED_PREDICATES edge_ok=0 msr_ok=1 progress_ok=1 edge_bits=115 msr_bits=3',
            # Redacted proof observed after the authenticated owner V993
            # profile executed both earlier and later time-call edges.
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=1 progress_ok=1 edge_bits=247 msr_bits=3',
        ):
            self.assertTrue(diagnostic(line), line)
        for line in (
            b'V989_SHARED_DETAIL private=0x80004000',
            b'V989_SHARED_PRELUDE prior_class=3 leaf_ok=1 msr_ok=1 extra_edge=0',
            b'V989_SHARED_PRELUDE prior_class=1 leaf_ok=1 msr_ok=1 extra_edge=0 pc=0x80000000',
            b'V989_SHARED_REFUSAL guard=2 frame=1 depth=2 visits=57',
            SHARED_LINE + b' word=0x60000000',
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=2 progress_ok=1 edge_bits=243 msr_bits=1',
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=1 progress_ok=1 edge_bits=256 msr_bits=3',
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=1 progress_ok=1 edge_bits=243 msr_bits=4',
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=1 progress_ok=1 edge_bits=243 msr_bits=3 guest_pc=0x80000000',
        ):
            self.assertFalse(diagnostic(line))
        self.assertIsNotNone(PREDICATES.fullmatch(
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=0 progress_ok=1 edge_bits=243 msr_bits=1'))
        self.assertFalse(inspect(sample().replace(
            SHARED_LINE,
            b'V989_SHARED_PREDICATES edge_ok=1 msr_ok=0 progress_ok=1 edge_bits=243 msr_bits=1\n' + SHARED_LINE
        ), 0)[1])
        self.assertIsNotNone(PRELUDE.fullmatch(
            b'V989_SHARED_PRELUDE prior_class=2 leaf_ok=1 msr_ok=1 extra_edge=0'))
        for args in (('str', 0, False), (b'', 1.0, False),
                     (b'', 0, 'false'), (b'x' * (MAX_LOG + 1), 0, False)):
            with self.assertRaises(ValueError):
                inspect(*args)


if __name__ == '__main__':
    unittest.main()
