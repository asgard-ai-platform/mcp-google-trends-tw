#!/usr/bin/env python3
"""Run all MCP-related unit tests (mocked; no secrets required)."""

from __future__ import annotations

import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    os.chdir(_ROOT)
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)
    suite = unittest.defaultTestLoader.discover(
        start_dir=os.path.join(_ROOT, "tests"),
        pattern="test_*.py",
        top_level_dir=_ROOT,
    )
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
