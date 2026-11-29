#!/usr/bin/env python3
"""Fail-closed source-only V981 Windows owner installer and previous-mode isolation."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prepare_windows_second_frontier_v981 import (
    HERE,preflight,install,public_reason,
)
from test_prepare_windows_second_time_v975 import WindowsSecondTimeInstaller

class WindowsSecondFrontierInstaller(unittest.TestCase):
    def stage(self,root):
        return WindowsSecondTimeInstaller().stage(root)

    def test_exact_v960_predecessor_and_original_installer_delegation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            preflight(root,HERE)
            with patch('prepare_windows_second_frontier_v981.linux_install') as auth:
                install(b'original',b'elf',root,HERE)
                auth.assert_called_once_with(b'original',b'elf',root,True,False,False)
            generated=dest/'wii_si_transfer_arguments_v981.h'
            generated.write_text('// installed\n',encoding='utf-8')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            generated.unlink()
            preflight(root,HERE)

    def test_no_repeated_v975_or_modified_original_source(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=self.stage(root)
            private=dest/'v958_private_second_ack.h'
            raw=private.read_text(encoding='utf-8')
            for bad in ('#define UNDERCOVER_V975_PRIVATE_TIME 1\n',
                        '#define UNDERCOVER_V981_PRIVATE_FRONTIER 1\n',
                        'V981_TRANSFER_FRONTIER\n'):
                private.write_text(raw+bad,encoding='utf-8')
                with self.subTest(marker=bad),self.assertRaises(ValueError):
                    preflight(root,HERE)
            private.write_text(raw,encoding='utf-8')
            binding=dest/'wii_live_irq_return_binding_v922.h'
            old=binding.read_text(encoding='utf-8')
            binding.write_text(old.replace('SiBinding::handoff_second_ack(',''),encoding='utf-8')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            binding.write_text(old,encoding='utf-8')
            preflight(root,HERE)

    def test_bad_types_input_sizes_and_private_categories_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);self.stage(root)
            for dol,elf in (('bad',b'elf'),(b'dol','bad')):
                with self.assertRaises(ValueError):
                    install(dol,elf,root,HERE)
        for label in ('Windows V981 transfer arguments',
                      'Windows V981 original input size','time shared tick'):
            self.assertEqual(public_reason(ValueError(label)),
                             label.lower().replace(' ','_').replace('-','_').replace('/','_'))
        for private in ('C:\\private\\game.elf','0x80531b34','guest word 0x60000000'):
            self.assertEqual(public_reason(ValueError(private)),'other')

if __name__=='__main__':
    unittest.main()
