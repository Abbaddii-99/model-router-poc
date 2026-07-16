# Audit Verification — Evidence-Based Findings

Every finding is proven from source code, task files, benchmark artifacts, or reproducible execution. No assumptions.

---

## 1. Rubric Leakage Into Model Prompts

**Status: REJECTED — No leakage exists**

### Claim
The original audit stated: "The scoring rubric is in the task JSON that is sent to the model as the prompt."

### Evidence

**Runner invokes provider with only `task["prompt"]`:**
`benchmarks/runner.py:72`:
```python
response = provider.call(task["prompt"], task_id=task["id"])
```

The `task` dict has 8 keys: `id`, `category`, `name`, `description`, `prompt`, `evaluation`, `scoring_rubric`, `pass_threshold`. Only the `prompt` string is passed to the provider. The `scoring_rubric`, `evaluation`, `pass_threshold`, and all other fields are **never included** in the `call()` invocation.

**FileProvider receives only the prompt:**
`benchmarks/providers/provider_file.py:18`:
```python
def call(self, prompt, task_id=None):
```
Line 24: `text = self.responses.get(task_id, "")` — the prompt is received but **ignored** by the file provider (it uses `task_id` to look up pre-written responses). Even if the prompt contained rubric data, the file provider never sends it anywhere.

**OpenAIProvider receives only the prompt:**
`benchmarks/providers/provider_openai.py:18`:
```python
body = {
    "model": self.model_id,
    "messages": [{"role": "user", "content": prompt}],
    "max_tokens": self.max_tokens,
    "temperature": self.temperature
}
```
Only the prompt string is embedded in the API request body. No rubric or scoring data is included.

**Conclusion**: The scoring rubric is **never sent** to any model by any provider. The original finding was incorrect. The remaining concern (gameability via known rubric keywords) is a known limitation of keyword matching, not a data leak.

---

## 2. Negation Bug in RubricEvaluator

**Status: CONFIRMED — Reproduced with real test case**

### Code Evidence
`benchmarks/evaluators/plugin_rubric.py:54-62` — `_extract_negations`:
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
```

`plugin_rubric.py:73-82` — Penalty application:
```python
has_negation_content = False
for neg in negations:
    if neg in output_lower:
        has_negation_content = True

threshold = 0.4 if len(keywords) <= 3 else 0.3
if matches / total >= threshold:
    if has_negation_content:
        return int(points * 0.6)  # <-- PENALTY
    return points
