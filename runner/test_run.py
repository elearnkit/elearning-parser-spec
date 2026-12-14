import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import run


class RunnerTest(unittest.TestCase):
    schema = run.validator("response")
    batch = [("unknown/zip", {}, {"error": "DETECTION", "errors": [], "warnings": []})]
    good = '{"error":"DETECTION","errors":[],"warnings":[]}\n'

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

    def test_protocol_is_explicit(self):
        schema = run.validator("request")
        for request in ({"path": "/input"}, {"path": "/input", "protocol": 1}):
            with self.assertRaises(ValueError):
                run.validate(schema, request, "request")
        run.validate(schema, {"path": "/input", "protocol": 2}, "request")

    def test_required_metadata_and_types(self):
        result = run.corpus(run.ROOT, self.schema)["scorm12-duration"]
        for key, invalid in (("durationSeconds", -1), ("version", 1), ("manifestFile", ""),
                             ("xapiEnabled", 1), ("multipleLaunchableUnits", "false")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                run.validate(self.schema, result | {key: invalid}, "response")

    def test_diagnostic_multiplicity_and_severity(self):
        cases = run.corpus(run.ROOT, self.schema)
        result = cases["scorm12-two-bad-refs"]
        self.assertEqual(["SCORM12_MISSING_RESOURCE_REF"] * 2, result["errors"])
        self.assertTrue(run.difference(result, result | {"errors": result["errors"][:1]}))
        mixed = cases["scorm2004-mixed-diagnostics"]
        self.assertTrue(run.difference(mixed, mixed | {"errors": mixed["warnings"]}))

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
            self.assertEqual({"path": str(package.resolve()), "protocol": 2}, directory[1])
            with ZipFile(archive[1]["path"]) as compressed:
                self.assertEqual(["manifest.xml", "units/index.html"], compressed.namelist())
                self.assertEqual(b"lesson", compressed.read("units/index.html"))
