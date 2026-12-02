import unittest

from ttl_cache import TTLCache


class TTLCacheTests(unittest.TestCase):
    def setUp(self):
        self.now = 100.0
        self.cache = TTLCache(clock=lambda: self.now)

    def test_each_key_keeps_its_own_deadline(self):
        self.cache.set("short", "first", ttl_seconds=2)
        self.cache.set("long", "second", ttl_seconds=8)
        self.now = 102.0
        self.assertIsNone(self.cache.get("short"))
        self.assertEqual(self.cache.get("long"), "second")
        self.now = 108.0
        self.assertIsNone(self.cache.get("long"))

    def test_expiry_at_deadline(self):
        self.cache.set("build", "passed", ttl_seconds=10)
        self.now = 109.5
        self.assertEqual(self.cache.get("build"), "passed")
        self.now = 110.0
        self.assertIsNone(self.cache.get("build"))

    def test_overwriting_resets_the_deadline(self):
        self.cache.set("build", "queued", ttl_seconds=5)
        self.now = 102.0
        self.cache.set("build", "passed", ttl_seconds=10)
        self.now = 106.0
        self.assertEqual(self.cache.get("build"), "passed")
        self.now = 112.0
        self.assertIsNone(self.cache.get("build"))

    def test_invalid_lifetime_preserves_previous_value(self):
        self.cache.set("build", "passed", ttl_seconds=10)
        with self.assertRaises(ValueError):
            self.cache.set("build", "stale", ttl_seconds=0)
        self.assertEqual(self.cache.get("build"), "passed")

    def test_unknown_key(self):
        self.assertIsNone(self.cache.get("unknown"))
