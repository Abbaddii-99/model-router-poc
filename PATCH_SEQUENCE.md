# Patch Sequence — Migration Order

Follow this exact order. Each step builds on the previous one. Validate before moving to the next step.

---

## Step 1: Fix Negation Bug

```bash
# File: benchmarks/evaluators/plugin_rubric.py
```

**Before** (lines 54-82):
```python
def _extract_negations(self, condition):
    negations = []
    if "does not" in condition.lower() or "doesn't" in condition.lower():
        negations.append("does not")
    if "no" in condition.lower().split():
        negations.append("no")
    if "not" in condition.lower().split():
        negations.append("not")
    return negations

def _score_criterion(self, condition, keywords, negations, output, points):
    output_lower = output.lower()
    matches = 0
    total = max(len(keywords), 1)
    for kw in keywords:
        if kw in output_lower:
            matches += 1
    has_negation_content = False
    for neg in negations:
        if neg in output_lower:
            has_negation_content = True
    threshold = 0.4 if len(keywords) <= 3 else 0.3
    if matches / total >= threshold:
        if has_negation_content:
            return int(points * 0.6)
        return points
    return 0
```

**After** (lines 54-72):
```python
def _score_criterion(self, condition, keywords, negations, output, points):
    output_lower = output.lower()
    matches = sum(1 for kw in keywords if kw in output_lower)
    total = max(len(keywords), 1)
    threshold = 0.4 if len(keywords) <= 3 else 0.3
    return points if matches / total >= threshold else 0
```

Also remove `negations = self._extract_negations(condition)` at line 20 and change line 22 to:
```python
score = self._score_criterion(condition, keywords, [], model_output, points)
```

```bash
# Validate
cd /root/model-router-poc
python3 -c "
from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
discover_evaluators()
task = {'id': 'test', 'category': 'debug', 'name': 'test', 'prompt': '',
        'evaluation': {'method': 'rubric_auto', 'config': {}},
        'scoring_rubric': [{'condition': 'Correctly states there is no bug', 'points': 50},
                          {'condition': 'Explains termination', 'points': 50}],
        'pass_threshold': 60}
e = get_evaluator(task)
r = e.evaluate('There is no bug. The loop terminates.')
assert r['score'] == 100, f'Expected 100, got {r[\"score\"]}'
print(f'PASS: Score={r[\"score\"]} (was 80 before fix)')
"

# Run all validation tests
python3 benchmarks/run_tests.py
```

**Success**: `debug-03` scores 100 instead of 80. All 16 validation tests pass.

---

## Step 2: Switch test_gen Tasks

```bash
# Files: benchmarks/tasks/test_gen/test_gen-01.json (line 8)
#        benchmarks/tasks/test_gen/test_gen-02.json (line 8)
#        benchmarks/tasks/test_gen/test_gen-03.json (line 8)

# Each file: change "rubric_auto" -> "test_execution"
# Config object stays the same (already has reference_code + timeout_s)
```

```bash
# Validate
cd /root/model-router-poc
python3 -c "
from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
import json
discover_evaluators()
for tid in ['test_gen-01', 'test_gen-02', 'test_gen-03']:
    with open(f'benchmarks/tasks/test_gen/{tid}.json') as f:
        task = json.load(f)
    e = get_evaluator(task)
    assert 'TestExecutionEvaluator' in type(e).__name__, f'{tid}: wrong evaluator'
    print(f'PASS: {tid} -> {type(e).__name__}')
"
```

**Success**: All 3 test_gen tasks return `TestExecutionEvaluator`.

---

## Step 3: Rename research → knowledge_recall

```bash
cd /root/model-router-poc
mv benchmarks/tasks/research benchmarks/tasks/knowledge_recall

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

# Update test validation file (line 25)
# Change "research" -> "knowledge_recall" in VALID_CATEGORIES
```

```bash
# Validate
cd /root/model-router-poc
python3 benchmarks/run_tests.py
```

**Success**: All 16 validation tests pass. Category is `knowledge_recall` in all references.

---

## Step 4: Add Security Sandbox

```bash
# File: benchmarks/evaluators/plugin_exact_exec.py
# Add after line 5:
import os
import pwd

# Add after imports:
NOBODY_UID = pwd.getpwnam("nobody").pw_uid

# Change lines 46-49 from:
result = subprocess.run(
    ["python3", full_path],
    capture_output=True, text=True, timeout=timeout_s, cwd=tmpdir
)
# To:
result = subprocess.run(
    ["python3", full_path],
    capture_output=True, text=True, timeout=timeout_s, cwd=tmpdir,
    preexec_fn=lambda: os.setuid(NOBODY_UID)
)

# Same change in benchmarks/evaluators/plugin_tests.py, line 26-29
```

