import json
import subprocess
import sys
import unittest
from pathlib import Path


class RustBindingsTest(unittest.TestCase):
    def test_embedded_table_matches_source(self):
        root = Path(__file__).resolve().parents[1] / "bindings"
        data = subprocess.check_output([sys.executable, root / "generate.py", "rust"])
        self.assertEqual(json.loads(data), json.loads((root / "xml.json").read_text()))
