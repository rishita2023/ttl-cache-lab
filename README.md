# TTL cache lab

A small Python cache for exploring key expiration. Each write sets a lifetime in seconds. Reading an expired key returns `None` and removes the entry. Replacing a key resets its deadline. A zero or negative lifetime raises `ValueError` and preserves any previous value for that key.

```python
from ttl_cache import TTLCache

cache = TTLCache()
cache.set("build:123", "passed", ttl_seconds=60)
assert cache.get("build:123") == "passed"
```

The cache uses a monotonic clock and keeps its data in one process. Tests supply a clock so expiry can be checked without sleeping.

Call `cache.purge_expired()` to reclaim keys that expired without another read. It scans the entries once and returns how many it removed. Callers choose when to pay the cost of that scan.

Run the tests with Python 3.10 or later.

```sh
python3 -m unittest -v
```
