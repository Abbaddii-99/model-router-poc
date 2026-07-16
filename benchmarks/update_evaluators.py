#!/usr/bin/env python3
import json
import os

TASKS_DIR = os.path.join(os.path.dirname(__file__), "tasks")

MANUAL_TASKS = [
    "debug-01", "debug-02", "debug-03",
    "refactor-01", "refactor-02", "refactor-03",
    "code_review-01", "code_review-02", "code_review-03",
    "arch_design-01", "arch_design-02", "arch_design-03",
    "doc_gen-01", "doc_gen-02", "doc_gen-03",
    "explain-01", "explain-02", "explain-03",
    "plan-01", "plan-02", "plan-03",
    "research-01", "research-02", "research-03",
    "evaluation-01", "evaluation-02", "evaluation-03",
    "decision_making-01", "decision_making-02", "decision_making-03",
    "tool_usage-01",
    "long_context-01", "long_context-02",
    "agent_execution-01", "agent_execution-02", "agent_execution-03",
    "code_gen-02",  # empty test cases, need rubric
]

count = 0
for root, dirs, files in os.walk(TASKS_DIR):
    for fname in files:
        if not fname.endswith(".json"):
            continue
        path = os.path.join(root, fname)
        with open(path) as f:
            task = json.load(f)
        tid = task["id"]
        if tid in MANUAL_TASKS and task["evaluation"]["method"] == "manual_review":
            task["evaluation"]["method"] = "rubric_auto"
            with open(path, "w") as f:
                json.dump(task, f, indent=2)
            count += 1

print(f"Updated {count} tasks to use rubric_auto evaluator")
