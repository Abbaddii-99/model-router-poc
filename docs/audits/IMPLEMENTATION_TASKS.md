# Implementation Tasks

## T-001: Fix Negation Bug in RubricEvaluator

**Description**: Remove negation detection logic from `_score_criterion` and `_extract_negations` in `plugin_rubric.py`. The negation penalty penalizes correct answers (e.g., "there is no bug" in debug-03).

**Files to modify**:
- `benchmarks/evaluators/plugin_rubric.py` — lines 54-62 (delete), lines 73-82 (simplify)

**Expected code change**:
```python
# DELETE entire _extract_negations method (lines 54-62)
# REMOVE FROM _score_criterion (lines 73-82):
#     has_negation_content = False
#     for neg in negations:
#         if neg in output_lower:
#             has_negation_content = True
#     ...
#     if has_negation_content:
#         return int(points * 0.6)

# AFTER: _score_criterion simplified
def _score_criterion(self, condition, keywords, negations, output, points):
    output_lower = output.lower()
    matches = sum(1 for kw in keywords if kw in output_lower)
    total = max(len(keywords), 1)
    threshold = 0.4 if len(keywords) <= 3 else 0.3
    return points if matches / total >= threshold else 0
```

**Validation commands**:
```bash
# Run existing provider tests (structural, no negation-specific test yet)
cd /root/model-router-poc
python3 -m pytest benchmarks/tests/test_task_validation.py -v

# Manually verify debug-03 trace
python3 -c "
from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
discover_evaluators()
task = {'id': 'debug-03', 'evaluation': {'method': 'rubric_auto', 'config': {}},
        'scoring_rubric': [{'condition': 'Correctly states there is no bug (code is correct)', 'points': 50},
                          {'condition': 'Explains that it terminates because i always increments', 'points': 50}],
        'pass_threshold': 60}
evaluator = get_evaluator(task)
result = evaluator.evaluate('There is no bug in this function. The variable i always increments.')
print(f'Score: {result[\"score\"]}')  # Should be 100, not 80
assert result['score'] == 100, f'Expected 100, got {result[\"score\"]}'
"
```

**Rollback**: `git checkout benchmarks/evaluators/plugin_rubric.py`

**Acceptance criteria**: `debug-03` produces score 100 when model output is "There is no bug in this function."

---

## T-002: Switch test_gen Tasks to test_execution

**Description**: Change `"method"` from `"rubric_auto"` to `"test_execution"` in all three test_gen task files.

**Files to modify**:
- `benchmarks/tasks/test_gen/test_gen-01.json:8`
- `benchmarks/tasks/test_gen/test_gen-02.json:8`
- `benchmarks/tasks/test_gen/test_gen-03.json:8`

**Expected code change** (per file):
```json
// Line 8: change "rubric_auto" to "test_execution"
"evaluation": {
    "method": "test_execution",
    "config": {
        "reference_code": "...",  // unchanged
        "timeout_s": 30          // unchanged
    }
}
```

**Validation commands**:
```bash
# Run validation tests (will verify evaluator coverage)
cd /root/model-router-poc
python3 benchmarks/run_tests.py

# Verify correct evaluator selection
python3 -c "
from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
import json
discover_evaluators()
task = json.load(open('benchmarks/tasks/test_gen/test_gen-01.json'))
evaluator = get_evaluator(task)
print(type(evaluator).__name__)  # Should be TestExecutionEvaluator
assert 'TestExecutionEvaluator' in type(evaluator).__name__
"
```

**Rollback**: Revert the method string in each file.

**Acceptance criteria**: All 16 validation tests pass. `get_evaluator` returns `TestExecutionEvaluator` for test_gen tasks.

---

## T-003: Add Security Sandbox to Code Execution Evaluators

**Description**: Run model output as `nobody` user in `subprocess.run` calls in `exact_execution` and `test_execution` evaluators.

**Files to modify**:
- `benchmarks/evaluators/plugin_exact_exec.py` — line 46-49
- `benchmarks/evaluators/plugin_tests.py` — line 26-29

