"""Byte-for-byte synthetic installer differential against the prior lookup.

Use existing independent complete generated-tree fixtures. Replace only
the new ownership index with the exact legacy per-root query. The original
metadata, code-shape and staged-write checks still run in both variants.
No owner image or generated original-game code is needed.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from prepare_v709_os_leaves import owns_root, entry_count
import prepare_v1146_postalarm_handler_return as handler
import prepare_v1152_held_epilogue as epilogue
from test_v1146_postalarm_handler_return import HandlerReturnTree
from test_v1152_held_epilogue import HeldEpilogueTree
import prepare_v1161_held_dispatch as dispatcher
import prepare_v1169_third_ack as third_ack
import prepare_v1176_ack_helper as ack_helper
from test_v1161_held_dispatch import HeldDispatcherTree
from test_v1169_third_ack import ThirdAckTree
from test_v1176_ack_helper import AckHelperTree

CASES = ((handler,HandlerReturnTree,3), (epilogue,HeldEpilogueTree,6),
         (dispatcher,HeldDispatcherTree,6), (third_ack,ThirdAckTree,3),
         (ack_helper,AckHelperTree,7))


class LegacyOwners:
    def __init__(self, sources, required, *, stage):
        self.sources = sources
        self.category = stage if stage.startswith('held ') or stage in ('third ACK','ACK helper') else 'postalarm '+stage

    def owner(self, address):
        hits = [p for p,s in self.sources.items() if owns_root(s,address)]
        if len(hits)!=1 or sum(entry_count(s,address) for s in self.sources.values())!=1:
            raise ValueError(self.category+' owner')
        return hits[0]


def colocate(root, count):
    # The independent fixture normally uses one root per shard. Also
    # exercise multiple edited bodies in a single generated C++ shard.
    include = '#include "runtime/cpu_context.h"\n'
    paths = [root/f'output_{i}.cpp' for i in range(count)]
    contents = [p.read_text() for p in paths]
    if any(s.count(include)!=1 for s in contents):
        raise AssertionError('synthetic fixture include shape')
    paths[0].write_text(contents[0]+''.join(s.replace(include,'',1) for s in contents[1:]))
    for p in paths[1:]:
        p.write_text('// unused synthetic shard\n')


class InstallerOwnerEquivalence(unittest.TestCase):
    def test_complete_tree_byte_equivalence(self):
        for module,fixture,count in CASES:
            for grouped in (False,True):
                with self.subTest(installer=module.__name__,grouped=grouped), TemporaryDirectory() as td:
                    root=Path(td)
                    old,new=root/'legacy',root/'indexed'
                    old.mkdir();new.mkdir()
                    helper=fixture()
                    old_data=helper.fixture(old)
                    new_data=helper.fixture(new)
                    if grouped:
                        colocate(old,count)
                        colocate(new,count)
                    before=helper.snapshot(old)
                    self.assertEqual(before,helper.snapshot(new))
                    with patch.object(module,'GeneratedRootIndex',LegacyOwners):
                        helper.run_install(old,old_data)
                    helper.run_install(new,new_data)
                    left,right=helper.snapshot(old),helper.snapshot(new)
                    self.assertNotEqual(before,left)
                    self.assertEqual(set(left),set(right))
                    for file in left:
                        self.assertEqual(left[file],right[file],file)

    def test_duplicate_entry_rejected_without_writes_in_both_modes(self):
        for module,fixture,_ in CASES:
            for old in (False,True):
                with self.subTest(installer=module.__name__,legacy=old), TemporaryDirectory() as td:
                    root=Path(td)
                    helper=fixture()
                    data=helper.fixture(root)
                    entry=next(l for l in (root/'output_0.cpp').read_text().splitlines()
                               if 'g_trace_calls && ctx.pc ==' in l)
                    (root/'output_19.cpp').write_text(entry+'\n')
                    before=helper.snapshot(root)
                    index=LegacyOwners if old else module.GeneratedRootIndex
                    with patch.object(module,'GeneratedRootIndex',index), self.assertRaises(ValueError):
                        helper.run_install(root,data)
                    self.assertEqual(before,helper.snapshot(root))

    def test_deep_successor_audits_remain_active(self):
        import inspect
        for module,required in (
                (dispatcher,("stage='held dispatcher'",'audit_native(src.values(),outer,all_rows)',
                             'verify_direct(body,lr-4,dst)','verify_indirect(body,indirect)')),
                (third_ack,("stage='third ACK'",'verify_bus(bus.read_text())',
                            'audit_native([body],outer,expected_rows)',
                            'verify_direct(body,pc,target)','verify_label(body,pc,w,refused)')),
                (ack_helper,("stage='ACK helper'",'verify_bus(bus.read_text())',
                             'verify_callback_guard(body,callback_site)',
                             'audit_native([body],outer,expected_rows)',
                             'verify_direct(body,pc,dst)','verify_label(body,pc,w,refused)'))):
            with self.subTest(installer=module.__name__):
                source=inspect.getsource(module.install)
                for marker in required:self.assertIn(marker,source)
                self.assertNotIn('sum(entry_count(s,a)',source)
                self.assertNotIn('if owns_root(s,a)',source)


if __name__ == '__main__':
    unittest.main()
