"""External canonical October pin for PR57's offline graphical regression.

Do not generate or duplicate a second monthly lock in this recipe branch.
Supply the exact file retrieved from the owning image-build pin revision.
"""
import os
from pathlib import Path

from zog.image_build.filesystem import digest
from zog.image_build.metadata import identity
from zog.image_build.pins import load

PIN_REVISION = "ff2d274b63e8ea631b1b538634d7e2adb6848309"
PIN_RELATIVE = "project/pins/2026-10-01/commit-pin.py"
PIN_SHA256 = "64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e"
PIN_IDENTITY = "af13c69b3fbd0deb0e494ec4ff3c9724ec44080b50052431afb211c39f73fd98"
PIN_DATE = "2026-10-01"
PIN = Path(os.environ.get("ZOG_GRAPHICAL_MONTHLY_PIN",
                          Path(__file__).resolve().parents[1] / PIN_RELATIVE))


def require_pin():
    if not PIN.is_file():
        raise AssertionError(
            f"Retrieve {PIN_RELATIVE} at {PIN_REVISION} and set "
            "ZOG_GRAPHICAL_MONTHLY_PIN to that exact file; no test pin fallback")
    if digest(PIN) != PIN_SHA256:
        raise AssertionError("canonical October pin byte digest differs")
    record = load(PIN)
    if record["date"] != PIN_DATE or identity(record) != PIN_IDENTITY:
        raise AssertionError("canonical October pin logical identity differs")
    return record
