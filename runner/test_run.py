import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import run


class RunnerTest(unittest.TestCase):
    schema = run.validator("response")
    detection = {"error": "DETECTION", "errors": [], "warnings": [], "diagnostics": []}
    batch = [("unknown/zip", {}, detection)]
    good = '{"error":"DETECTION","errors":[],"warnings":[],"diagnostics":[]}\n'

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
        for request in ({"path": "/input"}, {"path": "/input", "protocol": 1},
                        {"path": "/input", "protocol": 2}):
            with self.assertRaises(ValueError):
                run.validate(schema, request, "request")
        run.validate(schema, {"path": "/input", "protocol": 3}, "request")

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

    def test_structured_diagnostic_schema(self):
        result = run.corpus(run.ROOT, self.schema)["aicc-renamed-no-title"]
        record, = result["diagnostics"]
        self.assertEqual({"code": "AICC_MISSING_TITLE", "severity": "ERROR",
                          "location": "compass.crs"}, record)
        for change in ({"code": "UNKNOWN"}, {"severity": "WARNING"}, {"severity": "INFO"},
                       {"location": "/tmp/compass.crs"}, {"location": ".."},
                       {"location": r"C:\compass.crs"}, {"message": "localized"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                run.validate(self.schema, result | {"diagnostics": [record | change]}, "result")
        for field in record:
            with self.subTest(missing=field), self.assertRaises(ValueError):
                partial = {k: v for k, v in record.items() if k != field}
                run.validate(self.schema, result | {"diagnostics": [partial]}, "result")
        with self.assertRaises(ValueError):
            run.validate(self.schema, {"error": "PARSE", "errors": [], "warnings": []}, "v2")

    def test_corpus_requires_matching_diagnostic_order_count_and_source(self):
        name = "scorm12-repeated-warnings"
        result = run.corpus(run.ROOT, self.schema)[name]
        error, first, second = result["diagnostics"]
        self.assertEqual(first, second)
        for records in ([error, first], [first, second, error],
                        [error, first, second | {"location": "missing.xml"}]):
            with self.subTest(records=records), self.assertRaisesRegex(ValueError, "diagnostic"):
                run.validate_diagnostics(result | {"diagnostics": records},
                                         run.ROOT / "fixtures" / name)

    def test_family_fields_reject_invalid_values_and_empty_maps(self):
        cases = run.corpus(run.ROOT, self.schema)
        for name, field, invalid in (
            ("scorm12-mastery-boundaries", "masteryScores", {"scale": 101}),
            ("cmi5-opposite-boundaries", "masteryScores", {"north": -0.01}),
            ("scorm12-item-timeouts", "timeLimitActions", {"final": "stop"}),
            ("scorm2004-objective-and-rollup", "primaryObjectives", {}),
            ("scorm2004-rollup-ordered", "rollupActions", {"chapter-item": []}),
            ("scorm2004-hidden-navigation", "hiddenNavigation", {"scale": ["play"]}),
            ("cmi5-and-passed", "moveOn", {"north": "CompletedAndPassed"}),
            ("tincan-extensions", "extensions", {"level": "basic"}),
            ("tincan-repeated-launch", "localizedLaunches", {"fr": ""}),
        ):
            result = cases[name]
            details = result["details"] | {field: invalid}
            with self.subTest(field=field), self.assertRaises(ValueError):
                run.validate(self.schema, result | {"details": details}, "response")

    def test_ordered_rollup_and_localized_launch_mismatch_paths(self):
        cases = run.corpus(run.ROOT, self.schema)
        for name, field, change, path in (
            ("scorm2004-rollup-ordered", "rollupActions",
             {"chapter-item": ["completed", "satisfied"]}, "chapter-item[0]"),
            ("tincan-repeated-launch", "localizedLaunches",
             {"en-US": "north.html", "fr": "nord.html?lang=fr&view=1#map"}, "en-US"),
        ):
            expected = cases[name]
            actual = expected | {"details": expected["details"] | {field: change}}
            batch = [(name + "/directory", {}, expected)]
            failure, = run.compare(batch, json.dumps(actual), self.schema)
            self.assertIn(f"$.details.{field}.{path}", failure)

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
            self.assertEqual({"path": str(package.resolve()), "protocol": 3}, directory[1])
            with ZipFile(archive[1]["path"]) as compressed:
                self.assertEqual(["manifest.xml", "units/index.html"], compressed.namelist())
                self.assertEqual(b"lesson", compressed.read("units/index.html"))