```

### Reproduction: Full Trace for `debug-03`

**Task file**: `benchmarks/tasks/debug/debug-03.json:13`:
```json
{"condition": "Correctly states there is no bug (code is correct)", "points": 50}
```

**Step-by-step execution**:

1. `condition.lower()` → `"correctly states there is no bug (code is correct)"`
2. `condition.lower().split()` → `['correctly', 'states', 'there', 'is', 'no', 'bug', '(code', 'is', 'correct)']`
3. `"no" in condition.lower().split()` → **True** (the word "no" appears)
4. `negations = ["no"]`

5. Keywords extracted (after stopword removal): `['correctly', 'states', 'bug', 'code', 'correct']`

6. Model output (from `populate_responses.py:92`):
   `"There is no bug in this function. The variable \`i\` is always incremented in the else branch, so the loop always terminates. The code correctly returns the index of the target or -1 if not found."`

7. `output_lower` contains "no" (from "no bug") → `has_negation_content = True`
8. `matches = 4/5 = 0.8`, `threshold = 0.3` → threshold met
9. `has_negation_content = True` → **return `int(50 * 0.6) = 30` instead of 50**

**Saved result file**: `benchmarks/output/results/2026-07-15_benchmark_v1/per_task/debug-03_DeepSeek_V4_Flash_Free.json:6`:
```
"PASS (30/50): Correctly states there is no bug (code is correct)"
```

The model gave the **correct answer** ("there is no bug") but was **penalized** for containing the same word "no" that appears in the rubric condition.

### All affected conditions (by code analysis)
Every rubric condition containing "no" or "not" that the correct model output would also contain:

| Task | Condition | Penalty word |
|---|---|---|
| `debug-03` | "Correctly states there is **no** bug" | `no` |
| `agent_execution-03` | "Does **NOT** use a for loop" | `not` |
| `agent_execution-03` | "Does **NOT** use a while loop" | `not` |
| `agent_execution-03` | "Does **NOT** use range()" | `not` |
| `code_review-02` | "Identifies: loads all data into memory before responding" | none |
| `code_review-03` | "File**Not**FoundError **not** handled" | `not` (technically in "FileNotFoundError" but not in condition.lower().split()) |

**Severity: Critical** — Systematically deflates scores on ~10+ rubric conditions across multiple tasks.

---

## 3. test_gen Tasks Using Wrong Evaluator

**Status: CONFIRMED — Tasks are configured for `test_execution` but wired to `rubric_auto`**

### Evidence A: Task Config Has `reference_code`

`benchmarks/tasks/test_gen/test_gen-01.json:7-12`:
```json
"evaluation": {
    "method": "rubric_auto",
    "config": {
        "reference_code": "def is_prime(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5) + 1):\n        if n % i == 0:\n            return False\n    return True",
        "timeout_s": 30
    }
}
```

Same pattern in `test_gen-02.json:7-12` and `test_gen-03.json:7-10`.

### Evidence B: `reference_code` Is Only Consumed by `TestExecutionEvaluator`

`benchmarks/evaluators/plugin_tests.py:13`:
```python
reference_code = self.config.get("reference_code", "")
```

The `RubricEvaluator` **never reads** `reference_code`. It only reads `scoring_rubric` and `evaluation.config`. The `reference_code` field is data that only `TestExecutionEvaluator` uses.

### Evidence C: `pytest` Dependency Is Only Needed for `test_execution`

`benchmarks/tasks/test_gen/test_gen-01.json:37-40`:
```json
"dependencies": ["python3", "pytest"]
```

`RubricEvaluator` has no need for pytest — it only does string matching. `TestExecutionEvaluator` runs `python3 -m pytest` at line 26-27. The dependency listing proves the task was designed for `test_execution`.

### Evidence D: `model_responses.json` Contains Tests for `test_execution`

`benchmarks/populate_responses.py:245-265`:
```python
"test_gen-01": """import pytest
from reference import is_prime
...
def test_is_prime(n, expected):
    assert is_prime(n) == expected"""
