# TTL cache lab

A small Python cache for exploring key expiration. Each write sets a lifetime in seconds. Reading an expired key returns `None` and removes the entry. Replacing a key resets its deadline.

```python
from ttl_cache import TTLCache

cache = TTLCache()
cache.set("build:123", "passed", ttl_seconds=60)
assert cache.get("build:123") == "passed"
```

The cache uses a monotonic clock and keeps its data in one process. Tests supply a clock so expiry can be checked without sleeping.

Run the tests with Python 3.10 or later.

```sh
python3 -m unittest -v
```
