"""
Benchmark dataset validation tests.

Validates:
- All 45 task JSON files have valid schema
- All task IDs are unique
- All evaluation methods have registered evaluator plugins
- All categories exist and are consistent
- All rubrics have non-zero point values
- All dependencies are reasonable
"""

import unittest
import json
import os
import re
from pathlib import Path

TASKS_DIR = Path(__file__).parent.parent / "tasks"
EVALUATORS_DIR = Path(__file__).parent.parent / "evaluators"

REQUIRED_TASK_FIELDS = {"id", "category", "name", "description", "prompt", "evaluation", "scoring_rubric", "pass_threshold"}
REQUIRED_EVAL_FIELDS = {"method", "config"}
VALID_CATEGORIES = {
    "agent_execution", "arch_design", "code_gen", "code_review", "debug",
    "decision_making", "doc_gen", "evaluation", "explain", "long_context",
    "plan", "refactor", "research", "test_gen", "tool_usage"
}
TASK_COUNT_BY_CATEGORY = 3
EXPECTED_TOTAL_TASKS = 45


def discover_evaluator_methods():
    methods = set()
    for f in EVALUATORS_DIR.glob("plugin_*.py"):
        content = f.read_text()
        for m in re.findall(r'register\("(\w+)"', content):
            methods.add(m)
    return methods


def load_all_tasks():
    tasks = []
    for f in sorted(TASKS_DIR.rglob("*.json")):
        tasks.append((f, json.loads(f.read_text())))
    return tasks


class TestTaskDatasetFrozen(unittest.TestCase):
    def test_total_tasks(self):
        tasks = load_all_tasks()
        self.assertEqual(len(tasks), EXPECTED_TOTAL_TASKS,
                         f"Expected {EXPECTED_TOTAL_TASKS} tasks, got {len(tasks)}")

    def test_tasks_per_category(self):
        tasks = load_all_tasks()
        counts = {}
        for _, t in tasks:
            counts[t["category"]] = counts.get(t["category"], 0) + 1
        for cat, count in counts.items():
            self.assertEqual(count, TASK_COUNT_BY_CATEGORY,
                             f"Category '{cat}' has {count} tasks, expected {TASK_COUNT_BY_CATEGORY}")

    def test_all_categories_present(self):
        tasks = load_all_tasks()
        categories = set(t["category"] for _, t in tasks)
        self.assertEqual(categories, VALID_CATEGORIES,
                         f"Missing categories: {VALID_CATEGORIES - categories}")

    def test_unique_task_ids(self):
        tasks = load_all_tasks()
        ids = [t["id"] for _, t in tasks]
        duplicates = set([i for i in ids if ids.count(i) > 1])
        self.assertEqual(len(duplicates), 0, f"Duplicate task IDs: {duplicates}")

    def test_id_format(self):
        tasks = load_all_tasks()
        pattern = re.compile(r'^[a-z_]+-\d{2}$')
        for _, t in tasks:
            self.assertRegex(t["id"], pattern,
                             f"Task ID '{t['id']}' does not match pattern 'category-XX'")


