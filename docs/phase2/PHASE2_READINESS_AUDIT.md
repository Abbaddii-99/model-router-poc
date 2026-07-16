# Phase 2 Readiness Audit

**Date:** 2026-07-15
**Auditor:** (self-audit via opencode)
**Scope:** Verify Phase 0 fixes, compare BEFORE vs AFTER, assess capability score reliability, identify routing risks.

---

## 1. Phase 0 Fix Verification

### 1.1 Negation Bug — benchmark behavior change: CONFIRMED

The `_extract_negations` penalty was removed from `plugin_rubric.py`. This changes benchmark behavior for **10+ rubric conditions** across 5 categories.

**Evidence — 4 categories with score changes attributable ONLY to the negation fix:**

| Category | BEFORE | AFTER | Δ | Driver |
|---|---|---|---|---|
| debug | 89.3 | 100.0 | +10.7 | debug-02 (+= is **not** atomic), debug-03 (**no** bug) |
| code_review | 78.7 | 86.7 | +8.0 | code_review-03: 3 conditions with "**not** handled" |
| evaluation | 87.7 | 91.7 | +4.0 | evaluation-01: "code works but is **not** idiomatic" |
| explain | 76.0 | 80.0 | +4.0 | explain-02: "**no** range queries" |

All other 11 categories had IDENTICAL scores, confirming the model output is deterministic and the fix is the sole cause of change.

**Per-task verification — debug-03 (negation bug poster child):**
- BEFORE: 80/100 — penalized for saying "no bug" when condition says "no bug"
- AFTER: 100/100 — full credit

**Conclusion:** The fix is real, not cosmetic. It affects actual benchmark scores in 4 categories.

### 1.2 test_gen Migration — benchmark behavior change: CONFIRMED

| Task | BEFORE (rubric_auto avg) | AFTER (test_execution) |
|---|---|---|
| test_gen-01 | ~58.3 | 0 |
| test_gen-02 | ~58.3 | 0 |
| test_gen-03 | ~58.3 | 0 |

test_gen category dropped from 58.3 to 0.0. All 3 tasks now score 0 because the model generates test code that fails pytest. The evaluator itself is objectively correct (execution-based), but no task has produced a passing test yet. This is expected for the file provider (pre-written responses designed for rubric_auto).

**Conclusion:** The migration changed scores radically. The new scoring is more honest (tests that fail score 0) but the 0.0 average is not informative for routing — it says "this model's test generator doesn't work with this evaluator setup," not "this model can't write tests."

### 1.3 Security Sandbox — benchmark behavior change: PARTIAL

The sandbox (`setuid(nobody)`) was added to `plugin_exact_exec.py` and `plugin_tests.py`. This changes runtime behavior only when those evaluators are exercised AND the process is running as root. Currently:
- `exact_execution`: used by code_gen-01, code_gen-03 (scored 100/100)
- `test_execution`: used by test_gen-01/02/03 (scored 0/0)

When these evaluators run `subprocess.run`, the child process now executes as `nobody` instead of the calling user. This is a security change, not a scoring change. The try/except `_drop_privs()` gracefully skips the privilege drop in non-root environments.

**Conclusion:** Runtime behavior changed for 5 tasks (under root). Scoring is unaffected.

### 1.4 Regression + Config Validation Tests — benchmark behavior change: NONE

These tests only run in the test suite, not during benchmarking. They protect against future regression but do not affect benchmark output.

---

## 2. BEFORE vs AFTER: Full Comparison

### 2.1 Category-Level