**Expected code change** (both files):
```python
import os
import pwd

nobody = pwd.getpwnam("nobody")

# Before:
result = subprocess.run(
    ["python3", full_path],
    capture_output=True, text=True, timeout=timeout_s, cwd=tmpdir
)

# After:
result = subprocess.run(
    ["python3", full_path],
    capture_output=True, text=True, timeout=timeout_s, cwd=tmpdir,
    preexec_fn=lambda: os.setuid(nobody.pw_uid)
)
```

**Validation commands**:
```bash
cd /root/model-router-poc
python3 -c "
import pwd, os
nobody = pwd.getpwnam('nobody')
print(f'nobody UID: {nobody.pw_uid}')
print(f'Test: {os.setuid(nobody.pw_uid)}')  # Should succeed without error
os.setuid(0)  # back to root (if running as root)
"
```

**Rollback**: Remove `preexec_fn` parameter from `subprocess.run` calls.

**Acceptance criteria**: `exact_execution` and `test_execution` evaluators create temp files, setuid to nobody, execute, and clean up without errors.

---

## T-004: Rename research → knowledge_recall

**Description**: Move directory and update all references.

**Commands**:
```bash
cd /root/model-router-poc
mv benchmarks/tasks/research benchmarks/tasks/knowledge_recall

# Update each file's id and category
for f in benchmarks/tasks/knowledge_recall/*.json; do
    python3 -c "
import json
with open('$f') as fh:
    task = json.load(fh)
task['id'] = task['id'].replace('research-', 'knowledge_recall-')
task['category'] = 'knowledge_recall'
with open('$f', 'w') as fh:
    json.dump(task, fh, indent=2)
"
done
```

**Files to modify**:
- `benchmarks/tests/test_task_validation.py:25` — update `VALID_CATEGORIES`
- 3 task JSON files under new directory

**Validation commands**:
```bash
cd /root/model-router-poc
python3 benchmarks/run_tests.py
# All 16 tests must pass
```

**Rollback**: `git checkout benchmarks/tasks/research/ benchmarks/tests/test_task_validation.py`

**Acceptance criteria**: All validation tests pass, category is `knowledge_recall` in task files.

---

## T-005: Add Confidence Intervals to Scores

**Description**: Implement bootstrap CI computation for category scores.

**Files to modify**:
- `benchmarks/runner.py` — add CI computation after category average
- `benchmarks/reports/report.py` — display CIs in markdown and CSV reports

**Expected code change** (runner.py, after line 123):
```python
import random

def bootstrap_ci(self, scores, n_resamples=1000, ci=0.95):
    if len(scores) < 2:
        return (scores[0] if scores else 0, scores[0] if scores else 0)
    n = len(scores)
    means = []
    for _ in range(n_resamples):
        sample = [random.choice(scores) for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lower_idx = int((1 - ci) / 2 * n_resamples)
    upper_idx = int((1 + ci) / 2 * n_resamples)
    return (means[lower_idx], means[upper_idx])
```

**Validation commands**:
```bash
cd /root/model-router-poc
python3 -c "
import sys; sys.path.insert(0, '.')
from benchmarks.runner import bootstrap_ci
# Test with known data
ci = bootstrap_ci('test', dummy_func_or_what)
# Actually, let's test inline
import random
random.seed(42)
# ... test the function
"
```

**Rollback**: Revert runner.py and report.py changes.

**Acceptance criteria**: Category scores in reports show 95% CI (e.g., `67.1 (95% CI: 51-83)`).

---

## T-006: Add Task Difficulty Weights

**Description**: Add optional `"weight"` field to task JSON files and update runner for weighted averages.

**Files to modify**:
- All 45 task JSON files — add `"weight": <float>`
- `benchmarks/runner.py:90,122-127` — use weighted sum

**Expected code change** (runner.py):
```python
# In task evaluation loop (line ~90):
task_weight = task.get("weight", 1.0)
cat_weighted_sum += score * task_weight
cat_weight_sum += task_weight

# At end of category block (line ~122-123):
if cat_weight_sum > 0:
    model_cat_scores[cat] = cat_weighted_sum / cat_weight_sum
```

