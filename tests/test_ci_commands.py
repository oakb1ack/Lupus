"""Check that the commands listed in docs/METHODS.md match the CI workflow."""
import re
import unittest

from src.validate import ROOT


def workflow_commands(text):
    """Return every command in a run step, for one-line and `run: |` steps."""
    commands, block = [], None
    for line in text.splitlines():
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if block is not None and indent > block:
            commands.append(line.strip())
            continue
        block = None
        match = re.match(r'(\s*(?:- )?)run:\s*(.*)', line)
        if match and match[2] == '|':
            block = len(match[1])
        elif match:
            commands.append(match[2])
    return commands


def documented_commands(text):
    """Return the lines of the shell block under "Continuous integration"."""
    section = re.search(r'^## Continuous integration\n(.*?)(?=^##|\Z)', text, re.M | re.S)
    block = section and re.search(r'^```sh\n(.*?)^```', section[1], re.M | re.S)
    if not block:
        raise AssertionError('docs/METHODS.md has no list of CI commands')
    return block[1].splitlines()


class CiCommandTests(unittest.TestCase):
    def test_reads_both_kinds_of_run_step(self):
        text = ('steps:\n  - run: one\n  - name: Several\n    run: |\n'
                '      two\n\n      three\n  - uses: other\n')
        self.assertEqual(workflow_commands(text), ['one', 'two', 'three'])

    def test_documented_commands_match_workflow(self):
        workflow = (ROOT/'.github/workflows/tests.yml').read_text(encoding='utf-8')
        methods = (ROOT/'docs/METHODS.md').read_text(encoding='utf-8')
        # The docs say python3 because some systems have no plain python.
        expected = [re.sub(r'^python ', 'python3 ', c) for c in workflow_commands(workflow)]
        self.assertIn('python3 -m src.snow_audit', expected)
        self.assertEqual(documented_commands(methods), expected)
