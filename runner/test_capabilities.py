import unittest

from capabilities import expected


class CapabilityTest(unittest.TestCase):
    def test_preserves_nested_bytes_and_scale(self):
        data = b'{"metadata":{"moduleType":"CMI5","score":1.00},"valid":true,"validation":{"valid":true}}'
        self.assertEqual(expected(data), (
            "CMI5", '{"moduleType":"CMI5","score":1.00}', '{"valid":true}',
        ))

    def test_fatal_response_does_not_imply_detection(self):
        data = b'{"error":"PARSE","validation":null}'
        self.assertEqual(expected(data), (None, data.decode(), data.decode()))