```bash
# Validate
cd /root/model-router-poc
python3 -c "
import pwd, os
nobody = pwd.getpwnam('nobody')
print(f'nobody UID: {nobody.pw_uid}')  # Typically 65534
# Verify we can setuid (requires root or cap)
try:
    os.setuid(nobody.pw_uid)
    print(f'PASS: setuid to nobody works')
    os.setuid(0)  # back to root
except PermissionError:
    print('NOTE: setuid requires root - sandbox will work in benchmark env')
"

# Run a quick execution test
python3 -c "
from benchmarks.evaluators.plugin_exact_exec import ExactExecutionEvaluator
task = {
    'id': 'test', 'category': 'code_gen', 'name': 'test', 'prompt': '',
    'function_name': 'add',
    'evaluation': {'method': 'exact_execution', 'config': {
        'test_cases': [{'input': {'a': 1, 'b': 2}, 'expected': 3}],
        'timeout_s': 10
    }},
    'scoring_rubric': [{'condition': 'works', 'points': 100}],
    'pass_threshold': 60,
    'dependencies': ['python3']
}
e = ExactExecutionEvaluator(task)
r = e.evaluate('def add(a, b): return a + b')
print(f'Score: {r[\"score\"]}')  # Should be 100
assert r['score'] == 100
print('PASS: Sandboxed execution works')
"
```

**Success**: `exact_execution` and `test_execution` run model output as `nobody` without errors.

---

## Step 5: Add Negation Test

```bash
# New file: benchmarks/tests/test_evaluators.py
```

```python
import unittest
from benchmarks.evaluators.registry import discover_evaluators, get_evaluator

class TestRubricEvaluator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        discover_evaluators()

    def test_negation_in_condition_does_not_penalize(self):
        task = {
            "id": "test-neg",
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
        e = get_evaluator(task)
        result = e.evaluate("There is no bug. The loop terminates normally.")
        self.assertEqual(result["score"], 100,
            f"Negation bug: score {result['score']} should be 100")

    def test_keyword_match_still_works(self):
        task = {
            "id": "test-kw",
            "category": "code_review",
            "name": "test",
            "prompt": "",
            "evaluation": {"method": "rubric_auto", "config": {}},
            "scoring_rubric": [
                {"condition": "Identifies SQL injection", "points": 50},
                {"condition": "Recommends parameterized query", "points": 50}
            ],
            "pass_threshold": 60
        }
        e = get_evaluator(task)
        result = e.evaluate("SQL injection vulnerability. Use parameterized queries.")
        self.assertEqual(result["score"], 100)

    def test_no_false_positive_on_irrelevant_output(self):
        task = {
            "id": "test-neg2",
            "category": "code_review",
            "name": "test",
            "prompt": "",
            "evaluation": {"method": "rubric_auto", "config": {}},
            "scoring_rubric": [
                {"condition": "Identifies SQL injection", "points": 50}
            ],
            "pass_threshold": 60
        }
        e = get_evaluator(task)
        result = e.evaluate("This code looks fine.")
        self.assertEqual(result["score"], 0)
```

```bash
# Validate
cd /root/model-router-poc
python3 -m pytest benchmarks/tests/test_evaluators.py -v
```

**Success**: 3/3 evaluator tests pass.

---

## Step 6: Re-Run Full Benchmark

```bash
cd /root/model-router-poc
rm -rf benchmarks/output/results/* benchmarks/output/reports/*
python3 benchmarks/run.py "DeepSeek V4 Flash Free" 2>&1 | tee /tmp/benchmark_phase0.log
```

**Validate score changes**:
- `debug-03`: was 80 → should be 100 (negation bug fix)
- `agent_execution-03`: was 0 → may change (still rubric_auto, but no negation penalty on "Does NOT use")
- `test_gen`: was 58.3 category avg → will change to actual test execution score
- Category scores unchanged: arch_design, code_review, explain, plan, etc.

---

## Step 7: Phase 1 Migrations

Apply in this order:

1. **agent_execution-03 → exact_execution** (add `test_cases`, change method)
2. **code_gen-02 → test_execution** (add `reference_code`, change method)
3. **tool_usage-01 → regex_assert** (add `patterns`, change method)
4. **long_context-02 → regex_assert** (add `patterns`, change method)

```bash
# After each migration, validate:
cd /root/model-router-poc
python3 benchmarks/run_tests.py

# After all 4 migrations, re-run benchmark:
rm -rf benchmarks/output/results/* benchmarks/output/reports/*
python3 benchmarks/run.py "DeepSeek V4 Flash Free"
```

---

## Final Validation

```bash
cd /root/model-router-poc

# 1. All unit tests pass
python3 -m pytest benchmarks/tests/ -v

# 2. Benchmark completes without errors
python3 benchmarks/run.py "DeepSeek V4 Flash Free" 2>&1

# 3. Output files exist
ls benchmarks/output/results/*/results.json
ls benchmarks/output/reports/*.md

# 4. No evaluator warnings
# (Should see no "WARNING: Unused evaluator plugins" message)
```

## Rollback Plan

If any step fails validation:
```bash
cd /root/model-router-poc
git restore benchmarks/evaluators/plugin_rubric.py
git restore benchmarks/tasks/test_gen/
git restore benchmarks/tasks/research/
git restore benchmarks/tests/test_evaluators.py
```

If partial rollback needed, each step is independently revertible by reverting the specific files listed in that step.