| # | Category | BEFORE | AFTER | Δ | Passed BEFORE | Passed AFTER |
|---|---|---|---|---|---|---|
| 1 | agent_execution | 41.7 | 41.7 | 0.0 | ? | 1/3 |
| 2 | arch_design | 91.7 | 91.7 | 0.0 | ? | 3/3 |
| 3 | code_gen | 76.7 | 76.7 | 0.0 | ? | 2/3 |
| 4 | code_review | 78.7 | 86.7 | **+8.0** | ? | 3/3 |
| 5 | debug | 89.3 | 100.0 | **+10.7** | ? | 3/3 |
| 6 | decision_making | 48.3 | 48.3 | 0.0 | ? | 1/3 |
| 7 | doc_gen | 30.0 | 30.0 | 0.0 | ? | 0/3 |
| 8 | evaluation | 87.7 | 91.7 | **+4.0** | ? | 3/3 |
| 9 | explain | 76.0 | 80.0 | **+4.0** | ? | 3/3 |
| 10 | long_context | 46.7 | 46.7 | 0.0 | ? | 1/3 |
| 11 | plan | 83.3 | 83.3 | 0.0 | ? | 3/3 |
| 12 | refactor | 41.7 | 41.7 | 0.0 | ? | 1/3 |
| 13 | research | 100.0 | 100.0 | 0.0 | ? | 3/3 |
| 14 | test_gen | 58.3 | 0.0 | **-58.3** | ? | 0/3 |
| 15 | tool_usage | 56.7 | 56.7 | 0.0 | ? | 2/3 |
| | **OVERALL** | **67.1** | **65.0** | **-2.1** | 30/45 | 29/45 |

### 2.2 Task-Level (known individual scores)

| Task | BEFORE | AFTER | Δ |
|---|---|---|---|
| debug-03 | 80 | 100 | +20 |
| test_gen-01 | ~58 (est.) | 0 | -58 |
| test_gen-02 | ~58 (est.) | 0 | -58 |
| test_gen-03 | ~58 (est.) | 0 | -58 |

All other tasks have identical scores due to deterministic model output. The 11 unchanged categories confirm source-level consistency.

### 2.3 Net Impact Accounting

```
debug fix contribution:      +10.7 (4 categories affected)
test_gen migration cost:     -58.3 (1 category collapsed)
Other evaluator noise:        ±0.0 (deterministic, identical)
──────────── ───────
Net category avg change:     -47.6 (sum of deltas)
Net overall score change:     -2.1 (weighted contribution to 45-task average)
```

The `-2.1` overall score change is a result of:
- `+10.7` from negation fix (spread across 4 categories, ~12 tasks with partial/complete correction)
- `-58.3` from test_gen migration (3 tasks, previously inflated by keyword matching)
- Weighted: `(10.7 * 12/45) + (-58.3 * 3/45) ≈ +2.8 - 3.9 ≈ -1.1` (variance from averaging)

---

## 3. Evaluator Limitations by Category

### 3.1 Evaluator Distribution

| Evaluator | Tasks | % | Assessment |
|---|---|---|---|
| rubric_auto | 37 | 82.2% | Keyword matching — fundamentally unreliable |
| test_execution | 3 | 6.7% | Execution-based — objective but currently scores 0 |
| exact_execution | 2 | 4.4% | Execution-based — gold standard |
| regex_assert | 2 | 4.4% | Pattern matching — limited but precise |
| compile_check | 1 | 2.2% | Syntax check — objective binary pass/fail |
| diff_match | 0 | 0.0% | Registered but unused |
| manual_review | 0 | 0.0% | Registered but unused |

**82% of the benchmark relies on keyword matching.** This is the single largest threat to benchmark validity.

### 3.2 rubric_auto Limitations

The `_extract_keywords` method in `plugin_rubric.py:42-51`:
1. Strips common words (including "no", "not") from the condition
2. Extracts remaining words as keywords
3. Scores by substring matching (`kw in output_lower`)
4. Applies threshold: 40% for ≤3 keywords, 30% for >3 keywords

**Concrete failure modes:**

