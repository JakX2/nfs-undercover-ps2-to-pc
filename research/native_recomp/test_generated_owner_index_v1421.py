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


if __name__=='__main__':
    unittest.main()
