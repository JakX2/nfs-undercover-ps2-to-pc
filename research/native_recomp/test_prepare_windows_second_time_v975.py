#!/usr/bin/env python3
"""Original-free Windows V975 installer authenticating V958 and native labels."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prepare_windows_second_time_v975 import (
    HERE,REQUIRED_BINDING,REQUIRED_SI,REQUIRED_PRIVATE,
    preflight,install,public_reason,
)
from prepare_v939_second_vector import patch_binding as second_vector
from prepare_v951_second_dispatch import patch_binding as second_dispatch
from prepare_v958_second_ack import patch_binding as second_ack
from prepare_v524_si_sampling import patch_si as patch_sampling
from prepare_v529_si_discovery import patch_si as patch_discovery
from prepare_v672_si_ack_route import patch_si as patch_first_ack
from prepare_v777_transfer_return import patch_si as patch_transfer
from prepare_v958_second_ack import patch_si as patch_second_ack_si
from prepare_v975_second_time import shared_label
from prepare_windows_native_rfi_v926 import patch_label as windows_rfi_label
from prepare_v951_second_dispatch import patch_label as second_dispatch_label
from prepare_v667_si_dispatch import DISABLE,RESTORE,TIME

class WindowsSecondTimeInstaller(unittest.TestCase):
    def stage(self,root):
        dest=root/'nWiiRuntime/include/undercover'
        dest.mkdir(parents=True)
        for name in ('wii_second_ack_live_v958.h','wii_second_si_dispatch_v944.h',
                     'wii_second_completion_ack_v950.h',
                     'wii_bounded_ack_call_route_v956.h'):
            (dest/name).write_bytes((HERE/name).read_bytes())
        base=(HERE/'wii_live_irq_return_binding_v922.h').read_text()
        (dest/'wii_live_irq_return_binding_v922.h').write_text(
            second_ack(second_dispatch(second_vector(base))),encoding='utf-8')
        (dest/'wii_si_binding_v512.h').write_text(
            '\n'.join(REQUIRED_SI)+'\n',encoding='utf-8')
        (dest/'v958_private_second_ack.h').write_text(
            '\n'.join(REQUIRED_PRIVATE)+'\n',encoding='utf-8')
        (dest/'wii_handler_suffix_binding_v868.h').write_text(
            'WINDOWS_RFI_CONTEXT_JOIN\n',encoding='utf-8')
        return dest

    def test_authentic_windows_v958_binding_preflight_and_original_delegation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            preflight(root,HERE)
            with patch('prepare_windows_second_time_v975.linux_install') as auth:
                install(b'original',b'elf',root,HERE)
                auth.assert_called_once_with(b'original',b'elf',root,False,False,False)
            bind=dest/'wii_live_irq_return_binding_v922.h'
            old=bind.read_text(encoding='utf-8')
            bind.write_text(old.replace('SiBinding::handoff_second_ack(',''),encoding='utf-8')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            bind.write_text(old,encoding='utf-8')
            preflight(root,HERE)

    def test_missing_and_modified_headers_refused(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            for name in ('wii_second_ack_live_v958.h','wii_second_si_dispatch_v944.h',
                         'wii_second_completion_ack_v950.h',
                         'wii_bounded_ack_call_route_v956.h',
                         'v958_private_second_ack.h'):
                p=dest/name;raw=p.read_bytes()
                p.unlink()
                with self.subTest(missing=name),self.assertRaises(ValueError):
                    preflight(root,HERE)
                p.write_bytes(raw)
            for name in ('wii_second_ack_live_v958.h','wii_second_si_dispatch_v944.h'):
                p=dest/name;raw=p.read_bytes()
                p.write_bytes(raw+b'\n// modified\n')
                with self.subTest(mutation=name),self.assertRaises(ValueError):
                    preflight(root,HERE)
                p.write_bytes(raw)
            private=dest/'v958_private_second_ack.h'
            raw=private.read_text()
            for forged in ('#define UNDERCOVER_V975_PRIVATE_TIME 1\n','time_spans\n'):
                private.write_text(raw+forged)
                with self.assertRaises(ValueError):
                    preflight(root,HERE)
            private.write_text(raw)
            preflight(root,HERE)

    def test_exact_v958_public_si_mmio_patch_chain_before_v975_time(self):
        # The real Windows V960 stage already composes these five public
        # SI patches. V975 must accept precisely that output, not merely
        # a hand-written marker fixture or a duplicate V958 installation.
        base=(HERE/'wii_si_binding_v512.h').read_text(encoding='utf-8')
        original=patch_second_ack_si(patch_transfer(
            patch_first_ack(patch_discovery(patch_sampling(base)))))
        self.assertEqual(original.count('v958::ack.read(active_->controller_,off,value)'),1)
        self.assertEqual(original.count('v958::ack.write(active_->controller_,*off,value)'),1)
        self.assertEqual(original.count('handoff_second_ack(v958::ack'),1)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            si=dest/'wii_si_binding_v512.h'
            si.write_text(original,encoding='utf-8')
            preflight(root,HERE)
            for changed in (
                original.replace('v958::ack.read(active_->controller_,off,value)',
                                 'forged_read(off,value)',1),
                original.replace('v958::ack.write(active_->controller_,*off,value)',
                                 'forged_write(off,value)',1),
                original.replace('handoff_second_ack(v958::ack',
                                 'handoff_second_ack(forged_ack',1),
                original.replace('#include "wii_second_ack_live_v958.h"',
                                 '#include "forged_second_ack.h"',1),
                original+'\\n// duplicated real V958 hook\\n'
                         'v958::ack.read(active_->controller_,off,value)\\n',
            ):
                with self.subTest(mutated=changed[-64:]),self.assertRaises(ValueError):
                    si.write_text(changed,encoding='utf-8')
                    preflight(root,HERE)
            si.write_text(original,encoding='utf-8')
            preflight(root,HERE)
            with self.assertRaises(ValueError):
                patch_second_ack_si(original)

    def test_real_v926_v951_windows_shared_time_labels(self):
        # Both OS shared leaves have V926's authentic pre-tick trace and
        # V922 hook; time has a V951 guard. Do not lose or reorder either.
        word=0x60000000
        for root,shared in ((DISABLE,1),(RESTORE,3),(TIME,0)):
            pc=root
            label=f'loc_{pc:X}: ;\n    // 0x{pc:08X}: {word:08X}\n'
            si='    ctx.si_instruction_boundary();\n'
            tick='    ++ctx.inst_count;\n'
            if root==TIME:
                old=f'    undercover::wii::v709::before(ctx,0x{pc:08x}u,0x{word:08x}u,2u);\n'
                v951=second_dispatch_label(label+tick+si+old,pc,word,root,False)
            else:
                pre=f'    (void)undercover::wii::v868::scheduler_return_trace(0x{pc:08x}u,ctx);\n'
                old=f'    undercover::wii::v709::before(ctx,0x{pc:08x}u,0x{word:08x}u,{shared}u);\n'
                v926=windows_rfi_label(label+pre+tick+si+old,pc,word,shared=shared,
                                       trace='scheduler_return_trace')
                v951=second_dispatch_label(v926,pc,word,root,False)
            result=shared_label(v951,pc,word,root,False)
            self.assertIn(f'undercover::wii::v958::before(ctx,0x{pc:08x}u,0x{word:08x}u,false);',result)
            self.assertLess(result.index('++ctx.inst_count;'),
                            result.index('ctx.si_instruction_boundary();'))
            self.assertLess(result.index('ctx.si_instruction_boundary();'),
                            result.index('v958::before(ctx,'))
            with self.assertRaises(ValueError):
                shared_label(result,pc,word,root,False)

    def test_public_failure_category_only(self):
        for name in ('Windows V975 predecessor ownership','time shared label',
                     'Windows V975 original input size'):
            self.assertEqual(public_reason(ValueError(name)),
                             name.lower().replace(' ','_').replace('-','_').replace('/','_'))
        for private in ('C:\\private\\original.dll','0x80531b34','guest word 0x60000000'):
            self.assertEqual(public_reason(ValueError(private)),'other')
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);self.stage(root)
            for dol,elf in (('bad',b'elf'),(b'dol','bad')):
                with self.assertRaises(ValueError):
                    install(dol,elf,root,HERE)

if __name__=='__main__':
    unittest.main()
