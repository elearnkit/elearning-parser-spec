import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import run


class RunnerTest(unittest.TestCase):
    schema = run.validator("response")
    batch = [("unknown/zip", {}, {"error": "DETECTION"})]
    good = '{"error":"DETECTION"}\n'

    def test_exact_response(self):
        self.assertEqual([], run.compare(self.batch, self.good, self.schema))

    def test_rejects_missing_or_extra_output(self):
        for output in ("", self.good * 2, self.good + "\n"):
            with self.assertRaisesRegex(ValueError, "Expected 1 responses"):
                run.compare(self.batch, output, self.schema)

    def test_rejects_bad_json_wrong_category_and_extra_keys(self):
        for line in ('log', '{"error":"PARSE"}', '{"error":"DETECTION","extra":0}',
                     '{"error":"PARSE","error":"DETECTION"}', '{"error":NaN}'):
            with self.subTest(line=line):
                self.assertTrue(run.compare(self.batch, line, self.schema))

    def test_exact_numbers_types_and_order(self):
        self.assertIsNone(run.difference(run.decode('{"x":1.0,"y":2}'), {"y": 2, "x": 1}))
        self.assertTrue(run.difference(True, 1))
        self.assertTrue(run.difference(run.decode("0.80000000000000001"), run.decode("0.8")))
        self.assertIn("$.ids[0]", run.difference({"ids": ["a", "b"]}, {"ids": ["b", "a"]}))

    def test_schema_matches_format(self):
        case = run.corpus(run.ROOT, self.schema)["cmi5-single"]
        case["details"] = {"unitIds": [], "prerequisites": []}
        with self.assertRaises(ValueError):
            run.validate(self.schema, case, "mixed")

    def test_rejects_orphan_fixtures(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "fixtures" / "extra").mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, "unmatched"):
                run.corpus(root, self.schema)

    def test_zip_has_package_root_and_nested_files(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            package = root / "fixtures" / "test"
            (package / "units").mkdir(parents=True)
            (package / "manifest.xml").write_text("<root/>")
            (package / "units" / "index.html").write_text("lesson")
            directory, archive = run.packages(root, {"test": {}}, root)
            self.assertEqual({"path": str(package.resolve())}, directory[1])
            with ZipFile(archive[1]["path"]) as compressed:
                self.assertEqual(["manifest.xml", "units/index.html"], compressed.namelist())
                self.assertEqual(b"lesson", compressed.read("units/index.html"))