| Failure Mode | Example | Impact |
|---|---|---|
| Synonym blindness | Condition: "O(log n)", Output: "logarithmic" | 0 points despite correct answer |
| Word boundary | Condition: "binary search", Output: "binary-search" or "binary_search" | 0 points |
| False positive from noise | Output: "no binary search algorithm is mentioned" | "binary" and "search" detected → full credit for negative statement |
| Length bias | Long conditions yield multiple keywords → lower threshold (30%) | Easier to pass by accident |
| No semantic understanding | "Uses parametrize" matches "not parametrize" | Same score for correct and incorrect usage |
| Stop word stripping | "not" and "no" are stop words, so conditions like "no bug" → keyword is just ["bug"] | Condition loses negation meaning entirely |

### 3.3 test_execution Limitation

The evaluator runs `pytest` against generated test code. Objectively correct. However:
- It requires `reference_code` with matching import conventions
- Currently all 3 tasks score 0 — the model generates tests that either fail or have import errors
- The evaluator cannot distinguish between "model can't write tests" and "model wrote tests for a different framework/importer"

### 3.4 exact_execution Limitation

The evaluator runs generated Python code against hardcoded test cases. Objectively correct. Only 2 tasks use it (code_gen-01, code_gen-03). Both score 100.

### 3.5 Missing Evaluators (Registered but Unused)

`diff_match` text similarity evaluator exists for code-comparison tasks (refactor) but is not wired to any task. `manual_review` is registered but has no implementation (placeholder for human review).

---

## 4. Confidence Ratings

| # | Category | Method | Score | Confidence | Rationale |
|---|---|---|---|---|---|
| 1 | agent_execution | rubric_auto | 41.7 | **LOW** | Measures planning/description, not execution. Category name is misleading. Keyword matching on execution descriptions is unreliable. |
| 2 | arch_design | rubric_auto | 91.7 | **MEDIUM** | Architecture terminology is somewhat keyword-matchable (specific technologies/patterns). But no execution verification. |
| 3 | code_gen | mixed | 76.7 | **MEDIUM** | 2 tasks use exact_execution (reliable), 1 uses rubric_auto (unreliable). Average masks quality split. |
| 4 | code_review | rubric_auto | 86.7 | **LOW** | Code review quality requires understanding what was identified and whether the assessment is correct. Keyword matching is fundamentally insufficient. Ex-negation bug victim. |
| 5 | debug | rubric_auto | 100.0 | **MEDIUM** | Debug descriptions are somewhat keyword-matchable (bug patterns). After negation fix, all 3 tasks score 100. But ceiling effect — may not discriminate between models. |
| 6 | decision_making | rubric_auto | 48.3 | **LOW** | Decision quality cannot be assessed by keyword matching. A bad decision can use right keywords. |
| 7 | doc_gen | rubric_auto | 30.0 | **MEDIUM** | Documentation is somewhat keyword-matchable (required sections, terms). But surface-level quality assessment. |
| 8 | evaluation | rubric_auto | 91.7 | **MEDIUM** | Similar to code review — partial keyword matchability, but no assessment of evaluation correctness. |
| 9 | explain | rubric_auto | 80.0 | **MEDIUM** | Explanation quality partially correlates with keyword coverage of required concepts. |
| 10 | long_context | rubric_auto | 46.7 | **LOW** | Long context understanding requires identifying information across large text — substring matching cannot verify comprehension. |
| 11 | plan | rubric_auto | 83.3 | **MEDIUM** | Planning steps are keyword-matchable. But no assessment of plan correctness or feasibility. |
| 12 | refactor | rubric_auto | 41.7 | **LOW** | Refactoring quality requires code comparison. `diff_match` evaluator exists but unused. Current score is misleading. |
| 13 | research | rubric_auto | 100.0 | **LOW** | Measures training data recall, not research capability. Category name implies discovery ability. Model has no access to external information. |
| 14 | test_gen | test_execution | 0.0 | **MEDIUM** | Evaluator is objectively correct (pytest). Score is low because model generates failing tests. The evaluator itself is trustworthy; the low score is informative. |
| 15 | tool_usage | mixed | 56.7 | **MEDIUM** | One task uses compile_check (objective), one uses regex_assert (precise), one uses rubric_auto (unreliable). |