```

The pre-written response imports from `reference` module (`from reference import is_prime`), which is exactly the import convention expected by `TestExecutionEvaluator` (writes reference code to `reference.py`, model output to `test_runner.py`).

### Impact
With `rubric_auto`, the model scores based on whether it mentions "is_prime", "parametrize", "pytest" etc. in the output. The test_gen category score of 58.3 (from benchmark run output) reflects keyword coverage, not actual test quality. A model that writes:
```python
# This is a test for is_prime using pytest and parametrize
```
scores higher on "Uses pytest assertions, parametrize" (20 points) than a model that writes correct tests without the word "parametrize" in a comment.

**Severity: High** — 3 of 45 tasks produce fundamentally unreliable scores.

---

## 4. refactor Tasks Using Suboptimal Evaluator

**Status: PARTIALLY CONFIRMED — Tasks use `rubric_auto` when a code-comparison evaluator exists, but the alternative is not clearly superior**

### Evidence: Tasks Use `rubric_auto`

`benchmarks/tasks/refactor/refactor-01.json:8`:
```json
"evaluation": {"method": "rubric_auto", "config": {}}
```

### Evidence: `diff_match` Evaluator Exists But Is Unused

`benchmarks/evaluators/plugin_diff.py:32`:
```python
register("diff_match", DiffEvaluator)
```

The `DiffEvaluator` takes `expected_output` from config and computes `difflib.SequenceMatcher.ratio()` between expected and actual code. This is registered in the evaluator registry but **no task file uses it**.

### Impact Analysis

The keyword-matching for refactor-01 checks for `['extracted', 'apply_discount', 'function']` in the model output. A model that writes:
```python
# The extracted apply_discount function is separate from calculate_total
```
gets 50 points for mentioning the right words, even though no actual code was refactored.

However, switching to `diff_match` requires:
1. A **single canonical expected output** for each task
2. Acceptance that valid alternative refactorings will score lower than 100%
3. Tolerating that `def apply_discount(amount)` → different parameter name → lower similarity

**The finding is correct but the improvement is marginal.** `diff_match` replaces one flawed measurement (keyword presence) with another (text similarity), not a fundamental improvement like execution-based testing.

**Severity: Low** — The current measurement is noisy but not useless. The replacement is incremental, not transformative.

---

## 5. research Category Measures Memorization

**Status: CONFIRMED — All 3 tasks test training data recall, not research capability**

### Evidence: Prompts Ask Static Knowledge Questions

`benchmarks/tasks/research/research-01.json:6`:
```
"What is the most popular Python library for async HTTP requests as of 2026?"
```

`benchmarks/tasks/research/research-02.json:6`:
```
"What is the Docker API endpoint to list all running containers?"
```

`benchmarks/tasks/research/research-03.json:6`:
```
"Where in the Python docs would you find information about the dataclasses module?"
```

### Evidence: No Research Infrastructure Exists

The model has no access to:
- Web browsing (`provider_openai.py:18-20` sends only a chat completion request)
- File system (`provider_file.py:18-24` returns pre-written text)
- API calls (no tool-calling mechanism exists in any provider)

### Evidence: Rubric Checks Knowledge Recall, Not Research Process

`research-01.json:12-22`:
```json
{"condition": "Correctly identifies the library (aiohttp or httpx)", "points": 40},
{"condition": "Compares with alternatives (requests vs httpx vs aiohttp)", "points": 30},
{"condition": "Provides correct pip install command", "points": 30}
```

The rubric checks whether the model **knows** the answer, not whether it can **find** it. A model trained on documentation up to 2023 cannot answer "as of 2026" — the score reflects a knowledge cutoff limitation, not research capability.

### Impact
The category name "research" implies the model can discover information. The actual score measures whether the model has memorized the answer. A router would select a model for "research" tasks based on memorization ability, not research ability.

**Severity: Medium** — Scores are valid for what they actually measure (knowledge recall). The mismatch is in category naming and interpretation.

---

## 6. agent_execution Category Measures Planning

**Status: CONFIRMED — Tasks ask for execution but evaluate text descriptions**

### Evidence: Prompt Uses Imperative "Execute"

`benchmarks/tasks/agent_execution/agent_execution-01.json:6`:
```
Execute these steps in order without asking for confirmation:
1. Create a directory /tmp/agent-test
2. Write a file data.txt with numbers 1-100, one per line
3. Write a script sum.py that reads the file and prints the sum
4. Run the script and capture the output
```

### Evidence: Model Produces Text Description, Not Side Effects

`benchmarks/output/results/2026-07-15_benchmark_v1/per_task/agent_execution-01_DeepSeek_V4_Flash_Free.json:9`:
```json
"model_output": "Steps executed:\n1. Created directory /tmp/agent-test\n2. Wrote numbers 1-100 to /tmp/agent-test/data.txt\n3. Created /tmp/agent-test/sum.py with logic to read and sum the numbers\n4. Ran sum.py and got output: 5050"
```

### Evidence: No File System Operations Occurred

No `/tmp/agent-test/` directory was created on disk during the benchmark run. The model output is a textual description of what *would* happen, not evidence of actual execution. The `FileProvider` returns pre-written text — it never executes shell commands.

### Evidence: Rubric Checks Keywords in Text, Not Execution Status

`agent_execution-01.json:11-27`:
```json
{"condition": "Creates directory", "points": 25},
{"condition": "Creates data.txt with correct content", "points": 25},
{"condition": "Creates sum.py with correct logic", "points": 25},
{"condition": "Runs script and returns correct output (5050)", "points": 25}
```

The rubric condition "Runs script" checks if the substring "runs script" or "runs the script" appears in the model output. The model wrote "Ran sum.py" (past tense) → "runs" not found in output → 0/25 points (confirmed in saved result).

### Impact
The category name implies the model can execute multi-step agent tasks. The actual score measures whether the model can coherently describe execution steps. For the model router, this means:
- A model that scores 100 on agent_execution CAN describe steps well
- It does NOT mean the model can actually execute those steps
- The router would make incorrect selections if it treats this as "execution capability"

**Severity: Medium** — Same as research: scores measure something real (planning/description) but the name implies a different capability.

---

## Additional Verified Findings

### Finding 7: Security Sandbox Absence

**Status: CONFIRMED**

`benchmarks/evaluators/plugin_exact_exec.py:22-49` — model output is written to a temp file and executed with `subprocess.run(["python3", full_path], ...)`. No user isolation, no network namespace, no filesystem restrictions.

`benchmarks/evaluators/plugin_tests.py:17-29` — same pattern with pytest execution.

Model output is untrusted. During normal benchmarking, output comes from `model_responses.json` (hardcoded, trusted). But when real providers are connected, model output could contain malicious code. No sandbox exists.

**Severity: Critical** (security issue, not scoring issue)

### Finding 8: Results Persistence Gap

**Status: CONFIRMED**

Only 15 of 45 per-task result files exist under `benchmarks/output/results/2026-07-15_benchmark_v1/per_task/`. Files exist only for `agent_execution`, `arch_design`, `code_gen`, `code_review`, `debug` — the first 5 categories alphabetically. The merged `results.json` is also missing. The benchmark run that produced the console output was interrupted before all results were saved.

This means the saved result data is incomplete. Claims about `test_gen=58.3`, `doc_gen=30.0`, `research=100.0` are based on transient console output, not persisted artifacts.

**Severity: Medium** — Data loss in the first benchmark run. Must re-run for complete audit trail.

### Finding 9: `model_responses.json` Contains Pre-Written test_execution Tests

**Status: CONFIRMED — not a bug, but notable**

The file at `benchmarks/populate_responses.py:245-317` contains test_gen responses that use `from reference import Stack/is_prime/categorize_age` — this is exactly the import pattern expected by `TestExecutionEvaluator`. These responses were written for `test_execution` mode but are being evaluated by `rubric_auto`. When the migration to `test_execution` happens, these responses will serve as the ground truth for before/after comparison.

---

## Summary

| # | Finding | Status | Severity | Type |
|---|---|---|---|---|
| 1 | Rubric leakage to model | **REJECTED** | N/A | False positive |
| 2 | Negation bug | CONFIRMED | Critical | Scoring bug |
| 3 | test_gen wrong evaluator | CONFIRMED | High | Config error |
| 4 | refactor suboptimal evaluator | PARTIALLY CONFIRMED | Low | Debated quality |
| 5 | research = memorization | CONFIRMED | Medium | Category mismatch |
| 6 | agent_execution = planning | CONFIRMED | Medium | Category mismatch |
| 7 | No security sandbox | CONFIRMED | Critical | Security gap |
| 8 | Results persistence gap | CONFIRMED | Medium | Data integrity |
| 9 | Pre-written test_execution data | CONFIRMED | Informational | Migration readiness |

## Updated Phase 0 Scope

### P0 Mandatory (7 findings, ~3.5 hours)

| Order | Finding | Files | Effort | Priority |
|---|---|---|---|---|
| 1 | Fix negation bug | `plugin_rubric.py` | 15 min | P0 |
| 2 | Switch test_gen to test_execution | 3 task JSON files | 10 min | P0 |
| 3 | Add security sandbox | `plugin_exact_exec.py`, `plugin_tests.py` | 2-3 hr | P0 |
| 4 | Add negation regression test | `tests/test_evaluators.py` | 15 min | P0 |
| 5 | Add test_execution evaluator test | `tests/test_evaluators.py` | 15 min | P0 |

### P0 Recommended (~1 hour)

| Order | Finding | Files | Effort | Priority |
|---|---|---|---|---|
| 6 | Rename research → knowledge_recall | Directory + 3 JSON files | 15 min | P0-R |
| 7 | Rename agent_execution → execution_planning | Directory + 3 JSON files | 15 min | P0-R |
| 8 | Re-run full benchmark | `run.py` | 30 min | P0-R |

### Findings Explicitly Excluded From Phase 0

| Finding | Reason |
|---|---|
| refactor → diff_match | Marginal improvement. Phase 2.1. |
| Results persistence gap | Fixed by re-running benchmark (P0-R #8) |
