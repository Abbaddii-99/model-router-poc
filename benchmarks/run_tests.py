#!/usr/bin/env python3
"""Run validation tests (fast, no network required)."""
import unittest
import sys

loader = unittest.TestLoader()
suite = loader.discover("benchmarks/tests", pattern="test_task_validation.py")
runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
