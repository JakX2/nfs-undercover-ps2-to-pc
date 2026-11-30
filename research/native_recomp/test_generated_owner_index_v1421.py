#!/usr/bin/env python3
"""Original-free regression against the legacy generated-shard scan."""
from pathlib import Path
import re
import unittest

from generated_owner_index_v1421 import GeneratedRootIndex, DEF


def row(root: int, *, symbol='fn', trace=True, extra='') -> str:
    hx=f'{root:X}'
    return (f'void {symbol}_{hx}(CPUContext& ctx) {{\n'
            + (f'    if (nwii::runtime::g_trace_calls && ctx.pc == 0x{hx}) nwii::runtime::trace_call(0x{hx}, ctx);\n'
               if trace else '')
            + extra + '\n}\n')


def legacy(sources: dict[Path,str], root: int) -> Path:
    """Independent literal reproduction of existing owns_root+entry_count."""
    def owns(src: str) -> bool:
        return any(int(m[1].split('_')[1],16)==root for m in DEF.finditer(src))
    pat=re.compile(
        r'(?mi)^\s*if \(nwii::runtime::g_trace_calls && ctx\.pc == 0x'
        +f'{root:X}'+r'\) nwii::runtime::trace_call\(0x'
        +f'{root:X}'+r', ctx\);\s*$')
    owners=[p for p,s in sources.items() if owns(s)]
    count=sum(len(pat.findall(s)) for s in sources.values())
    if len(owners)!=1 or count!=1:
        raise ValueError('postalarm wireless owner')
    return owners[0]


