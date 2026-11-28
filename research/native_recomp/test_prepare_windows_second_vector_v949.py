#!/usr/bin/env python3
"""Original-free Windows V949 staging and native provenance regression."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prepare_windows_second_vector_v949 import (
    HERE,HEADERS,HANDLER_REQUIRED,preflight,install
)

class WindowsSecondVectorInstaller(unittest.TestCase):
    def stage(self,root):
        dest=root/'nWiiRuntime/include/undercover'
        dest.mkdir(parents=True)
        for name in HEADERS:
            (dest/name).write_bytes((HERE/name).read_bytes())
        (dest/'wii_handler_suffix_binding_v868.h').write_text(
            '\n'.join(HANDLER_REQUIRED)+'\n',encoding='utf-8')
        return dest

    def test_exact_windows_rfi_tree_and_original_authenticator_are_required(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            dest=self.stage(root)
            preflight(root,HERE)
            with (patch('prepare_windows_second_vector_v949.geometry',
                        return_value={}) as g,
                  patch('prepare_windows_second_vector_v949.linux_install')
                        as native):
                self.assertEqual(install(b'original',b'elf',root,HERE),59)
                g.assert_called_once_with(b'original',b'elf')
                native.assert_called_once_with(b'original',b'elf',root,HERE)
            with patch('prepare_windows_second_vector_v949.geometry',
                       side_effect=ValueError('bad owner')) as g:
                with self.assertRaises(ValueError):
                    install(b'original',b'elf',root,HERE)
                g.assert_called_once()
            (dest/HEADERS[0]).write_text('not authenticated')
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            with patch('prepare_windows_second_vector_v949.linux_install') as native:
                with self.assertRaises(ValueError):
                    install(b'original',b'elf',root,HERE)
                native.assert_not_called()

    def test_missing_mutated_and_reinstalled_bindings_are_refused(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            dest=self.stage(root)
            handler=dest/'wii_handler_suffix_binding_v868.h'
            original=handler.read_text()
            for marker in HANDLER_REQUIRED:
                with self.subTest(marker=marker):
                    handler.write_text(original.replace(marker,'removed'))
                    with self.assertRaises(ValueError):
                        preflight(root,HERE)
            handler.write_text(original)
            duplicate=original+HANDLER_REQUIRED[0]+'\n'
            handler.write_text(duplicate)
            with self.assertRaises(ValueError):
                preflight(root,HERE)
            handler.write_text(original)
            for name in ('wii_second_vector_v939.h',
                         'v939_private_second_vector.h'):
                with self.subTest(installed=name):
                    p=dest/name
                    p.write_text('already installed')
                    with self.assertRaises(ValueError):
                        preflight(root,HERE)
                    p.unlink()
            for name in HEADERS:
                with self.subTest(header=name):
                    p=dest/name
                    old=p.read_bytes()
                    p.unlink()
                    with self.assertRaises(ValueError):
                        preflight(root,HERE)
                    p.write_bytes(old)
            preflight(root,HERE)

    def test_bad_types_and_input_sizes_are_refused(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            self.stage(root)
            for dol,elf in (
                ('str',b'elf'),(b'original','str'),
                (b'original',b'x'*(64*1024*1024+1)),
            ):
                with self.assertRaises(ValueError):
                    install(dol,elf,root,HERE)

if __name__=='__main__':
    unittest.main()
