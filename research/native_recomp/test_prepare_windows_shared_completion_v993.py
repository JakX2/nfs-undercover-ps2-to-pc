#!/usr/bin/env python3
"""Original-free Windows eighth-edge installer and private preflight contract."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prepare_windows_shared_completion_v993 import (
    HERE, preflight, install, public_reason,
)
from test_prepare_windows_second_time_v975 import WindowsSecondTimeInstaller


class WindowsSharedCompletionInstaller(unittest.TestCase):
    def stage(self, root):
        return WindowsSecondTimeInstaller().stage(root)

    def test_authentic_v960_predecessor_and_eighth_edge_delegation(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dest = self.stage(root)
            preflight(root, HERE)
            with patch('prepare_windows_shared_completion_v993.linux_install') as auth:
                install(b'original', b'elf', root, HERE)
                auth.assert_called_once_with(b'original', b'elf', root, False, True, False)
            private = dest / 'v958_private_second_ack.h'
            old = private.read_text(encoding='utf-8')
            for duplicate in (
                '#define UNDERCOVER_V989_PRIVATE_SHARED 1\n',
                'shared_edges\n', 'completion_time_call\n',
            ):
                private.write_text(old + duplicate, encoding='utf-8')
                with self.subTest(duplicate=duplicate), self.assertRaises(ValueError):
                    preflight(root, HERE)
            private.write_text(old, encoding='utf-8')
            preflight(root, HERE)

    def test_bad_public_predecessor_and_private_words_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dest = self.stage(root)
            public = dest / 'wii_second_ack_live_v958.h'
            before = public.read_bytes()
            public.write_bytes(before + b'\n// modified\n')
            with self.assertRaises(ValueError):
                preflight(root, HERE)
            public.write_bytes(before)
            for dol, elf in (('not-bytes', b'elf'), (b'dol', 'not-bytes')):
                with self.assertRaises(ValueError):
                    install(dol, elf, root, HERE)
            with patch('prepare_windows_shared_completion_v993.linux_install',
                       side_effect=ValueError('shared time geometry')) as auth:
                with self.assertRaisesRegex(ValueError, 'shared time geometry'):
                    install(b'dol', b'elf', root, HERE)
                auth.assert_called_once()

    def test_public_failure_reasons_are_allowlisted(self):
        for message in (
            'Windows V993 predecessor already shared',
            'Windows V993 public shared runtime',
            'Windows V993 original input size',
            'shared time geometry', 'shared time body',
        ):
            self.assertEqual(public_reason(ValueError(message)),
                             message.lower().replace(' ', '_').replace('-', '_'))
        for private in ('C:\\private\\game.elf', '0x80531b34', 'owner source: 0x60000000'):
            self.assertEqual(public_reason(ValueError(private)), 'other')


if __name__ == '__main__':
    unittest.main()
