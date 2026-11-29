#!/usr/bin/env python3
"""Original-free Windows successful third-transfer to alarm-return mutations."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_success_alarm_v1401 import inspect,diagnostic,HANDOFF,ALARM
from test_windows_success_third_v1400 import sample
from audit_v1031_third_transfer import RESULT as THIRD


class OwnerSuccessAlarm(unittest.TestCase):
    def test_exact_native_return_chain_and_optional_handoff(self):
        raw=sample()+HANDOFF+b'\n'+ALARM+b'\n'
        row,ok=inspect(raw,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1401_WINDOWS_SUCCESS_ALARM exit=zero v1400_prefix_valid=1 '
            'original_alarm_return=1 handoff=1 token_held=1 boot_verified=0')
        self.assertTrue(diagnostic(ALARM))
        self.assertTrue(diagnostic(HANDOFF))
        self.assertFalse(diagnostic(ALARM+b' extra=1'))
        safe_faults=(
            b'V1048_THIRD_ALARM_FAULT route=2 alarm=1 queue=3 stage=2',
            b'V1087_ALARM_SEAM kind=1 stage=2 reason=3',
            b'V958_ACK_INVALID kind=19 stage=4 reason=1 call_reason=0 visits=42',
        )
        for fault in safe_faults:
            with self.subTest(diagnostic=fault):
                self.assertTrue(diagnostic(fault))
                self.assertFalse(diagnostic(fault+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V1048_THIRD_ALARM_FAULT guest_pc=0x80000000'))


    def test_independent_original_transfer_prefix_survives_failed_alarm(self):
        prefix=sample()
        expected_suffix='original_alarm_return=0 handoff=0 token_held=0 boot_verified=0'
        for raw,rc,timeout,status in (
            (prefix,0,False,'zero'),
            (prefix+HANDOFF+b'\n'+ALARM+b'\n',126,False,'other'),
            (prefix+HANDOFF+b'\n'+ALARM+b'\n',0,True,'timeout'),
            (prefix+HANDOFF+b'\n'+ALARM.replace(b'token=3',b'token=4')+b'\n',0,False,'zero'),
            (prefix+b'V1048_THIRD_ALARM_FAULT route=2 alarm=1 queue=3 stage=2\n',126,False,'other'),
        ):
            with self.subTest(rc=rc,timeout=timeout,tail=raw[-80:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok)
                self.assertIn(f'exit={status} v1400_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(expected_suffix),row)
        for raw in (
            prefix.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=0'),
            prefix.replace(b'changed=0',b'changed=1'),
            prefix+THIRD+b'\n',
            prefix.replace(THIRD,b'V1048_EARLY\n'+THIRD),
        ):
            with self.subTest(invalid_prefix=raw[-70:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok)
                self.assertIn('v1400_prefix_valid=0 ',row)

    def test_alarm_terminal_requires_live_v1087_handoff(self):
        prefix=sample()
        raw=prefix+ALARM+b'\n'
        row,ok=inspect(raw,0)
        self.assertFalse(ok)
        self.assertEqual(row,
            'V1401_WINDOWS_SUCCESS_ALARM exit=zero v1400_prefix_valid=1 '
            'original_alarm_return=0 handoff=0 token_held=0 boot_verified=0')
        # A failed V1087 start must not be mistaken for an omitted one.
        for handoff in (
            HANDOFF.replace(b'started=1',b'started=0'),
            HANDOFF.replace(b'first=1',b'first=0'),
            HANDOFF.replace(b'stage=1',b'stage=2'),
            HANDOFF+b' extra=1',
        ):
            with self.subTest(handoff=handoff):
                row,ok=inspect(prefix+handoff+b'\n'+ALARM+b'\n',0)
                self.assertFalse(ok)
                self.assertIn('v1400_prefix_valid=1 ',row)
                self.assertIn('original_alarm_return=0 ',row)

    def test_no_alarm_without_same_process_third_return(self):
        prefix=sample()
        raw=prefix+HANDOFF+b'\n'+ALARM+b'\n'
        broken_alarm=(
            ALARM.replace(b'token=3',b'token=2'),
            ALARM.replace(b'visits=33',b'visits=34'),
            ALARM.replace(b'calls=3',b'calls=2'),
            ALARM.replace(b'queue=1',b'queue=0'),
            ALARM.replace(b'lane=0',b'lane=1'),
            ALARM.replace(b'timer=0',b'timer=1'),
            ALARM.replace(b'suffix_visits=6',b'suffix_visits=5'),
            ALARM.replace(b'status_reads=0',b'status_reads=1'),
            ALARM.replace(b'status_writes=0',b'status_writes=1'),
            ALARM.replace(b'token_held=1',b'token_held=0'),
            ALARM.replace(b'saved_fields=38',b'saved_fields=37'),
            ALARM.replace(b'handler_instruction_executed=0',b'handler_instruction_executed=1'),
            ALARM.replace(b'boot_verified=0',b'boot_verified=1'),
        )
        invalid=(
            prefix,ALARM+b'\n',prefix+ALARM+b'\n'+b'unscoped',
            prefix+ALARM+b'\n'+ALARM+b'\n',
            prefix+HANDOFF+b'\n'+HANDOFF+b'\n'+ALARM+b'\n',
            prefix+ALARM+b'\n'+HANDOFF+b'\n',
            prefix+HANDOFF+b'\n',
            prefix.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=0'),
            prefix+HANDOFF.replace(b'stage=1',b'stage=2')+b'\n'+ALARM+b'\n',
            prefix+HANDOFF+b'\n'+b'UNRECOGNIZED_ACTIVITY'+b'\n'+ALARM+b'\n',
            prefix.replace(THIRD,THIRD+b'\nV1401_EARLY')+ALARM+b'\n',
            prefix.replace(THIRD,THIRD+b'\nV1048_EARLY')+ALARM+b'\n',
            prefix.replace(b'changed=0',b'changed=1')+HANDOFF+b'\n'+ALARM+b'\n',
            prefix+THIRD+b'\n'+ALARM+b'\n',
            *(prefix+HANDOFF+b'\n'+line+b'\n' for line in broken_alarm),
        )
        for bad in invalid:
            with self.subTest(last=bad[-90:]):
                self.assertFalse(inspect(bad,0)[1])
        self.assertFalse(inspect(raw,126)[1])
        self.assertFalse(inspect(raw,0,True)[1])
        for malformed in (('str',0,False),(b'',0,'false'),(b'',1.0,False),
                          (b'x'*(MAX_LOG+1),0,False)):
            with self.assertRaises(ValueError):
                inspect(*malformed)


if __name__=='__main__':
    unittest.main()
