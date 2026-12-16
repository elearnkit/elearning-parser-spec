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


class ElementBindingsTest(unittest.TestCase):
    def test_all_targets_preserve_parent_specific_spellings(self):
        root = Path(__file__).resolve().parents[1] / "bindings"
        table = json.loads((root / "elements.json").read_text())
        expected = {parent: {name.lower(): name for name in names}
                    for parent, names in table.items()}
        for language in ("rust", "typescript", "python"):
            with self.subTest(language=language):
                source = subprocess.check_output(
                    [sys.executable, root / "elements.py", language], text=True)
                generated = json.loads(source[source.index("{"):source.rindex("}") + 1])
                self.assertEqual(expected, generated)
                self.assertEqual(generated["organizations"]["organization"], "organization")
                self.assertNotIn("primaryobjective", generated.get("objectives", {}))
