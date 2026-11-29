#!/usr/bin/env python3
"""Fail-closed original-free V960 installer composition and provenance."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prepare_windows_second_ack_v960 import (
    HERE,REQUIRED_BINDING,REQUIRED_HANDLER,REQUIRED_SI,preflight,install,public_reason,
)
from prepare_v524_si_sampling import patch_si as patch_sampling
from prepare_v529_si_discovery import patch_si as patch_discovery
from prepare_v672_si_ack_route import patch_si as patch_first_ack
from prepare_v777_transfer_return import patch_si as patch_transfer
from prepare_v939_second_vector import patch_binding as patch_vector_binding
from prepare_v951_second_dispatch import patch_binding as patch_dispatch_binding
from prepare_v958_second_ack import patch_binding as patch_second_ack_binding
from prepare_v958_second_ack import patch_si as patch_second_ack_si

class WindowsSecondAckInstaller(unittest.TestCase):
    def stage(self,root):
        dest=root/'nWiiRuntime/include/undercover'
        dest.mkdir(parents=True)
        (dest/'wii_second_si_dispatch_v944.h').write_bytes(
            (HERE/'wii_second_si_dispatch_v944.h').read_bytes())
        for name in ('v939_private_second_vector.h',
                     'v667_private_si_dispatch_expectations.h',
                     'wii_postack_transfer_device_v771.h'):
            (dest/name).write_text('#pragma once\n',encoding='utf-8')
        (dest/'wii_live_irq_return_binding_v922.h').write_text(
            '\n'.join(REQUIRED_BINDING)+'\n',encoding='utf-8')
        (dest/'wii_handler_suffix_binding_v868.h').write_text(
            '\n'.join(REQUIRED_HANDLER)+'\n',encoding='utf-8')
        (dest/'wii_si_binding_v512.h').write_text(
            '\n'.join(REQUIRED_SI)+
            '\nsi_transfer_device.stage()\nsi_transfer_device.stage()\n'
            'si_completion_ack_trace.phase()\n'
            'si_completion_ack_trace.phase()\n'
            'si_completion_ack_trace.phase()\n',encoding='utf-8')
        return dest

    def test_authenticated_source_and_owner_installer_delegation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            preflight(root,HERE)
            with patch('prepare_windows_second_ack_v960.linux_install') as auth:
                install(b'original',b'elf',root,HERE)
                auth.assert_called_once_with(b'original',b'elf',root,HERE)
            (dest/'wii_second_si_dispatch_v944.h').write_text('forged',encoding='utf-8')
            with patch('prepare_windows_second_ack_v960.linux_install') as auth:
                with self.assertRaises(ValueError):
                    install(b'original',b'elf',root,HERE)
                auth.assert_not_called()

    def test_missing_mutated_and_reinstalled_paths_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            for name in ('wii_second_si_dispatch_v944.h','v939_private_second_vector.h',
                         'v667_private_si_dispatch_expectations.h',
                         'wii_postack_transfer_device_v771.h'):
                p=dest/name;original=p.read_bytes();p.unlink()
                with self.subTest(missing=name),self.assertRaises(ValueError):
                    preflight(root,HERE)
                p.write_bytes(original)
            for name,markers in (
                ('wii_live_irq_return_binding_v922.h',REQUIRED_BINDING),
                ('wii_handler_suffix_binding_v868.h',REQUIRED_HANDLER),
                ('wii_si_binding_v512.h',REQUIRED_SI),
            ):
                p=dest/name;original=p.read_text()
                for marker in markers:
                    with self.subTest(file=name,marker=marker):
                        p.write_text(original.replace(marker,'forged'),encoding='utf-8')
                        with self.assertRaises(ValueError):preflight(root,HERE)
                p.write_text(original,encoding='utf-8')
            p=dest/'wii_second_ack_live_v958.h'
            p.write_text('installed',encoding='utf-8')
            with self.assertRaises(ValueError):preflight(root,HERE)
            p.unlink()
            preflight(root,HERE)


    def test_exact_v777_native_si_read_write_composition(self):
        # Apply the production source patches to the real SI binding instead
        # of relying only on a hand-written preflight marker fixture.
        raw=(HERE/'wii_si_binding_v512.h').read_text(encoding='utf-8')
        full=patch_transfer(patch_first_ack(patch_discovery(patch_sampling(raw))))
        self.assertEqual(full.count('si_transfer_device.stage()'),2)
        self.assertEqual(full.count('si_completion_ack_trace.phase()'),3)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            si=dest/'wii_si_binding_v512.h'
            si.write_text(full,encoding='utf-8')
            preflight(root,HERE)
            for changed in (
                full.replace('si_transfer_device.stage()','broken.stage()',1),
                full.replace('si_transfer_device.stage()','si_transfer_device.stage() or si_transfer_device.stage()',1),
                full.replace('si_completion_ack_trace.phase()','forged_phase()',1),
                full.replace('si_completion_ack_trace.phase()','si_completion_ack_trace.phase() or si_completion_ack_trace.phase()',1),
            ):
                si.write_text(changed,encoding='utf-8')
                with self.assertRaises(ValueError):
                    preflight(root,HERE)

    def test_exact_v939_v951_v958_binding_and_v672_v777_si_composition(self):
        # Exercise the actual public RFI, vector, dispatcher, original ACK,
        # and transfer MMIO patchers together. No proprietary executable,
        # translated instruction shard or private owner fixture is involved.
        base=(HERE/'wii_live_irq_return_binding_v922.h').read_text(encoding='utf-8')
        raw=(HERE/'wii_si_binding_v512.h').read_text(encoding='utf-8')
        v954=patch_dispatch_binding(patch_vector_binding(base))
        v777=patch_transfer(patch_first_ack(patch_discovery(patch_sampling(raw))))
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            binding=dest/'wii_live_irq_return_binding_v922.h'
            si=dest/'wii_si_binding_v512.h'
            binding.write_text(v954,encoding='utf-8')
            si.write_text(v777,encoding='utf-8')
            preflight(root,HERE)
            v960=patch_second_ack_binding(v954)
            v960_si=patch_second_ack_si(v777)
            self.assertEqual(v960.count('SiBinding::handoff_second_ack('),1)
            self.assertEqual(v960.count('if(v958::active())return v958::poll(c);'),1)
            self.assertEqual(v960.count('if(v958::active()){v958::observe(pc,c);return;}'),1)
            self.assertEqual(v960_si.count('v958::ack.read(active_->controller_,off,value)'),1)
            self.assertEqual(v960_si.count('v958::ack.write(active_->controller_,*off,value)'),1)
            self.assertEqual(v960_si.count('handoff_second_ack(v958::ack'),1)
            binding.write_text(v960,encoding='utf-8')
            si.write_text(v960_si,encoding='utf-8')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            with self.assertRaises(ValueError):
                patch_second_ack_binding(v960)
            with self.assertRaises(ValueError):
                patch_second_ack_si(v960_si)
            binding.write_text(v954,encoding='utf-8')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            si.write_text(v777,encoding='utf-8')
            preflight(root,HERE)

    def test_public_failure_diagnostics_are_category_only(self):
        for name in ('Windows V960 predecessor ownership','second ACK tick',
                     'second ACK hook','Windows V960 repeated ACK install'):
            self.assertEqual(public_reason(ValueError(name)),name.lower().replace(' ','_').replace('-','_').replace('/','_'))
        for private in ('0x80531b34','guest address 0x80531b34',
                        'D:\\private\\NfsMWRelease.dol','unexpected input'):
            self.assertEqual(public_reason(ValueError(private)),'other')
        self.assertEqual(public_reason(OSError('private trace')),'other')

    def test_bad_types_and_sizes_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);self.stage(root)
            for dol,elf in (('bad',b'elf'),(b'dol','bad')):
                with self.assertRaises(ValueError):
                    install(dol,elf,root,HERE)

if __name__=='__main__':
    unittest.main()