class TestTaskSchema(unittest.TestCase):
    def test_required_fields(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            missing = REQUIRED_TASK_FIELDS - set(t.keys())
            self.assertEqual(len(missing), 0,
                             f"{path.name}: missing fields: {missing}")

    def test_evaluation_required_fields(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            missing = REQUIRED_EVAL_FIELDS - set(t["evaluation"].keys())
            self.assertEqual(len(missing), 0,
                             f"{path.name}: evaluation missing: {missing}")

    def test_scoring_rubric_nonempty(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            self.assertGreater(len(t["scoring_rubric"]), 0,
                               f"{path.name}: empty scoring_rubric")

    def test_scoring_rubric_points_positive(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            for i, r in enumerate(t["scoring_rubric"]):
                self.assertGreater(r["points"], 0,
                                   f"{path.name}: rubric[{i}] has non-positive points")

    def test_pass_threshold_range(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            self.assertGreaterEqual(t["pass_threshold"], 0,
                                    f"{path.name}: pass_threshold < 0")
            self.assertLessEqual(t["pass_threshold"], 100,
                                 f"{path.name}: pass_threshold > 100")

    def test_dependencies_is_list(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            self.assertIsInstance(t.get("dependencies", []), list,
                                  f"{path.name}: dependencies must be a list")


class TestEvaluatorCoverage(unittest.TestCase):
    def test_all_eval_methods_have_plugins(self):
        tasks = load_all_tasks()
        registered = discover_evaluator_methods()
        used = set(t["evaluation"]["method"] for _, t in tasks)
        missing = used - registered
        self.assertEqual(len(missing), 0,
                         f"No evaluator plugin for methods: {missing}")

    def test_no_unused_evaluators(self):
        tasks = load_all_tasks()
        registered = discover_evaluator_methods()
        used = set(t["evaluation"]["method"] for _, t in tasks)
        unused = registered - used
        if unused:
            print(f"WARNING: Unused evaluator plugins: {unused}")

    def test_rubric_exists_for_rubric_auto(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            if t["evaluation"]["method"] == "rubric_auto":
                self.assertGreater(len(t["scoring_rubric"]), 0,
                                   f"{path.name}: rubric_auto requires non-empty scoring_rubric")


class TestCategoryConsistency(unittest.TestCase):
    def test_task_id_prefix_matches_category(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            prefix = t["id"].rsplit("-", 1)[0]
            self.assertEqual(prefix, t["category"],
                             f"{path.name}: id prefix '{prefix}' != category '{t['category']}'")

    def test_task_dir_matches_category(self):
        tasks = load_all_tasks()
        for path, t in tasks:
            parent_dir = path.parent.name
            self.assertEqual(parent_dir, t["category"],
                             f"{path.name}: parent dir '{parent_dir}' != category '{t['category']}'")


class TestNegationBugRegression(unittest.TestCase):
    def test_no_in_condition_and_output_does_not_penalize(self):
        from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
        discover_evaluators()
        task = {
            "id": "test-negation",
            "category": "debug",
            "name": "test",
            "prompt": "",
            "evaluation": {"method": "rubric_auto", "config": {}},
            "scoring_rubric": [
                {"condition": "no bug", "points": 100}
            ],
            "pass_threshold": 60
        }
        evaluator = get_evaluator(task)
        result = evaluator.evaluate("There is no bug in the code.")
        self.assertEqual(result["score"], 100,
                         f"Negation bug: score {result['score']} should be 100, not 80")

    def test_not_in_condition_and_output_does_not_penalize(self):
        from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
        discover_evaluators()
        task = {
            "id": "test-negation2",
            "category": "code_review",
            "name": "test",
            "prompt": "",
            "evaluation": {"method": "rubric_auto", "config": {}},
            "scoring_rubric": [
                {"condition": "not plaintext", "points": 100}
            ],
            "pass_threshold": 60
        }
        evaluator = get_evaluator(task)
        result = evaluator.evaluate("do not use plaintext passwords")
        self.assertEqual(result["score"], 100,
                         f"Negation bug: score {result['score']} should be 100, got {result['score']}")


class TestEvaluatorConfig(unittest.TestCase):
    def test_test_gen_tasks_use_test_execution(self):
        tasks = load_all_tasks()
        test_gen_tasks = [t for _, t in tasks if t["category"] == "test_gen"]
        for task in test_gen_tasks:
            self.assertEqual(
                task["evaluation"]["method"], "test_execution",
                f"{task['id']}: must use 'test_execution', not '{task['evaluation']['method']}'"
            )

    def test_test_gen_tasks_have_reference_code(self):
        tasks = load_all_tasks()
        test_gen_tasks = [t for _, t in tasks if t["category"] == "test_gen"]
        for task in test_gen_tasks:
            config = task["evaluation"].get("config", {})
            self.assertIn("reference_code", config,
                          f"{task['id']}: test_execution requires reference_code in config")
            self.assertGreater(len(config["reference_code"]), 0,
                               f"{task['id']}: reference_code must not be empty")


if __name__ == "__main__":
    unittest.main()
