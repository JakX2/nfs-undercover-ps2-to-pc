#!/usr/bin/env python3
"""Original-free V954 staging regression tests."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prepare_windows_second_dispatch_v954 import HERE,REQUIRED_BINDING,REQUIRED_HANDLER,preflight,install,public_reason
from prepare_v939_second_vector import patch_binding as patch_v939
from prepare_v951_second_dispatch import patch_binding as patch_v951

class WindowsSecondDispatcherInstaller(unittest.TestCase):
    def stage(self,root):
        dest=root/'nWiiRuntime/include/undercover'
        dest.mkdir(parents=True)
        (dest/'wii_second_vector_v939.h').write_bytes(
            (HERE/'wii_second_vector_v939.h').read_bytes())
        for name in ('v939_private_second_vector.h',
                     'v667_private_si_dispatch_expectations.h'):
            (dest/name).write_text('#pragma once\n',encoding='utf-8')
        (dest/'wii_live_irq_return_binding_v922.h').write_text(
            '\n'.join(REQUIRED_BINDING)+'\n',encoding='utf-8')
        (dest/'wii_handler_suffix_binding_v868.h').write_text(
            '\n'.join(REQUIRED_HANDLER)+'\n',encoding='utf-8')
        (dest/'wii_irq_return_witness_v482.h').write_text(
            '#include "wii_si_dispatch_v667.h"\n'
            '        si_dispatch_pi_reads.record(write,address,width,value,native);\n',encoding='utf-8')
        return dest
    def test_parent_identity_required_before_original_installer(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            dest=self.stage(root)
            preflight(root,HERE)
            with patch('prepare_windows_second_dispatch_v954.linux_install') as native:
                install(b'original',b'elf',root,HERE)
                native.assert_called_once_with(b'original',b'elf',root,HERE)
            (dest/'wii_second_vector_v939.h').write_text('forged')
            with patch('prepare_windows_second_dispatch_v954.linux_install') as native:
                with self.assertRaises(ValueError):
                    install(b'original',b'elf',root,HERE)
                native.assert_not_called()
    def test_missing_mutated_and_reinstalled_hooks_refused(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            dest=self.stage(root)
            for name in ('wii_second_vector_v939.h','v939_private_second_vector.h',
                         'v667_private_si_dispatch_expectations.h'):
                p=dest/name;old=p.read_bytes();p.unlink()
                with self.subTest(missing=name),self.assertRaises(ValueError):preflight(root,HERE)
                p.write_bytes(old)
            binding=dest/'wii_live_irq_return_binding_v922.h'
            old=binding.read_text()
            for marker in REQUIRED_BINDING:
                binding.write_text(old.replace(marker,'removed'))
                with self.subTest(marker=marker),self.assertRaises(ValueError):preflight(root,HERE)
            binding.write_text(old+'second_dispatch_active_now()\n')
            with self.assertRaises(ValueError):preflight(root,HERE)
            binding.write_text(old)
            added=dest/'wii_second_si_dispatch_v944.h';added.write_text('installed')
            with self.assertRaises(ValueError):preflight(root,HERE)
            added.unlink()
            handler=dest/'wii_handler_suffix_binding_v868.h'
            old=handler.read_text()
            for marker in REQUIRED_HANDLER:
                handler.write_text(old.replace(marker,'removed'))
                with self.subTest(marker=marker),self.assertRaises(ValueError):preflight(root,HERE)
            handler.write_text(old);preflight(root,HERE)
    def test_public_failure_diagnostics_never_expose_owner_data(self):
        for label in ('second dispatcher tick','second dispatcher pre-tick',
                      'Windows V954 RFI/vector ownership','second dispatcher coverage'):
            self.assertEqual(public_reason(ValueError(label)),label.lower().replace(' ','_').replace('-','_').replace('/','_'))
        for private in ('0x80526a3c','guest 0x80526a3c word 0x60000000',
                        'D:\\private\\NfsMWRelease.dol','unexpected syntax'):
            self.assertEqual(public_reason(ValueError(private)),'other')
        self.assertEqual(public_reason(OSError('private content')),'other')

    def test_authentic_v939_to_v951_host_binding_composition(self):
        # Use the actual V922 native runtime binding, not merely a
        # hand-written set of marker lines. The V939 stage has a distinct
        # order-sensitive observe/poll handshake and must remain intact.
        v922=(HERE/'wii_live_irq_return_binding_v922.h').read_text(encoding='utf-8')
        original=patch_v939(v922)
        self.assertIn('if(!second_enabled())std::_Exit(0);',original)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            binding=dest/'wii_live_irq_return_binding_v922.h'
            binding.write_text(original,encoding='utf-8')
            preflight(root,HERE)
            composed=patch_v951(original)
            self.assertEqual(composed.count('V951_DISPATCH_RESULT'),1)
            self.assertEqual(composed.count('second_dispatch_mmio=&second_dispatch;'),1)
            self.assertEqual(composed.count('inline thread_local SecondVectorWitness second(second_expected);'),1)
            binding.write_text(composed,encoding='utf-8')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            binding.write_text(original.replace('if(!second_enabled())std::_Exit(0);',''))
            with self.assertRaises(ValueError):
                preflight(root,HERE)

    def test_bad_types_refused(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);self.stage(root)
            for dol,elf in (('bad',b'elf'),(b'dol','bad')):
                with self.assertRaises(ValueError):install(dol,elf,root,HERE)
if __name__=='__main__':
    unittest.main()
