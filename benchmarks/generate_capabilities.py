#!/usr/bin/env python3
import json
import os

RESULTS_FILE = os.path.join(os.path.dirname(__file__), "output", "results", "2026-07-15_benchmark_v1", "results.json")
CAPABILITIES_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "model-capabilities.json")

with open(RESULTS_FILE) as f:
    results = json.load(f)

summary = results["summary"]
categories = results["categories"]

capabilities = {"models": []}

for model_name, data in summary.items():
    scores = {}
    for cat in sorted(categories):
        val = data["category_scores"].get(cat, None)
        scores[cat] = round(val, 1) if val is not None else None

    capabilities["models"].append({
        "name": model_name,
        "version": "benchmark_2026-07-15",
        "scores": scores,
        "overall": round(data["overall_score"], 1),
        "updated_at": results["timestamp"]
    })

with open(CAPABILITIES_FILE, "w") as f:
    json.dump(capabilities, f, indent=2)

print(f"Capabilities written to {CAPABILITIES_FILE}")
print(json.dumps(capabilities, indent=2))
