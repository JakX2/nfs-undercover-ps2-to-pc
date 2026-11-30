"""Original-free strict same-PE transport comparison controls."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from same_image_flag_compare import compare, strict_public_summary, MAX_LOG
from test_same_image_flag_compare import input_files, env
from test_windows_success_wireless_return_v1421 import SUCCESS as WIRELESS
from test_windows_success_suffix_v1422 import SUCCESS as SUFFIX

CALL = (b'[CALL] 0x80004000 lr=0x80004004 r3=0x1 r4=0x2 '
        b'r5=0x3 r6=0x4 r7=0x5 r13=0x6 r1=0x7\n')


def flags(root, stage):
    values = env()
    values.update(NWII_TRACE='0', UNDERCOVER_V419_START='1',
                  UNDERCOVER_V1118_POSTALARM_WIRELESS='1',
                  UNDERCOVER_V1224_SRAM_EXPECT='wireless-zero',
                  UNDERCOVER_V1123_POSTALARM_SUFFIX='1' if stage == 'v1422' else '0')
    for key, name in (('UNDERCOVER_V501_EXI_PROFILE', 'exi.txt'),
                      ('UNDERCOVER_V518_SI_PROFILE', 'si.txt')):
        path = root / name
        path.write_bytes(b'independent synthetic profile')
        values[key] = str(path)
    return values


class StrictReturnComparison(unittest.TestCase):
    def test_strict_both_modes_and_reverse_order(self):
        for stage, success in (('v1421', WIRELESS), ('v1422', SUFFIX)):
            with self.subTest(stage=stage), TemporaryDirectory() as td:
                root = Path(td)
                exe, dol, config = input_files(root)
                base = flags(root, stage)
                seen = []
                def run(args, log, seconds, *, env, cwd, timeout_status):
                    seen.append(env['NWII_TRACE_CALLS'])
                    self.assertEqual(args[:2], [exe, dol])
                    self.assertEqual(args[2].read_bytes(), config.read_bytes())
                    self.assertEqual(env['NWII_TRACE'], '0')
                    self.assertEqual(env['UNDERCOVER_V501_EXI_PROFILE'],
                                     base['UNDERCOVER_V501_EXI_PROFILE'])
                    # Insert a canonical debug row just before the terminal:
                    # only the debug-ON audit view may normalize it.
                    prefix, separator, terminal = success[:-1].rpartition(b'\n')
                    self.assertEqual(separator,b'\n')
                    raw = (prefix+b'\n'+CALL+terminal+b'\n'
                           if env['NWII_TRACE_CALLS']=='1' else success)
                    log.write_bytes(raw)
                    timeout_status['expired'] = False
                    return 0
                pair = compare(exe,dol,config,root/'private',base,
                               strict_stage=stage,order=('1','0'),runner=run)
                self.assertEqual(seen,['1','0'])
                self.assertTrue(all(x.strict_return for x in pair))
                summary = strict_public_summary(pair,stage)
                self.assertIn('both_pass=1 path_equivalence=0',summary[0])
                with self.assertRaisesRegex(ValueError,'private_strict_comparison_contract'):
                    strict_public_summary(pair,'v1421' if stage=='v1422' else 'v1422')
                self.assertTrue(all('boot_verified=0' in row for row in summary))
                self.assertNotIn(str(root),'\n'.join(summary))

    def test_damaged_return_timeout_and_unexpected_off_debug_refuse(self):
        cases = ((SUFFIX.replace(b'visits=37',b'visits=36'),0,False),
                 (SUFFIX,126,False),(SUFFIX,0,True),
                 (CALL+SUFFIX,0,False),(SUFFIX+CALL,0,False))
        for raw,rc,expired in cases:
            with self.subTest(rc=rc,expired=expired,case=raw[-70:]), TemporaryDirectory() as td:
                root=Path(td)
                exe,dol,config=input_files(root)
                base=flags(root,'v1422')
                def run(args,log,seconds,*,env,cwd,timeout_status):
                    off=env['NWII_TRACE_CALLS']=='0'
                    log.write_bytes(raw if off else SUFFIX)
                    timeout_status['expired']=expired if off else False
                    return rc if off else 0
                pair=compare(exe,dol,config,root/'private',base,
                             strict_stage='v1422',runner=run)
                self.assertIs(pair[0].strict_return,False)
                self.assertIs(pair[1].strict_return,True)
                self.assertIn('both_pass=0',strict_public_summary(pair,'v1422')[0])

    def test_debug_on_terminal_tail_is_not_normalized(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            exe,dol,config=input_files(root)
            base=flags(root,'v1421')
            def run(args,log,seconds,*,env,cwd,timeout_status):
                log.write_bytes(WIRELESS+(CALL if env['NWII_TRACE_CALLS']=='1' else b''))
                timeout_status['expired']=False
                return 0
            pair=compare(exe,dol,config,root/'private',base,
                         strict_stage='v1421',runner=run)
            self.assertIs(pair[0].strict_return,True)
            self.assertIs(pair[1].strict_return,False)

    def test_fixture_mutation_stops_before_second_launch(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            exe,dol,config=input_files(root)
            base=flags(root,'v1421')
            seen=[]
            def run(args,log,seconds,*,env,cwd,timeout_status):
                seen.append(env['NWII_TRACE_CALLS'])
                Path(env['UNDERCOVER_V501_EXI_PROFILE']).write_bytes(b'changed')
                log.write_bytes(WIRELESS)
                timeout_status['expired']=False
                return 0
            with self.assertRaisesRegex(ValueError,'private_input_modified'):
                compare(exe,dol,config,root/'private',base,
                        strict_stage='v1421',runner=run)
            self.assertEqual(seen,['0'])

    def test_requires_matching_stage_profiles_and_scope_off(self):
        for changed in ({'NWII_TRACE':'1'},{'UNDERCOVER_V419_START':'0'},
                        {'UNDERCOVER_V1224_SRAM_EXPECT':'pattern'},
                        {'UNDERCOVER_V1123_POSTALARM_SUFFIX':'0'},
                        {'UNDERCOVER_V1132_POSTALARM_RETURN':'1'},
                        {'UNDERCOVER_V501_EXI_PROFILE':''}):
            with self.subTest(changed=changed), TemporaryDirectory() as td:
                root=Path(td)
                exe,dol,config=input_files(root)
                base=flags(root,'v1422')
                base.update(changed)
                with self.assertRaises(ValueError):
                    compare(exe,dol,config,root/'private',base,
                            strict_stage='v1422',runner=lambda *a,**k:self.fail('unexpected launch'))
                self.assertFalse((root/'private').exists())

    def test_unbounded_log_not_a_pass(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            exe,dol,config=input_files(root)
            base=flags(root,'v1421')
            def run(args,log,seconds,*,env,cwd,timeout_status):
                log.write_bytes(b'x'*(MAX_LOG+1))
                timeout_status['expired']=False
                return 0
            pair=compare(exe,dol,config,root/'private',base,
                         strict_stage='v1421',runner=run)
            self.assertTrue(all(t.strict_return is None for t in pair))
            self.assertIn('audit=unavailable',strict_public_summary(pair,'v1421')[1])


if __name__ == '__main__':
    unittest.main()
