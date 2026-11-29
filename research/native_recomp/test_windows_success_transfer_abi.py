"""Successful-response ABI census must retain its own native predecessor."""
import inspect as source_inspect
import unittest
from pathlib import Path
from unittest.mock import patch
from windows_transfer_abi_v1040 import inspect, inspect_success, diagnostic_success
from windows_transfer_abi_full_build_v1040 import main
from windows_full_build_v426 import build
from test_windows_transfer_abi_v1040 import sample as absent_sample, DETAIL, HISTORY, ABI, GOOD, NOT_ADMITTED
from test_windows_success_frontier_v995 import v993_sample, TIME, CALLBACK, SHARED_LINE


def sample(d=DETAIL,h=HISTORY,f=NOT_ADMITTED,a=ABI):
    return v993_sample()+TIME+b'\n'+b'\n'.join((d,h,f,a))+b'\n'


class SuccessAbi(unittest.TestCase):
    def test_own_predecessor_and_shared_classification(self):
        row,ok=inspect_success(sample(),0)
        self.assertTrue(ok,row)
        self.assertIn('V1040_WINDOWS_SUCCESS_ABI exit=zero v995_prefix_valid=1',row)
        self.assertIn('admission=2 timing_only=1',row)
        self.assertIn('call_executed=0 boot_verified=0',row)
        self.assertFalse(inspect_success(absent_sample(),0)[1])
        self.assertFalse(inspect(sample(),0)[1])
        d=DETAIL.replace(b'mismatch_mask=192',b'mismatch_mask=0')
        h=HISTORY.replace(b'192',b'0')
        a=ABI.replace(b'admission=2 timing_only=1',b'admission=1 timing_only=0')
        self.assertTrue(inspect_success(sample(d,h,GOOD,a),0)[1])
        self.assertFalse(inspect_success(sample(d.replace(b'slot_kind=1',b'slot_kind=2'),h,GOOD,a),0)[1])
        h=HISTORY.replace(b'current_mismatch=192',b'current_mismatch=0').replace(b'changed=0',b'changed=2')
        self.assertFalse(inspect_success(sample(d,h,GOOD,a.replace(b'unchanged_slot=1',b'unchanged_slot=0')),0)[1])

    def test_no_projection_of_unrecognized_activity_or_other_branch(self):
        good=sample()
        for raw in (
            good+ABI+b'\n',good+b'EXTRA_ACTIVITY\n',
            good.replace(DETAIL,b'EXTRA_ACTIVITY\n'+DETAIL),
            good.replace(HISTORY,HISTORY+b'\n'+HISTORY),
            good.replace(DETAIL+b'\n'+HISTORY,HISTORY+b'\n'+DETAIL),
            good.replace(SHARED_LINE,b''),
            good.replace(NOT_ADMITTED,CALLBACK),
            v993_sample()+CALLBACK+b'\n'+b'\n'.join((DETAIL,HISTORY,NOT_ADMITTED,ABI)),
            good.replace(b'queue_time_zero=0',b'queue_time_zero=1').replace(b'arg_time_zero=0',b'arg_time_zero=1'),
        ):
            with self.subTest(tail=raw[-100:]):self.assertFalse(inspect_success(raw,0)[1])
        self.assertFalse(inspect_success(good,126)[1])
        self.assertFalse(inspect_success(good,0,True)[1])
        self.assertTrue(diagnostic_success(SHARED_LINE))
        self.assertTrue(diagnostic_success(ABI))
        self.assertFalse(diagnostic_success(SHARED_LINE+b' private=secret'))

    def test_wrapper_selects_explicit_success_mode(self):
        for success in (False,True):
            argv=['owner','upstream','work','--owner-dol','original.dol','--owner-elf','original.elf']
            if success:argv.append('--successful-response')
            with patch('sys.argv',argv),patch('windows_transfer_abi_full_build_v1040.build') as run:
                self.assertEqual(main(),0)
                flags=run.call_args.kwargs
                self.assertTrue(flags['owner_native_transfer_abi'])
                self.assertEqual(flags['owner_native_shared_post_ack'],success)
                self.assertEqual(flags['owner_native_success_frontier'],success)
        src=source_inspect.getsource(build)
        self.assertIn("row,ok=inspect_success_transfer_abi(raw,rc,launch_status['expired'])",src)
        self.assertIn('diagnostic_success as handler_time_diagnostic',src)

    def test_separate_owner_workflow_keeps_private_execution_opt_in(self):
        flows=Path(__file__).resolve().parents[2]/'.github/workflows'
        flow=(flows/'wii-windows-success-abi.yml').read_text()
        for required in ('[success-abi-owner-run]',
                         "github.ref == 'refs/heads/research/wii-native-recomp-preflight'",
                         "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
                         '--successful-response','needs: source-gates',
                         'if: always()','Remove original inputs and generated code',
                         'success_frontier_observer.log','V995_WINDOWS_SUCCESS_ROUTE'):
            self.assertIn(required,flow)
        self.assertNotIn('upload-artifact',flow)
        old=(flows/'wii-v1040-windows-original-abi.yml').read_text()
        self.assertNotIn('--successful-response',old)
        native=(flows/'wii-v995-windows-success-frontier-source.yml').read_text()
        self.assertIn('V997_MSVC_SUCCESS_ABI mode=$mode cases=4 original_execution=0',native)


if __name__=='__main__':unittest.main()