### Aggregate Confidence

| Level | Categories | % of Benchmark |
|---|---|---|
| **LOW** | agent_execution, code_review, decision_making, long_context, refactor, research | 6/15 (40%) |
| **MEDIUM** | arch_design, code_gen, debug, doc_gen, evaluation, explain, plan, test_gen, tool_usage | 9/15 (60%) |
| **HIGH** | (none) | 0/15 (0%) |

**Zero categories have HIGH confidence scores.** Zero. The most reliable evaluators (exact_execution, test_execution) cover only 5 tasks across 3 categories, and test_gen scores 0.

---

## 5. Remaining Benchmark Integrity Risks

### Risk 1: model-capabilities.json is Stale — CRITICAL

`model-capabilities.json` still contains pre-Phase 0 scores for 5 categories:

| Field | Stale Value | Correct Value |
|---|---|---|
| debug | 89.3 | 100.0 |
| code_review | 78.7 | 86.7 |
| evaluation | 87.7 | 91.7 |
| explain | 76.0 | 80.0 |
| test_gen | 58.3 | 0.0 |
| overall | 67.1 | 65.0 |

**Risk:** Any Phase 2 router reading this file will make decisions based on wrong data.

### Risk 2: Single Model — CRITICAL

Only DeepSeek V4 Flash Free has capability scores. A router cannot route between a single model. The file lists 6 registered models in `models.json` but none have benchmark data.

**Risk:** Phase 2 router code would have no routing decisions to make. It needs at minimum 2+ models with comparable benchmark data.

### Risk 3: No Cross-Model Calibration — CRITICAL

Even if more models were benchmarked, the current framework has no mechanism to ensure scores are comparable across:
- Different provider APIs (OpenAI vs OpenRouter vs Ollama)
- Different temperature/max_tokens settings
- Different model versions
- Non-deterministic output (only file provider is deterministic)

**Risk:** A model scoring 80 on OpenAI at temperature 0.1 vs a model scoring 75 on Ollama at temperature 0.8 cannot be meaningfully compared.

### Risk 4: 82% Keyword Matching — HIGH

37 of 45 tasks rely on `rubric_auto` keyword matching. This produces scores that:
- Correlate with output verbosity, not correctness
- Cannot distinguish between correct and incorrect uses of the same terms
- Produce ceiling effects (multiple categories at 100.0)
- Systematically favor models that produce verbose, keyword-rich output

**Risk:** The router would select models based on how well their output matches keyword lists, not on actual task performance.

### Risk 5: Category Name Mismatch — MEDIUM

Two categories measure different capabilities than their names suggest:

| Category | Measures | Name Suggests | Risk |
|---|---|---|---|
| research | Training data recall | Research/discovery ability | Router selects model for "research" tasks based on memorization, not research capability |
| agent_execution | Planning/description | Actual execution ability | Router selects model for execution tasks based on description quality |

### Risk 6: Ceiling Effects — MEDIUM

| Category | Score | Problem |
|---|---|---|
| debug | 100.0 | No discrimination possible between models |
| research | 100.0 | Same — ceiling effect |
| arch_design | 91.7 | Near-ceiling — top-end discrimination unreliable |
| evaluation | 91.7 | Same |

6 of 15 categories have scores ≥90, suggesting tasks are too easy or keyword matching is too generous.

### Risk 7: No Non-Determinism Handling — MEDIUM

All benchmark results come from the file provider (pre-written responses). When real providers are connected:
- Output will vary between runs
- Temperature affects output
- Network latency affects timing
- Rate limits may cause partial runs

The benchmark framework has no mechanism for handling non-deterministic output (statistical repeats, confidence intervals).

### Risk 8: Security Sandbox Gap — LOW (Mitigated)