class GeneratedOwnerIndexTests(unittest.TestCase):
    def test_equivalent_to_legacy_one_of_twenty_source_shards(self):
        for style in ('fn','func'):
            sources={Path(f'output_{i:02}.cpp'):
                     row(0x80000000+i*4,symbol=style) for i in range(20)}
            indexed=GeneratedRootIndex(sources,
                tuple(0x80000000+i*4 for i in range(20)))
            for i in range(20):
                address=0x80000000+i*4
                with self.subTest(style=style,index=i):
                    self.assertEqual(indexed.owner(address),
                                     legacy(sources,address))
                    self.assertEqual(indexed.owner(address),
                                     Path(f'output_{i:02}.cpp'))

    def test_missing_doubled_and_noncanonical_entries_refuse(self):
        a,b=Path('output_0.cpp'),Path('output_1.cpp')
        target=0x80004000
        cases=(
            {a:row(target,trace=False)},
            {a:row(target),b:row(target)},
            {a:row(target,trace=False)+
             'if (nwii::runtime::g_trace_calls && ctx.pc == 0x80004000) nwii::runtime::trace_call(0x80004004, ctx);'},
            {a:row(target,trace=False)+
             'if (nwii::runtime::g_trace_calls && ctx.pc == 0x080004000) nwii::runtime::trace_call(0x080004000, ctx);'},
            {a:row(target,trace=False)+
             'if (nwii::runtime::g_trace_calls && ctx.pc == 0x80004000) nwii::runtime::trace_call(0x080004000, ctx);'},
            {a:row(target,trace=False)+
             'if (nwii::runtime::g_trace_calls && ctx.pc == 0x80004000) nwii::runtime::trace_call(0x80004000, ctx);',
             b:'if (nwii::runtime::g_trace_calls && ctx.pc == 0x80004000) nwii::runtime::trace_call(0x80004000, ctx);'},
        )
        for sources in cases:
            with self.subTest(case=list(sources.values())):
                with self.assertRaisesRegex(ValueError,'postalarm wireless owner'):
                    legacy(sources,target)
                with self.assertRaisesRegex(ValueError,'postalarm wireless owner'):
                    GeneratedRootIndex(sources,(target,)).owner(target)

    def test_duplicate_definition_in_one_shard_now_fails_early(self):
        a=Path('output_0.cpp')
        sources={a:row(0x80004000)+row(0x80004000,trace=False)}
        # The old unique-shard check could overlook two function bodies
        # with one debug entry; valid generated C++ must not contain both.
        self.assertEqual(legacy(sources,0x80004000),a)
        with self.assertRaisesRegex(ValueError,'postalarm wireless owner'):
            GeneratedRootIndex(sources,(0x80004000,)).owner(0x80004000)

    def test_mixed_case_and_unknown_root(self):
        a=Path('output_0.cpp')
        lowercase=row(0xABCDEF04).lower().replace('cpucontext& ctx',
                                                    'CPUContext& ctx')
        index=GeneratedRootIndex({a:lowercase},(0xABCDEF04,))
        self.assertEqual(index.owner(0xabcdef04),a)
        with self.assertRaisesRegex(ValueError,'postalarm wireless owner'):
            index.owner(0xABCDEF05)

    def test_invalid_inputs_and_boundary_addresses_fail_closed(self):
        for bad in ({},{Path('file.cpp'):None},{'notpath':row(0x80004000)}):
            with self.subTest(bad=str(bad)[:40]):
                with self.assertRaises(ValueError):
                    GeneratedRootIndex(bad,(0x80004000,))
        index=GeneratedRootIndex({Path('output_0.cpp'):row(0x80004000)},(0x80004000,))
        for bad in (-1,0x100000000,'0x80004000',1.0,False):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                index.owner(bad)

    def test_requested_root_cardinality_and_identity_fail_closed(self):
        src={Path('output_0.cpp'):row(0x80004000)}
        for bad in ((), (0x80004000,0x80004000),
                    tuple(range(65)), (-1,), (0x100000000,),
                    (True,), ('80004000',), [0x80004000],
                    {0x80004000}):
            with self.subTest(bad=str(bad)[:45]):
                with self.assertRaises(ValueError):
                    GeneratedRootIndex(src,bad)
        index=GeneratedRootIndex(src,(0x80004000,))
        self.assertEqual(index.owner(0x80004000),
                         Path('output_0.cpp'))
        with self.assertRaisesRegex(ValueError,'postalarm wireless owner'):
            index.owner(0x80004004)

    def test_live_wireless_installer_uses_single_index_without_weakening_audit(self):
        import inspect
        import prepare_v1119_postalarm_wireless as target
        s=inspect.getsource(target.install)
        self.assertIn('index=GeneratedRootIndex(src,tuple({C,L,*order}))',s)
        self.assertIn('return index.owner(x)',s)
        for guard in ('audit_native([body],outer,rows)',
                      'verify_direct(body,pc,target)',
                      'verify_resume(out,pc,w)',
                      'render_frontier',
                      'postalarm wireless coverage'):
            self.assertIn(guard,s)
        self.assertNotIn('sum(entry_count(s,x)',s)
        self.assertNotIn('owns_root(s,x)',s)

    def test_time_stage_preserves_fixed_refusal_categories(self):
        path=Path('output_0.cpp')
        target=0x80004000
        with self.assertRaisesRegex(ValueError,'^postalarm time tree$'):
            GeneratedRootIndex({},(target,),stage='time')
        for bad in ((), (target, []), (target,target)):
            with self.subTest(bad=bad), self.assertRaisesRegex(
                    ValueError,'^postalarm time owner$'):
                GeneratedRootIndex({path:row(target)},bad,stage='time')
        with self.assertRaisesRegex(ValueError,'^postalarm time owner$'):
            GeneratedRootIndex({path:row(target,trace=False)},(target,),
                               stage='time').owner(target)
        with self.assertRaisesRegex(ValueError,'^generated owner index stage$'):
            GeneratedRootIndex({path:row(target)},(target,),stage='other')

    def test_time_five_roots_same_shard_and_fresh_snapshot(self):
        roots=tuple(0x80004000+i*4 for i in range(5))
        a,b=Path('output_0.cpp'),Path('output_1.cpp')
        sources={a:''.join(row(x) for x in roots[:3]),
                 b:''.join(row(x,symbol='func') for x in roots[3:])}
        index=GeneratedRootIndex(sources,roots,stage='time')
        for x in roots:
            self.assertEqual(index.owner(x),legacy(sources,x))
        # One later installer sees a changed snapshot and must build anew.
        sources[b]+=row(roots[0])
        with self.assertRaisesRegex(ValueError,'^postalarm time owner$'):
            GeneratedRootIndex(sources,roots,stage='time').owner(roots[0])
        # The first index is a snapshot, not an implicitly mutable cache.
        self.assertEqual(index.owner(roots[0]),a)

    def test_live_time_installer_retains_semantic_audits(self):
        import inspect
        import prepare_v1106_postalarm_time as target
        source=inspect.getsource(target.install)
        self.assertIn("index=GeneratedRootIndex(src,tuple({C,T,D,U,R}),stage='time')",source)
        self.assertIn('p=index.owner(addr);source=changes.get(p,src[p])',source)
        for guard in ('exact_function(source,addr)',
                      'verify_direct(body,a,t)',
                      'audit_native([body],outer,expected)',
                      'verify_resume(out,pc,w)',
                      'patch_label(out,pc,w)',
                      'total-len(pcs)!=45',
                      'postalarm time coverage'):
            self.assertIn(guard,source)
        self.assertNotIn('owns_root(',source)
        self.assertNotIn('entry_count(',source)

    def test_wrapper_owner_snapshot_matches_legacy_and_fixed_errors(self):
        roots=tuple(0x80004000+i*4 for i in range(7))
        a,b=Path('output_0.cpp'),Path('output_1.cpp')
        src={a:''.join(row(x) for x in roots[:4]),
             b:''.join(row(x,symbol='func') for x in roots[4:])}
        index=GeneratedRootIndex(src,roots,stage='wrapper')
        for x in roots:
            self.assertEqual(index.owner(x),legacy(src,x))
        with self.assertRaisesRegex(ValueError,'^wrapper tree$'):
            GeneratedRootIndex({},roots,stage='wrapper')
        with self.assertRaisesRegex(ValueError,'^wrapper owner$'):
            index.owner(0x80000000)
        # Duplicate definitions in a single shard are invalid even
        # when only one debug entry exists.
        src[b]+=row(roots[4],trace=False)
        with self.assertRaisesRegex(ValueError,'^wrapper owner$'):
            GeneratedRootIndex(src,roots,stage='wrapper').owner(roots[4])
        self.assertEqual(index.owner(roots[4]),b)

    def test_wrapper_installer_keeps_exact_code_checks(self):
        import inspect
        import prepare_v847_wireless_wrapper as target
        source=inspect.getsource(target.install)
        for marker in ("GeneratedRootIndex(src,tuple({C,L,*order}),stage='wrapper')",
                       'return index.owner(a)',
                       'exact_function(s,a)', 'verify_direct(body,site,dst)',
                       'audit_native([body],outer,rows)',
                       "verify_order(body,pc,w,'v709')",
                       'patch_label(out,pc,w)',
                       "verify_order(out,pc,w,'v847')",
                       'audit_native([body],outer,{L:(L,lw)})',
                       'wrapper call geometry',
                       'wrapper destination'):
            self.assertIn(marker,source)
        self.assertNotIn('owns_root(',source)
        self.assertNotIn('entry_count(',source)

    def test_handler_and_rfi_index_categories_and_snapshot(self):
        roots=tuple(0x80004000+i*4 for i in range(12))
        a,b=Path('output_0.cpp'),Path('output_1.cpp')
        src={a:''.join(row(x) for x in roots[:8]),
             b:''.join(row(x,symbol='func') for x in roots[8:])}
        for stage,category,requested in (
                ('return','postalarm return',roots[:3]),
                ('held return','held return',roots[7:10]),
                ('held epilogue','held epilogue',roots)):
            with self.subTest(stage=stage):
                index=GeneratedRootIndex(src,requested,stage=stage)
                for x in requested:self.assertEqual(index.owner(x),legacy(src,x))
                with self.assertRaisesRegex(ValueError,'^'+category+' tree$'):
                    GeneratedRootIndex({},requested,stage=stage)
                with self.assertRaisesRegex(ValueError,'^'+category+' owner$'):
                    index.owner(0)
                bad=dict(src)
                bad[b]+=row(requested[0],trace=False)
                with self.assertRaisesRegex(ValueError,'^'+category+' owner$'):
                    GeneratedRootIndex(bad,requested,stage=stage).owner(requested[0])
                self.assertEqual(index.owner(requested[0]),legacy(src,requested[0]))

    def test_successor_installers_keep_native_semantic_audits(self):
        import inspect
        import prepare_v1134_postalarm_return as callback
        import prepare_v1146_postalarm_handler_return as handler
        import prepare_v1152_held_epilogue as epilogue
        for mod,markers in (
                (callback,("GeneratedRootIndex(src,tuple({C,R,HANDLER}),stage='return')",
                           'verify_direct(body,call,R)','verify_indirect(body,site)',
                           'verify_resume_dispatch(outer,HANDLER,caller)',
                           'audit_native([body],outer,expected)','patch_return_label(out,pc,w,a==HANDLER)')),
                (handler,("GeneratedRootIndex(src,tuple({HANDLER,R,DISPATCH}),stage='held return')",
                          'audit_shared_alias(src.values(),outer,R,restore)!=16',
                          'verify_resume_dispatch(outer,DISPATCH,resume)',
                          'audit_native([body],outer,check)','patch_restore(out,pc,x)')),
                (epilogue,("stage='held epilogue')",'audit_native(src.values(),outer,expected)',
                           'verify_resume_dispatch(outer,DISPATCH,j)',
                           'verify_direct(body,pc,dst_pc)',
                           'postalarm_handler_dispatch_resume({arg});',
                           'patch_label(out,pc,w,pc in vectors,a in (DISABLE,RESTORE))'))):
            with self.subTest(module=mod.__name__):
                source=inspect.getsource(mod.install)
                for marker in ('return index.owner(a)',*markers):self.assertIn(marker,source)
                self.assertNotIn('owns_root(',source)
                self.assertNotIn('entry_count(',source)


if __name__=='__main__':
    unittest.main()
