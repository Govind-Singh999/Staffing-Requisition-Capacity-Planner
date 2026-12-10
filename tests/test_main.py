import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from main import analyze, parse_json

class ProjectTests(unittest.TestCase):
    def test_result_01(self):
        self.assertEqual(analyze({'capacity': 3, 'requisitions': [{'id': 'r', 'effort': 5}]}), {'remaining': 0, 'allocated': 3, 'requisitions': [{'id': 'r', 'allocated': 3, 'unfilled': 2}]})

    def test_result_02(self):
        self.assertEqual(analyze({'capacity': 5, 'requisitions': []}), {'remaining': 5, 'allocated': 0, 'requisitions': []})

    def test_result_03(self):
        self.assertEqual(analyze({'capacity': 0, 'requisitions': [{'id': 'r', 'effort': 1}]}), {'remaining': 0, 'allocated': 0, 'requisitions': [{'id': 'r', 'allocated': 0, 'unfilled': 1}]})

    def test_result_04(self):
        self.assertEqual(analyze({'capacity': 4, 'requisitions': [{'id': 'a', 'effort': 2}, {'id': 'b', 'effort': 4}]}), {'remaining': 0, 'allocated': 4, 'requisitions': [{'id': 'a', 'allocated': 2, 'unfilled': 0}, {'id': 'b', 'allocated': 2, 'unfilled': 2}]})

    def test_result_05(self):
        self.assertEqual(analyze({'capacity': 4, 'requisitions': [{'id': 'a', 'effort': 0}]}), {'remaining': 4, 'allocated': 0, 'requisitions': [{'id': 'a', 'allocated': 0, 'unfilled': 0}]})

    def test_result_06(self):
        self.assertEqual(analyze({'capacity': 4, 'requisitions': [{'id': 'a', 'effort': 1}]}), {'remaining': 3, 'allocated': 1, 'requisitions': [{'id': 'a', 'allocated': 1, 'unfilled': 0}]})

    def test_invalid_01(self):
        with self.assertRaises(ValueError): analyze({'capacity': -1, 'requisitions': []})

    def test_invalid_02(self):
        with self.assertRaises(ValueError): analyze({'capacity': True, 'requisitions': []})

    def test_invalid_03(self):
        with self.assertRaises(ValueError): analyze({'capacity': 1, 'requisitions': [{'id': 'a', 'effort': 1}, {'id': 'a', 'effort': 1}]})

    def test_invalid_04(self):
        with self.assertRaises(ValueError): analyze({'capacity': 1, 'requisitions': [{'id': 'a', 'effort': -1}]})

    def test_cli_demo(self):
        run=subprocess.run([sys.executable,'main.py','examples/input.json'],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(run.stdout),json.loads(Path('examples/output.json').read_text()))

    def test_cli_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'bad.json'; path.write_text('{')
            run=subprocess.run([sys.executable,'main.py',str(path)],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError): parse_json('{"a":1,"a":2}')
