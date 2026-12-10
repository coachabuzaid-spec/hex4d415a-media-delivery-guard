# HEX4D415A Media Delivery Guard

A dependency-free Python metadata preflight library adapted from the local media delivery workflow. Validate delivery names, extensions and categories; plan deterministic collision handling and check SHA-256 equality before a caller performs delivery.

## Usage (Python 3.12+)

Clone this repository or download its release source. From its directory:

```python
from media_delivery_guard import sha256_bytes, delivery_plan

digest = sha256_bytes(b"synthetic example")
print(delivery_plan("input.mp4", "video", "output.mp4", digest, {}))
```

Run tests: `python -m unittest -v`.

## Scope and limitations

Metadata only. Accepts .png, .jpg and .mp4 names; no file decoding or content validation. No filesystem traversal, writing, copying, social account access, scheduling, external services, or publishing. Collision planning is based on caller-supplied inventory, not the live filesystem; a caller must enforce atomic exclusive creation, trusted paths, actual byte hashing and independent approval. A matching digest is not authentication or proof of permission to distribute. A rejected category is for review handling only, never approval to publish. Names are intentionally restricted to a conservative ASCII subset. The library does not guarantee platform-specific filename compatibility beyond its checks.

## License

Apache-2.0. See LICENSE and NOTICE.

## Commercial roadmap

Autonomous Content Publisher: planned USD 39/month per workspace. The full commercial product is not released or offered for purchase. This library is free.
## 0.2.0-beta.1: plan_batch reserves proposed names in memory and detects same-batch reuse and collisions. No filesystem writes, locks, actual digest computation or publication.
