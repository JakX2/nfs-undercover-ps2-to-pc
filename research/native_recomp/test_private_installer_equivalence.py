"""Original-free private output hash comparison controls."""
from contextlib import redirect_stdout
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import private_installer_equivalence as eq


class PrivateInstallerEquivalence(unittest.TestCase):
    def fixture(self,tmp):
        root=Path(tmp)/'generated'
        root.mkdir()
        (root/'source.cpp').write_bytes(b'independent source')
        (root/'nested').mkdir()
        (root/'nested'/'source.h').write_bytes(b'independent header')
        return root

    def test_equal_output_and_restore_lookup(self):
        with TemporaryDirectory() as td:
            root=self.fixture(td)
            calls=[]
            def installer(dol,elf,target,host):
                self.assertEqual((dol,elf),(b'dol',b'elf'))
                legacy=all(m.GeneratedRootIndex is eq.LegacyOwners for m in eq.MODULES)
                calls.append(legacy)
                (target/'source.cpp').write_bytes(b'changed source')
                (target/'nested'/'new.h').write_bytes(b'new header')
            out=io.StringIO()
            with redirect_stdout(out):
                eq.compare(b'dol',b'elf',root,root.parent,installer)
            self.assertEqual(calls,[True,False])
            self.assertEqual(out.getvalue().strip(),'NATIVE_INSTALLER_EQUIVALENCE stage=v1462 equal=1 compared_files=3 boot_verified=0')
            self.assertEqual(list(root.parent.iterdir()),[root])
            self.assertTrue(all(m.GeneratedRootIndex is eq.GeneratedRootIndex for m in eq.MODULES))

    def test_byte_and_file_set_mismatch_refuse_and_cleanup(self):
        for fault in ('bytes','file','directory'):
            with self.subTest(fault=fault),TemporaryDirectory() as td:
                root=self.fixture(td)
                def installer(dol,elf,target,host):
                    legacy=eq.MODULES[0].GeneratedRootIndex is eq.LegacyOwners
                    (target/'source.cpp').write_bytes(b'changed')
                    if not legacy:
                        if fault=='bytes':(target/'source.cpp').write_bytes(b'corrupt')
                        elif fault=='file':(target/'new.h').write_bytes(b'extra')
                        else:(target/'extra').mkdir()
                out=io.StringIO()
                with redirect_stdout(out),self.assertRaisesRegex(ValueError,eq.MISMATCH):
                    eq.compare(b'dol',b'elf',root,root.parent,installer)
                self.assertIn('equal=0',out.getvalue())
                self.assertNotIn(str(root),out.getvalue())
                self.assertEqual(list(root.parent.iterdir()),[root])

    def test_legacy_refusal_never_runs_optimized(self):
        with TemporaryDirectory() as td:
            root=self.fixture(td)
            calls=[]
            def refuse(*args):
                calls.append(eq.MODULES[0].GeneratedRootIndex)
                raise ValueError('synthetic refusal')
            with self.assertRaisesRegex(ValueError,'synthetic refusal'):
                eq.compare(b'dol',b'elf',root,root.parent,refuse)
            self.assertEqual(calls,[eq.LegacyOwners])
            self.assertTrue(all(m.GeneratedRootIndex is eq.GeneratedRootIndex for m in eq.MODULES))
            self.assertEqual(list(root.parent.iterdir()),[root])
            self.assertEqual((root/'source.cpp').read_bytes(),b'independent source')

    def test_noop_and_modified_baseline_refuse(self):
        with TemporaryDirectory() as td:
            root=self.fixture(td)
            with self.assertRaisesRegex(ValueError,eq.BASELINE):
                eq.compare(b'dol',b'elf',root,root.parent,lambda *a:None)
            calls=[]
            def mutate(dol,elf,target,host):
                calls.append(target)
                (root/'source.cpp').write_bytes(b'wrong input')
                (target/'source.cpp').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,eq.BASELINE):
                eq.compare(b'dol',b'elf',root,root.parent,mutate)
            self.assertEqual(len(calls),1)

    def test_tree_bounds_and_git_reject_before_install(self):
        with TemporaryDirectory() as td:
            root=self.fixture(td)
            for name in ('MAX_BYTES','MAX_FILES'):
                with patch.object(eq,name,1),self.assertRaisesRegex(ValueError,eq.TREE):
                    eq.manifest(root)
            (root.parent/'.git').mkdir()
            with self.assertRaisesRegex(ValueError,eq.TREE):
                eq.compare(b'dol',b'elf',root,root.parent,lambda *a:self.fail('unexpected install'))

    def test_only_exact_bounded_success_is_public(self):
        with TemporaryDirectory() as td:
            log=Path(td)/'private.log'
            row=b'NATIVE_INSTALLER_EQUIVALENCE stage=v1462 equal=1 compared_files=3 boot_verified=0'
            log.write_bytes(b'private source line\n'+row+b'\n')
            self.assertEqual(eq.public_row(log),row.decode('ascii'))
            for bad in (b'',row+b'\n'+row,row+b' pc=0x12345678',
                        row.replace(b'equal=1',b'equal=0'),
                        row.replace(b'files=3',b'files=30001'),
                        row.replace(b'files=3',b'files=0')):
                log.write_bytes(bad+b'\n')
                with self.assertRaisesRegex(ValueError,eq.ROUTE):
                    eq.public_row(log)

    def test_owner_opt_in_is_default_off(self):
        import inspect
        import prepare_windows_success_ack_callback_v1462 as owner
        from windows_full_build_v426 import build
        self.assertIn("'--compare-owner-index',action='store_true'",inspect.getsource(owner.main))
        self.assertIn('compare(dol,elf,a.generated,HERE,install)',inspect.getsource(owner.main))
        self.assertIn("os.environ.get('UNDERCOVER_PRIVATE_INSTALLER_COMPARE')=='1'",inspect.getsource(build))
        self.assertIn('1800 if compare_index else 600',inspect.getsource(build))
        self.assertIn("public_row(work/'success_ack_callback_observer.log')",inspect.getsource(build))

    def test_deepest_owner_request_requires_comparison_source_gates(self):
        flow=(Path(__file__).resolve().parents[2]/'.github/workflows'/
              'wii-v1462-windows-ack-callback-owner.yml').read_text(encoding='utf-8')
        expr=("UNDERCOVER_PRIVATE_INSTALLER_COMPARE: ${{ github.event_name == 'push' "
              "&& contains(github.event.head_commit.message, '[v1462-owner-run]') && '1' || '0' }}")
        self.assertEqual(flow.count(expr),1)
        self.assertIn("UNDERCOVER_PRIVATE_BUILD_TIMING: '1'",flow)
        self.assertLess(flow.index('needs: source-gates'),flow.index(expr))
        self.assertLess(flow.index('Authenticate private DOL and ELF'),flow.index(expr))
        self.assertLess(flow.index(expr),flow.index('windows_success_ack_callback_full_build_v1462.py (Join-Path'))
        for spec in ('test_private_installer_equivalence.py',
                     'test_installer_owner_equivalence.py','test_successor_staged_ack_dry_run.py',
                     'test_windows_original_prefix_census.py','test_legacy_owner_launch_gates.py',
                     'test_private_build_timing.py','test_generated_owner_index_v1421.py'):
            self.assertIn("'research/native_recomp/"+spec+"'",flow)
            self.assertIn("'"+spec+"',",flow)
        self.assertIn('if: always()',flow)
        self.assertNotIn('upload-artifact',flow)


if __name__=='__main__':
    unittest.main()
