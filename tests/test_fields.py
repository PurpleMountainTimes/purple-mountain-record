"""Run with: python tests/test_fields.py"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pipeline"))
from fields import fields_for  # noqa: E402

CASES = [
    ("Machine Learning for Satellite Anomaly Detection", ["AI", "Space"]),
    ("Compact Optical Clock for Navigation", ["Quantum"]),
    ("Autonomous Drone Inspection of Bridges", ["Robotics"]),
    ("Low-Cost Water Filter", []),
    ("Trapped-Ion Qubit Control Electronics", ["Quantum"]),
]

failed = 0
for title, expected in CASES:
    got = fields_for(title)
    if got != expected:
        failed += 1
        print(f"FAIL: {title!r} gave {got}, expected {expected}")
print("all passed" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
