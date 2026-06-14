from __future__ import annotations

import os
import time
import uuid


def uuid7() -> uuid.UUID:
    """Generate a UUID version 7 per RFC 9562.

    Python 3.14 adds ``uuid.uuid7`` to the standard library. This helper
    provides the same identifier format for the project's Python 3.13 runtime.
    """
    unix_ts_ms = int(time.time() * 1000) & 0xFFFF_FFFF_FFFF
    random_bytes = os.urandom(10)

    value_bytes = bytearray(16)
    value_bytes[0:6] = unix_ts_ms.to_bytes(6, "big")
    value_bytes[6] = (random_bytes[0] & 0x0F) | 0x70
    value_bytes[7] = random_bytes[1]
    value_bytes[8] = (random_bytes[2] & 0x3F) | 0x80
    value_bytes[9:16] = random_bytes[3:10]

    return uuid.UUID(bytes=bytes(value_bytes))