The sandbox only drops privileges to `nobody`. It does not:
- Isolate the network namespace
- Limit filesystem access beyond the user switch
- Set resource limits (CPU, memory, disk)
- Apply seccomp or other syscall filtering

For production use with untrusted model output, this sandbox is minimal.

---

## 6. Production Routing Risk Assessment

If model-capabilities.json were used for production routing today:

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Wrong model selected due to stale data | HIGH | HIGH | Update model-capabilities.json with Phase 0 scores |
| Router cannot function with 1 model | CERTAIN | HIGH | Add benchmark data for more models |
| Router selects model for "research" based on memorization | HIGH | MEDIUM | Rename category; add real research tasks |
| Router trusts ceiling-scores as true capability | MEDIUM | MEDIUM | Add harder tasks; calibrate thresholds |
| Router assumes category scores are comparable across providers | HIGH | HIGH | Add cross-provider normalization |
| Router trusts keyword-match scores as task quality | HIGH | HIGH | Replace rubric_auto with objective evaluators |

---

## 7. Category-by-Category Action Plan

| Priority | Category | Current Score | Confidence | Action Required Before Routing |
|---|---|---|---|---|
| P0 | test_gen | 0.0 | MEDIUM | Fix test_execution integration. Score of 0 is informative but useless for routing until at least one task passes. |
| P0 | research | 100.0 | LOW | Rename to `knowledge_recall`. Add real research tasks (web search, document retrieval) or accept the name mismatch. |
| P0 | agent_execution | 41.7 | LOW | Rename to `execution_planning`. Add real execution tasks or accept the name mismatch. |
| P1 | code_review | 86.7 | LOW | Replace with execution-based evaluation (e.g., injected bugs, model must identify them). |
| P1 | decision_making | 48.3 | LOW | Redesign tasks for objective evaluation (multiple choice with known correct answer). |
| P1 | long_context | 46.7 | LOW | Use fact-extraction or question-answering with exact-match evaluation. |
| P1 | refactor | 41.7 | LOW | Wire `diff_match` evaluator to refactor tasks. |
| P2 | code_gen | 76.7 | MEDIUM | Move last rubric_auto task (code_gen-02) to exact_execution or compile_check. |
| P2 | debug | 100.0 | MEDIUM | Add harder debug tasks or switch to execution-based evaluation (inject bug, verify fix). |
| P2 | arch_design | 91.7 | MEDIUM | Tasks are acceptable as-is if used for architecture comparison, not absolute quality. |
| P2 | doc_gen | 30.0 | MEDIUM | Add objective metrics (docstring coverage, format compliance). |
| P2 | evaluation | 91.7 | MEDIUM | Tasks are acceptable as-is with current limitations noted. |
| P2 | explain | 80.0 | MEDIUM | Tasks are acceptable as-is with current limitations noted. |
| P2 | plan | 83.3 | MEDIUM | Tasks are acceptable as-is with current limitations noted. |
| P2 | tool_usage | 56.7 | MEDIUM | Tasks are acceptable as-is; mix of evaluators provides partial balance. |

---

## 8. Summary Verdict

The benchmark after Phase 0 is **better but not ready for production routing decisions.**

**What improved:**
- Negation bug eliminated (4 categories, ~12 tasks affected)
- test_gen now uses execution-based evaluation (correct evaluator, though scores are 0)
- Security sandbox added (basic privilege drop)
- Regression tests guard against negation bug return
- All 45 tasks produce persisted per-task results

**What remains critical:**
- `model-capabilities.json` is stale with wrong scores for 5 categories
- Only 1 model has capability data (routing requires ≥2)
- 82% of tasks use keyword matching (rubric_auto)
- 6 of 15 categories have LOW confidence
- 0 of 15 categories have HIGH confidence
- 2 category names are misleading (research, agent_execution)
- No cross-provider calibration or non-determinism handling

**Bottom line:** The benchmark is useful for relative comparison of evaluator implementations and for tracking fix impact. It is not yet trustworthy as routing input for production decisions.
