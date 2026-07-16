#!/usr/bin/env python3
import json
import os

TASKS_DIR = os.path.join(os.path.dirname(__file__), "tasks")
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "model_responses.json")


def extract_prompts():
    tasks = []
    for root, dirs, files in os.walk(TASKS_DIR):
        for fname in sorted(files):
            if fname.endswith(".json"):
                path = os.path.join(root, fname)
                with open(path) as f:
                    task = json.load(f)
                tasks.append({
                    "id": task["id"],
                    "category": task["category"],
                    "name": task["name"],
                    "prompt": task["prompt"],
                    "response": ""
                })
    return tasks


def main():
    tasks = extract_prompts()
    print(f"Extracted {len(tasks)} tasks to {OUTPUT_FILE}")
    with open(OUTPUT_FILE, "w") as f:
        json.dump(tasks, f, indent=2)
    print(f"Total tasks: {len(tasks)}")
    for t in tasks:
        print(f"  {t['id']}: {t['name']}")


if __name__ == "__main__":
    main()
