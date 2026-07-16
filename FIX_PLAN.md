# FIX_PLAN — Complete Remediation Matrix

## Finding 1: Negation Bug in RubricEvaluator

| Field | Detail |
|---|---|
| **Severity** | Critical |
| **Root Cause** | `benchmarks/evaluators/plugin_rubric.py:73-82` — `_score_criterion` penalizes model output when negation words ("no", "not") appear, even when the rubric condition itself contains those words as part of a positive description. |
| **Impact** | Systematically deflates scores on any `rubric_auto` task where rubric condition contains "no"/"not" and model correctly reproduces it. Confirmed on `debug-03` (30/50 → should be 50/50). Likely affects `agent_execution-03`, `code_review-03`, and any condition with "no false positives", "does not use", etc. |
| **Exact Files** | `benchmarks/evaluators/plugin_rubric.py` |
| **Exact Lines** | Lines 54-62 (`_extract_negations`), Lines 73-82 (`_score_criterion` negation logic) |
| **Fix** | Remove the negation detection entirely. Delete lines 54-62. In `_score_criterion`, remove lines 73-82 and keep only `return points` after the threshold check. |
| **Alternative** | Fix the logic to detect only when the model *adds* negations that aren't in the condition (requires set comparison, not substring check). More complex, marginal gain over removal. |
| **After Fix** | ```python
def _score_criterion(self, condition, keywords, negations, output, points):
    output_lower = output.lower()
    matches = 0
    total = max(len(keywords), 1)
    for kw in keywords:
        if kw in output_lower:
            matches += 1
    threshold = 0.4 if len(keywords) <= 3 else 0.3
    if matches / total >= threshold:
        return points
    return 0
``` |
| **Risk** | Low. Removing broken logic cannot regress correctness. Scores will be higher but more accurate. |
| **Dependencies** | None |
| **Effort** | 15 min |

---

## Finding 2: test_gen Tasks Using Wrong Evaluator

| Field | Detail |
|---|---|
| **Severity** | High |
| **Root Cause** | Three task files (`test_gen-01.json`, `test_gen-02.json`, `test_gen-03.json`) set `"method": "rubric_auto"` despite having `reference_code` in config — a field only consumed by `TestExecutionEvaluator`. Scores measure keyword mention of test concepts, not actual test execution. |
| **Impact** | Category score `test_gen: 58.3` in current run is unreliable. The model's tests were never actually run against the reference code. |
| **Exact Files** | `benchmarks/tasks/test_gen/test_gen-01.json:8`, `test_gen-02.json:8`, `test_gen-03.json:8` |
| **Fix** | Change `"method": "rubric_auto"` → `"method": "test_execution"` in each file. The `config` object (containing `reference_code` and `timeout_s`) is already correct for `TestExecutionEvaluator`. |
| **After Fix** | ```json
"evaluation": {
    "method": "test_execution",
    "config": {
        "reference_code": "def is_prime(n):\n...",
        "timeout_s": 30
    }
}
``` |
| **Risk** | Medium. Requires `pytest` to be installed. The `reference_code` imports `reference` module — need to verify import works. Currently uses `from reference import ...` which assumes the evaluator writes reference_code to `reference.py`. The `TestExecutionEvaluator` does this at line 22. Verified correct. |
| **Dependencies** | pytest must be installed (`pip install pytest`) |
| **Effort** | 10 min |

---

## Finding 3: Security Sandbox Absence

| Field | Detail |
|---|---|
| **Severity** | Critical |
| **Root Cause** | `plugin_exact_exec.py:46-49` and `plugin_tests.py:26-29` run model output as Python subprocess in a temp directory with no sandboxing. Model output is untrusted and could contain `os.system("rm -rf /")`, network exfiltration, etc. |
| **Impact** | During benchmark execution, model output is written to disk and executed as Python. A malicious or hallucinated model output could compromise the benchmark host. |
| **Exact Files** | `benchmarks/evaluators/plugin_exact_exec.py:22-49`, `benchmarks/evaluators/plugin_tests.py:17-29` |
| **Fix** | Add sandboxing layer in both evaluators: (a) Run subprocess as `nobody` user, (b) Use `chroot` to temp dir or container, (c) Set `subprocess.Popen` with `preexec_fn=os.setuid(nobody_uid)`, (d) Set timeout on all subprocess calls (already done), (e) Disable network via `unshare(CLONE_NEWNET)` if available. |
| **After Fix** | ```python
import os, pwd
nobody = pwd.getpwnam("nobody")
result = subprocess.run(
    ["python3", full_path],
    capture_output=True, text=True,
    timeout=timeout_s, cwd=tmpdir,
    preexec_fn=lambda: os.setuid(nobody.pw_uid)
)
``` |
| **Risk** | Low. Running as `nobody` prevents file system writes outside temp dir. May break if model output needs to create files (agent_execution tasks). For those, allow-list specific operations or run in Docker container. |
| **Dependencies** | `nobody` user must exist on system (standard on Linux) |
| **Effort** | 2-3 hours |

---

## Finding 4: research Category Misnamed