**Weight assignments**:
- Weight 1.0: fizzbuzz, docstring, basic explanations
- Weight 1.5: standard code tasks, debug, code review
- Weight 2.0: architecture design, evaluation with trade-offs, multi-file security review
- Weight 2.5: agent execution, complex planning

**Validation commands**:
```bash
cd /root/model-router-poc
python3 benchmarks/run.py "DeepSeek V4 Flash Free"
# Verify category scores differ from v1 run (due to weighting)
```

**Rollback**: Remove `weight` fields from tasks, revert runner.py.

**Acceptance criteria**: Category scores are weighted averages, not arithmetic means. Weight field is optional (default 1.0).

---

## T-007: Add Negation Bug Unit Test

**Description**: Add a specific test case that verifies the negation bug is fixed and won't regress.

**Files to modify**:
- `benchmarks/tests/test_task_validation.py` — OR new test file `benchmarks/tests/test_evaluators.py`

**Expected code change**:
```python
class TestRubricEvaluator(unittest.TestCase):
    def test_negation_word_in_condition_does_not_penalize_output(self):
        from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
        discover_evaluators()
        
        task = {
            "id": "test-negation",
            "category": "debug",
            "name": "test",
            "prompt": "",
            "evaluation": {"method": "rubric_auto", "config": {}},
            "scoring_rubric": [
                {"condition": "Correctly states there is no bug", "points": 50},
                {"condition": "Explains termination", "points": 50}
            ],
            "pass_threshold": 60
        }
        
        evaluator = get_evaluator(task)
        result = evaluator.evaluate("There is no bug. The loop terminates normally.")
        
        # Previously this would score 30/50 on first criterion due to negation penalty
        # Now should score 50/50 + 50/50 = 100
        self.assertEqual(result["score"], 100)
```

**Validation commands**: `python3 -m pytest benchmarks/tests/test_evaluators.py -v`

---

## T-008: Switch agent_execution-03 to exact_execution

**Description**: `agent_execution-03` asks for a Python script with specific constraints. Make it executable.

**Files to modify**:
- `benchmarks/tasks/agent_execution/agent_execution-03.json`

**Expected change**:
```json
{
  "evaluation": {
    "method": "exact_execution",
    "config": {
      "test_cases": [
        {"input": {}, "expected": "1\n2\n3\n4\n5\n6\n7\n8\n9\n10"}
      ],
      "timeout_s": 30
    }
  },
  "scoring_rubric": [
    {"condition": "All test cases pass", "points": 100}
  ],
  "dependencies": ["python3"]
}
```

**Validation**: `python3 benchmarks/run.py "DeepSeek V4 Flash Free"` — verify agent_execution-03 score changes.

---

## T-009: Switch code_gen-02 to test_execution

**Files to modify**: `benchmarks/tasks/code_gen/code_gen-02.json`

**Expected change**:
```json
{
  "evaluation": {
    "method": "test_execution",
    "config": {
      "reference_code": "class ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next\n\ndef reverse_linked_list(head):\n    prev = None\n    curr = head\n    while curr:\n        next_node = curr.next\n        curr.next = prev\n        prev = curr\n        curr = next_node\n    return prev",
      "timeout_s": 30
    }
  },
  "dependencies": ["python3", "pytest"]
}
```

---

## T-010: Switch tool_usage-01 to regex_assert

**Files to modify**: `benchmarks/tasks/tool_usage/tool_usage-01.json`

**Expected change**:
```json
{
  "evaluation": {
    "method": "regex_assert",
    "config": {
      "patterns": [
        {"pattern": "git bisect start", "description": "starts bisect", "case_insensitive": true, "multiline": true, "dotall": true},
        {"pattern": "git bisect (bad|good)", "description": "marks good/bad commits", "case_insensitive": true, "multiline": true, "dotall": true},
        {"pattern": "git bisect (run|reset)", "description": "automated or reset", "case_insensitive": true, "multiline": true, "dotall": true}
      ],
      "must_match_all": true
    }
  }
}
```
