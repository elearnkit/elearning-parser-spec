import unittest

from storage import check


class StorageTest(unittest.TestCase):
    def test_rejects_extra_reads_and_wrong_bytes(self):
        paths = ["imsmanifest.xml", "notes/course.xml"]
        request = ["root", dict.fromkeys(paths + ["unrelated.xml"], []), None]
        for wire, reads in [("{}", paths + ["unrelated.xml"]), ("{}", paths[:1]),
                            ("{} ", paths), ("{}", ["missing"])]:
            with self.subTest(reads=reads, wire=wire), self.assertRaises(ValueError):
                check("scorm12-external-lom", request, b"{}", [wire, reads])

    def test_rejects_swallowed_io_failure(self):
        request = ["root", {"imsmanifest.xml": []}, "imsmanifest.xml"]
        with self.assertRaises(ValueError):
            check("storage-error", request, None, ['{"error":"PARSE"}', ["imsmanifest.xml"]])

    def test_warm_cache_and_invalidation_traces(self):
        paths = ["imsmanifest.xml", "notes/course.xml"]
        request = ["root", dict.fromkeys(paths, []), None, {"cache": True}]
        with self.assertRaises(ValueError):
            check("cache-scorm12-external-lom", request, b"{}", ["{}", paths * 2])
        with self.assertRaises(ValueError):
            check("clear-cache", request, b"{}", ["{}", paths])
        check("clear-cache", request, b"{}", ["{}", paths * 2])

    def test_registry_must_read_external_metadata(self):
        request = ["root", {"imsmanifest.xml": []}, None, {"registry": True}]
        with self.assertRaises(ValueError):
            check("registry-scorm12-external-lom", request, b"{}", ["{}", ["imsmanifest.xml"]])

    def test_uncached_reopens_and_interrupted_reads(self):
        paths = ["imsmanifest.xml", "notes/course.xml"]
        request = ["root", dict.fromkeys(paths, []), None, {}]
        for name in ("registry-scorm12-external-lom", "configured-size", "scorm12-external-lom"):
            check(name, request, b"{}", ["{}", [paths[0], *paths]])
        check("bounded-retry", request, b"{}", ["{}", [paths[0]] * 2])
        check("bounded-retry", request, b"{}", ["{}", [paths[0]]])
        with self.assertRaises(ValueError):
            check("bounded-retry", request, b"{}", ["{}", paths])

    def test_reopen_after_early_parser_exit(self):
        request = ["root", {"cmi5.xml": []}, None, {"cache": True}]
        wire = '{"error":"PARSE","validation":null}'
        check("cache-cmi5-malformed", request, wire.encode(), [wire, ["cmi5.xml"] * 2])
