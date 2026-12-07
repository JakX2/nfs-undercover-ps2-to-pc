import tempfile
import unittest
from pathlib import Path
from pc_input_probe import candidates


class ProbeTest(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / 'symbols.tsv'
            p.write_text('addr\tsize\tbind\ttype\tsection\tname\tdemangled\n'
                         '80001000\t8\t1\t2\t.text\ta\tGameFlow::SetState()\n'
                         '80002000\t8\t1\t2\t.text\tb\tIOModule::PollDevices()\n'
                         '80003000\t8\t1\t2\t.text\tc\tGameFlow::Render()\n'
                         '80001000\t8\t1\t2\t.text\td\tGameFlow::State()\n'
                         '80004000\t8\t1\t2\t.data\te\tGameFlow::SetState()\n', encoding='utf-8')
            self.assertEqual([x[1] for x in candidates(p)], [0x80001000, 0x80002000])
            p.write_text('invalid\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                candidates(p)


if __name__ == '__main__':
    unittest.main()
