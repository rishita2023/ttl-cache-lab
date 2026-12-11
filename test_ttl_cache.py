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

    def test_read_does_not_extend_the_expiry(self):
        self.cache.set("build", "passed", ttl_seconds=10)
        self.now = 109.0
        self.assertEqual(self.cache.get("build"), "passed")
        self.now = 110.0
        self.assertIsNone(self.cache.get("build"))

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

    def test_purge_skips_a_key_already_evicted_by_get(self):
        self.cache.set("build", "done", ttl_seconds=2)
        self.now = 102.0
        self.assertIsNone(self.cache.get("build"))
        self.assertEqual(self.cache.purge_expired(), 0)

    def test_unknown_key(self):
        self.assertIsNone(self.cache.get("unknown"))

    def test_purging_twice_counts_each_expired_key_once(self):
        self.cache.set("build", "done", ttl_seconds=2)
        self.now = 102.0
        self.assertEqual(self.cache.purge_expired(), 1)
        self.assertEqual(self.cache.purge_expired(), 0)

    def test_purge_reclaims_expired_keys_without_a_read(self):
        self.cache.set("past", "old", ttl_seconds=1)
        self.cache.set("deadline", "old", ttl_seconds=5)
        self.cache.set("live", "keep", ttl_seconds=10)
        self.now = 105.0
        self.assertEqual(self.cache.purge_expired(), 2)
        self.assertEqual(self.cache.purge_expired(), 0)
        self.assertEqual(self.cache.get("live"), "keep")

    def test_key_can_be_reused_after_purge(self):
        self.cache.set("build", "old", ttl_seconds=1)
        self.now = 101.0
        self.assertEqual(self.cache.purge_expired(), 1)

        self.cache.set("build", "new", ttl_seconds=5)
        self.assertEqual(self.cache.get("build"), "new")
        self.now = 106.0
        self.assertIsNone(self.cache.get("build"))

    def test_purge_honors_a_replacement_deadline(self):
        self.cache.set("build", "queued", ttl_seconds=1)
        self.cache.set("build", "passed", ttl_seconds=10)
        self.now = 102.0
        self.assertEqual(self.cache.purge_expired(), 0)
        self.assertEqual(self.cache.get("build"), "passed")
