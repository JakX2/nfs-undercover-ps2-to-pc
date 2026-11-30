#!/usr/bin/env python3
"""Source-only owner-original CI safety and original execution lane isolation.

No game input, GitHub secrets, private translated code or owner job execution.
"""
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
WORKFLOWS=HERE.parent.parent/'.github/workflows'
LANES=(
    ('wii-v954-windows-original-dispatch.yml','v954',
     ('--owner-native-rfi','--owner-native-second-vector','--owner-native-second-dispatch')),
    ('wii-v960-windows-original-second-ack.yml','v960',
     ('--owner-native-rfi','--owner-native-second-vector','--owner-native-second-dispatch',
      '--owner-native-second-ack')),
    ('wii-v970-windows-original-post-ack.yml','v970',
     ('--owner-native-rfi','--owner-native-second-vector','--owner-native-second-dispatch',
      '--owner-native-second-ack','--owner-native-post-ack')),
    ('wii-v975-windows-original-time.yml','v975',
     ('--owner-native-rfi','--owner-native-second-vector','--owner-native-second-dispatch',
      '--owner-native-second-ack','--owner-native-post-ack','--owner-native-second-time')),
    ('wii-v981-windows-original-frontier.yml','v981',
     ('--owner-native-rfi','--owner-native-second-vector','--owner-native-second-dispatch',
      '--owner-native-second-ack','--owner-native-post-ack','--owner-native-second-time',
      '--owner-native-second-frontier')),
)

class WindowsOwnerIsolation(unittest.TestCase):
    def test_owner_job_is_never_an_ordinary_push(self):
        for file,tag,flags in LANES:
            with self.subTest(workflow=file):
                s=(WORKFLOWS/file).read_text(encoding='utf-8')
                self.assertIn('  workflow_dispatch:',s)
                self.assertIn('  push:',s)
                self.assertIn('  source-gates:',s)
                self.assertIn('  owner-original-windows:',s)
                self.assertIn("github.event_name == 'push'",s)
                self.assertIn('github.event_name == '+"'workflow_dispatch'",s)
                self.assertIn("contains(github.event.head_commit.message, '["
                              +tag+"-owner-run]')",s)
                self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",s)
                self.assertIn('needs: source-gates',s)
                self.assertIn('--owner-scope os-si-handler-time',s)
                self.assertIn(' '.join(flags),s)
                self.assertIn('timeout-minutes: 150',s)
                self.assertIn('WII_ORIGINAL_DOL_ID',s)
                self.assertIn('WII_ORIGINAL_ELF_ID',s)
                self.assertIn('Remove original inputs and generated code',s)
                self.assertIn('if: always()',s)
                self.assertNotIn('upload-artifact',s)
                self.assertIn('cancel-in-progress: false',s)

    def test_legacy_full_image_jobs_require_explicit_request(self):
        for file,tag in (('wii-windows-si-continuous.yml','continuous-si'),
                         ('wii-v949-windows-original-second-vector.yml','v949')):
            with self.subTest(workflow=file):
                source=(WORKFLOWS/file).read_text(encoding='utf-8')
                owner=source.split('  owner-original-windows:',1)[1]
                condition=next(line.strip() for line in owner.splitlines() if line.startswith('    if:'))
                expected=("if: github.ref == 'refs/heads/research/wii-native-recomp-preflight' "
                          "&& vars.WII_GHIDRA_PRIVATE_ENABLED == 'true' "
                          "&& (github.event_name == 'workflow_dispatch' || "
                          "(github.event_name == 'push' && contains(github.event.head_commit.message, '["
                          +tag+"-owner-run]')))")
                self.assertEqual(condition,expected)
                self.assertIn('needs: source-gates',owner)
                self.assertIn('if: always()',owner)
                self.assertIn('cancel-in-progress: false',source)
                self.assertNotIn('upload-artifact',source)
                source_job=source.split('  source-gates:',1)[1].split('  owner-original-windows:',1)[0]
                self.assertNotIn('head_commit.message',source_job)
        continuous=(WORKFLOWS/'wii-windows-si-continuous.yml').read_text()
        self.assertIn('if: inputs.native_rfi != true',continuous)
        self.assertIn('if: inputs.native_rfi == true',continuous)

    def test_existing_v949_original_windows_lane_has_no_ack_optin(self):
        original=(WORKFLOWS/'wii-v949-windows-original-second-vector.yml').read_text(encoding='utf-8')
        for flag in ('--owner-native-second-dispatch','--owner-native-second-ack','--owner-native-post-ack','--owner-native-second-time','--owner-native-second-frontier'):
            self.assertNotIn(flag,original)
        matrix=(WORKFLOWS/'wii-windows-si-continuous.yml').read_text(encoding='utf-8')
        for flag in ('--owner-native-second-vector','--owner-native-second-dispatch','--owner-native-second-ack','--owner-native-post-ack','--owner-native-second-time','--owner-native-second-frontier'):
            self.assertNotIn(flag,matrix)

if __name__=='__main__':
    unittest.main()