| Field | Detail |
|---|---|
| **Severity** | Medium |
| **Root Cause** | Three tasks test closed-book knowledge recall but category is named "research" which implies web-browsing or external-source synthesis. |
| **Impact** | Misleading router recommendations. Router would select a model for "research" tasks when the score actually measures knowledge recall. |
| **Exact Files** | Rename directory: `benchmarks/tasks/research/` → `benchmarks/tasks/knowledge_recall/` |
| | Edit files: `research-01.json`, `research-02.json`, `research-03.json` — change `"id"` and `"category"` fields |
| | Edit tests: `benchmarks/tests/test_task_validation.py:24-28` — update `VALID_CATEGORIES` |
| **Fix** | `mv benchmarks/tasks/research benchmarks/tasks/knowledge_recall` |
| | `s/research-0/knowledge_recall-0/g` in file contents |
| **Risk** | Low. Pure rename, no logic changes. |
| **Dependencies** | None |
| **Effort** | 15 min |

---

## Finding 5: agent_execution Category Misaligned

| Field | Detail |
|---|---|
| **Severity** | Medium |
| **Root Cause** | Tasks ask the model to "execute" steps but the model generates text descriptions only. Scores measure "describe execution steps" not "execute." |
| **Impact** | Category name implies execution capability that isn't measured. Router would select a model for agent execution based on planning/description ability. |
| **Exact Files** | `benchmarks/tasks/agent_execution/agent_execution-01.json`, `-02.json`, `-03.json` |
| **Fix** | Option A (rename): Change category to `execution_planning`. Update directory name, `id` prefix, `category` field in all 3 files. |
| | Option B (sandboxed executor, future work): Build shell execution evaluator. Agent tasks write shell scripts to temp dir, execute, check side effects. |
| **Risk** | Low for rename. Option B requires security review. |
| **Dependencies** | None for rename |
| **Effort** | 30 min for rename |

---

## Finding 6: code_gen-02 Evaluator Mismatch

| Field | Detail |
|---|---|
| **Severity** | Low |
| **Root Cause** | `code_gen-02.json` uses `rubric_auto` with empty `test_cases`. Linked list inputs can't be JSON-serialized for `exact_execution`. |
| **Impact** | Score 30 in current run (keyword match only). One task out of 45, limited category impact. |
| **Exact Files** | `benchmarks/tasks/code_gen/code_gen-02.json` |
| **Fix** | Switch to `test_execution` evaluator. Add `reference_code` with working `ListNode` class + `reverse_linked_list` implementation. Change `"method"` to `"test_execution"`. Add `pytest` dependency. |
| **After Fix** | ```json
"evaluation": {
    "method": "test_execution",
    "config": {
        "reference_code": "class ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next\n\ndef reverse_linked_list(head):\n    prev = None\n    curr = head\n    while curr:\n        next_node = curr.next\n        curr.next = prev\n        prev = curr\n        curr = next_node\n    return prev",
        "timeout_s": 30
    }
}
``` |
| **Risk** | Medium. Tests must import `ListNode` from reference module. If model's test code doesn't import correctly, score will be 0. |
| **Dependencies** | pytest |
| **Effort** | 30 min |

---

## Finding 7: No Confidence Intervals

| Field | Detail |
|---|---|
| **Severity** | Medium |
| **Root Cause** | `benchmarks/runner.py:122-127` computes raw averages without error bounds. |
| **Impact** | Category scores like 67.1 appear precise but have wide error margins (~±15pp with 3 tasks). Router may over-interpret small score differences. |
| **Exact Files** | `benchmarks/runner.py` (add CI computation), `benchmarks/reports/report.py` (display CIs) |
| **Fix** | Implement bootstrap CI computation for each category score. Display as `score (95% CI: low-high)` in reports. |
| **Dependencies** | `numpy` for `np.percentile` (optional, can implement manually) |
| **Effort** | 1 hour |

---

## Finding 8: Task Difficulty Not Weighted

| Field | Detail |
|---|---|
| **Severity** | Medium |
| **Root Cause** | `benchmarks/runner.py:90,122-127` — all tasks weighted equally. |
| **Impact** | FizzBuzz (trivial) counts as much as multi-file security review (complex). Router doesn't account for task difficulty. |
| **Exact Files** | `benchmarks/runner.py:90,122-127`, all 45 task JSON files (add `"weight"` field) |
| **Fix** | Add optional `"weight": 1.0` to each task. In runner, compute weighted average per category. |
| **Dependencies** | None |
| **Effort** | 1 hour |

---

## Finding 9: refactor Tasks Using Suboptimal Evaluator

| Field | Detail |
|---|---|
| **Severity** | Low (not blocking) |
| **Root Cause** | `refactor-01/02/03.json` use `rubric_auto`. `diff_match` evaluator exists but unused. |
| **Impact** | Refactoring scores based on keyword mention rather than code similarity. Marginal reliability improvement from switching. |
| **Exact Files** | `benchmarks/tasks/refactor/refactor-01.json`, `-02.json`, `-03.json` |
| **Fix** | Add `expected_output` to each task config, switch to `"diff_match"`. |
| **Dependencies** | None |
| **Effort** | 1 hour |

---

## Finding 10: Token Counting Inaccurate

| Field | Detail |
|---|---|
| **Severity** | Low |
| **Root Cause** | `benchmarks/providers/interface.py:37-38` — `len(text.split())` is word count, not token count. |
| **Impact** | Recorded token counts are wrong. Not used in scoring currently, but affects any downstream cost calculations. |
| **Exact Files** | `benchmarks/providers/interface.py:37-38` |
| **Fix** | Option A: Use `tiktoken` library per-model. Option B: Add heuristic (tokens ≈ words × 1.3). Option C: Document as known limitation. |
| **Dependencies** | `tiktoken` for accurate counting |
| **Effort** | 30 min |
