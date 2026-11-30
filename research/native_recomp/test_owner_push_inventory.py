import unittest
import yaml
from audit_owner_push_inventory import may_trigger, possible_match, private_jobs, BRANCH


def parse(text):
    return yaml.load(text, Loader=yaml.BaseLoader)


class OwnerPushInventoryTests(unittest.TestCase):
    def test_push_event_shapes(self):
        for text, expected in (('on: push', True),
                               ('on: [pull_request, push]', True),
                               ('on: {workflow_dispatch: {}}', False),
                               ('on: {push: {}}', True),
                               ('on: {push: {tags: ["v*"]}}', False)):
            with self.subTest(text=text):
                self.assertEqual(may_trigger(parse(text), ('x.py',)), expected)

    def test_conservative_path_and_branch_matching(self):
        source=parse('''
on:
  push:
    branches: [research/wii-native-recomp-preflight]
    paths:
      - 'research/native_recomp/**'
      - '!research/native_recomp/private/**'
''')
        self.assertTrue(may_trigger(source, ('research/native_recomp/a.py',)))
        self.assertTrue(may_trigger(source, ('research/native_recomp/private/a.py',)))
        self.assertFalse(may_trigger(source, ('docs/a.md',)))
        self.assertFalse(may_trigger(source, ('research/native_recomp/a.py',), 'other'))
        self.assertTrue(possible_match('**/a.py','a.py'))
        self.assertTrue(possible_match('a/**/b.py','a/b.py'))
        self.assertTrue(possible_match('a[0-9].py','unknown'))
        self.assertFalse(possible_match('!a.py','a.py'))

    def test_private_gate_hints_not_authorization(self):
        source=parse('''
jobs:
  source:
    steps: [{run: test}]
  private:
    if: github.event_name == 'workflow_dispatch' && vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'
    steps: [{run: test}]
  ambiguous:
    if: github.event_name == 'workflow_dispatch' || github.event_name == 'push'
    steps: [{run: WII_ORIGINAL_DOL_ID}]
  tagged:
    if: contains(github.event.head_commit.message, '[v1421-owner-run]')
    steps: [{run: owner-staging}]
  fast:
    if: contains(github.event.head_commit.message, '[legacy-fast-owner-run]')
    steps: [{run: owner-staging}]
''')
        self.assertEqual(private_jobs(source), [
            ('private','manual_only'), ('ambiguous','review'),
            ('tagged','version_marker_review'), ('fast','legacy_explicit_marker')])

    def test_ignore_only_is_not_used_to_hide_workflows(self):
        self.assertTrue(may_trigger(parse('on: {push: {paths-ignore: ["**"]}}'),
                                    ('a.py',), BRANCH))


if __name__ == '__main__':
    unittest.main()
