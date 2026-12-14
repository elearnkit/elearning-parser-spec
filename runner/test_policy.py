import unittest

from report import markdown, matrix
from version import check


class VersionTest(unittest.TestCase):
    def test_progression(self):
        check("0.1.0-draft.10", "0.1.0-draft.9", True)
        check("0.1.0", "0.1.0-draft.10", True, "v0.1.0")
        check("0.1.0", "0.1.0", False)

    def test_rejects_invalid_versions(self):
        for value in ["00.1.0", "1.0", "1.0.0-draft.0", "v1.0.0", "1.0.0-draft.01"]:
            with self.assertRaises(ValueError):
                check(value)

    def test_rejects_stale_versions_and_wrong_tags(self):
        with self.assertRaises(ValueError):
            check("1.0.0", "1.0.0", True)
        with self.assertRaises(ValueError):
            check("1.0.0-draft.2", "1.0.0")
        with self.assertRaises(ValueError):
            check("1.0.0", tag="v1.0.1")


class MatrixTest(unittest.TestCase):
    def test_counts_failures_for_each_form_and_negative_case(self):
        batch = [(name, {}, {}) for name in ["aicc-pair/zip", "aicc-pair/directory",
                                             "unknown/zip", "tincan-no-launch/directory"]]
        data = matrix(batch, ["aicc-pair/zip: invalid", "unknown/zip $.error: wrong"],
                      "0.1.0", "Example", "abcdef")
        self.assertEqual({"passed": 1, "total": 2}, data["checks"]["AICC"])
        self.assertEqual({"passed": 0, "total": 1}, data["checks"]["Detection"])
        self.assertEqual({"passed": 1, "total": 1}, data["checks"]["Tin Can"])
        self.assertIn("1/2", markdown(data))
