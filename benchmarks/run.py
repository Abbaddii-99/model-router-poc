#!/usr/bin/env python3
from benchmarks.runner import run_benchmark
import sys


if __name__ == "__main__":
    model_filter = None
    if len(sys.argv) > 1:
        model_filter = sys.argv[1:]

    result = run_benchmark(model_subset=model_filter)
    sys.exit(0 if result["failed"] == 0 else 1)
