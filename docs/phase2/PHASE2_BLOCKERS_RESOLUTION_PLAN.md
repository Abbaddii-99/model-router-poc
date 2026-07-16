# Phase 2 Blocker Resolution Plan

**Date:** 2026-07-15
**Based on:** `PHASE2_READINESS_AUDIT.md`, `ROUTER_INPUT_VALIDATION.md`, `PHASE2_GO_NO_GO_DECISION.md`

---

## Blocker Map

All NO GO blockers from the audit converted to concrete engineering tasks, with severity classification.

### Classification Key

| Tier | Label | Gate Impact |
|---|---|---|
| **Critical** | Must fix before router | Router produces wrong output or no output |
| **Important** | Should fix before production | Router produces misleading output |
| **Nice-to-have** | Can defer to v2 | Router works correctly but with reduced precision |

---

## Blockers

---

### B-001: Stale model-capabilities.json

**Tier:** Critical
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 1, ROUTER_INPUT_VALIDATION.md §2

**Root cause:** `model-capabilities.json` was generated before Phase 0 and never updated after the negation fix and test_gen migration. The file has correct scores for 10 of 15 categories but confidently wrong scores for 5.

**Impact on routing quality:** If a router reads this file, routing decisions for `debug`, `code_review`, `evaluation`, `explain`, and `test_gen` will be based on incorrect scores. A router that sees `debug=89.3` instead of `debug=100.0` would incorrectly rank models. `test_gen=58.3` vs actual `0.0` is the most dangerous — a router would select a model for test generation based on entirely fabricated capability.

**Files affected:**
- `/root/model-router-poc/model-capabilities.json` — contains stale scores
- Possibly a script that generates this file from benchmark output (no dedicated script found; runner.py does not write it)

**Estimated effort:** 30 minutes
- Compare Phase 0 benchmark per-task results against current model-capabilities.json values
- Update the 5 incorrect category scores and the overall score (67.1 → 65.0)
- Add `run_id` field for provenance

**Validation method:**
- Run: every score in model-capabilities.json matches the category average computed from Phase 0 per-task result files
- Automated: `validate_capabilities()` function that cross-references against `benchmarks/output/results/2026-07-15_benchmark_v1/per_task/`

**Dependencies:** None

**Task ID:** T-001

---

### B-002: Single Model with Benchmark Data

**Tier:** Critical
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 2, ROUTER_INPUT_VALIDATION.md §3 Issue 1

**Root cause:** Only `DeepSeek V4 Flash Free` has capability scores. `models/models.json` registers 6 models but the remaining 5 have no benchmark data. A router can only route between ≥2 models.

**Impact on routing quality:** With one model, every task classification maps to the same model. The router's output is a constant. This is not routing — it is a pass-through. There is no routing decision to evaluate or validate.

**Files affected:**
- `/root/model-router-poc/model-capabilities.json` — only 1 entry in `models` array
- `/root/model-router-poc/benchmarks/models/models.json` — 5 models registered with no benchmark results
- `/root/model-router-poc/benchmarks/populate_responses.py` — may need new entries for the second model
- Task JSON files may need additional pre-written responses (if using file provider)

**Estimated effort:** 2-4 hours per additional model
- Choose second model from registered ones
- Generate or record pre-written responses for all 45 tasks
- Run `run_benchmark(model_subset='Model Name')`
- Append new model entry to model-capabilities.json

**Validation method:**
- model-capabilities.json contains ≥2 model entries
- Both entries have valid scores for all 15 categories
- Both entries reference result files that exist on disk
- Running router with `--models both` produces non-constant output

**Dependencies:** T-001 (update stale data first so the first model's data is correct before duplicating the pattern)

**Task ID:** T-002

---

### B-003: 82% Keyword Matching (rubric_auto Dominance)

**Tier:** Important
**Source:** PHASE2_READINESS_AUDIT.md §3.1, §5 Risk 4, §4

**Root cause:** 37 of 45 tasks use `RubricEvaluator` which scores by substring keyword matching. This is fundamentally incapable of measuring code correctness, logic validity, or output quality. It measures keyword coverage of model output.

**Impact on routing quality:** The router uses scores that:
- Correlate with output verbosity, not correctness
- Cannot distinguish "code uses recursion" from "code does not use recursion"
- Produce ceiling effects (a model that lists enough keywords scores 100 regardless of correctness)
- Systematically favor long, keyword-dense output over concise correct answers

**Files affected:**
- `/root/model-router-poc/benchmarks/evaluators/plugin_rubric.py` — the scoring engine
- Task JSON files (37 files) — each needs either a different evaluator or redesigned rubric
- `/root/model-router-poc/benchmarks/evaluators/plugin_diff.py` — exists, unused, could replace rubric for code-comparison tasks
- `/root/model-router-poc/benchmarks/evaluators/plugin_exact_exec.py` — exists, used by 2 tasks, could be extended to more
- New evaluator files needed for categories without an objective evaluator

**Estimated effort:** 3-5 days (not hours)

This is not a single fix. Each category requires analysis of what objective evaluation means for that capability:
- `code_review`: inject known bugs, model must identify them (exact_match)
- `decision_making`: multiple choice with answer key (exact_match)
- `long_context`: fact-extraction with answer key (exact_match)
- `refactor`: wire diff_match evaluator (1 hour if tasks accept it)
- `research`: already renamed to knowledge_recall, MCQ evaluation is adequate
- `agent_execution`: rename to planning, MCQ or keyword matching is adequate

**Validation method:**
- After changes, number of rubric_auto tasks drops from 37 to target (e.g., ≤10)
- Categories migrated to objective evaluators have score variance analysis (high variance = insufficient tasks)
- Router decision quality improves (measured by: does the router prefer the model with objectively better output?)

**Dependencies:** None strictly, but should be done after T-001, T-002, T-004 (fix easy wins first)

**Task ID:** T-003

---

### B-004: Category Name Mismatches

**Tier:** Important
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 5

**Root cause:** The categories `research` and `agent_execution` measure different capabilities than their names imply:
- `research`: measures training data memorization (not research/discovery ability)
- `agent_execution`: measures planning/description (not actual execution ability)

**Impact on routing quality:** A production router selects a model for "research" tasks based on memorization score. The developer who uses the router expects research capability. This is a semantic mismatch that propagates to every downstream user of the router.

**Files affected:**
- `/root/model-router-poc/model-capabilities.json` — category keys
- `/root/model-router-poc/benchmarks/tasks/research/` directory (rename to knowledge_recall)
- `/root/model-router-poc/benchmarks/tasks/agent_execution/` directory (rename to execution_planning)
- 6 task JSON files (3 per category) — update `category` field
- Task ID field updates (`research-01` → `knowledge_recall-01`, etc.)
- `/root/model-router-poc/benchmarks/tests/test_task_validation.py` — update `VALID_CATEGORIES` set
- Any router code that references category names

**Estimated effort:** 30 minutes for renames
- Directory renames: `mv benchmarks/tasks/research benchmarks/tasks/knowledge_recall`
- Update category field in 6 JSON files
- Update `VALID_CATEGORIES` in test file
- Update model-capabilities.json keys

**Validation method:**
- `test_all_categories_present` passes with new category names
- Old category names are absent from all config files
- Router tests reference correct category names

**Dependencies:** None

**Task ID:** T-004

---

### B-005: test_gen Scoring 0.0

**Tier:** Important
**Source:** PHASE2_READINESS_AUDIT.md §1.2, §3.3

**Root cause:** test_gen tasks now use `test_execution` evaluator (pytest), but the model's pre-written responses produce tests that fail when executed. The imported modules (`from reference import ...`) exist because the evaluator writes `reference_code` to `reference.py`, but the tests themselves have issues (missing dependencies, incorrect assertions, or test logic errors).

**Impact on routing quality:** test_gen score of 0.0 is uninformative. The router cannot distinguish between "this model cannot write tests" and "this model's tests failed for environmental reasons." A score of 0 with 0 variance provides no signal for routing.

**Files affected:**
- `/root/model-router-poc/benchmarks/tasks/test_gen/test_gen-01.json` — reference_code or model response may need alignment
- `/root/model-router-poc/benchmarks/tasks/test_gen/test_gen-02.json` — same
- `/root/model-router-poc/benchmarks/tasks/test_gen/test_gen-03.json` — same
- `/root/model-router-poc/benchmarks/populate_responses.py` — model responses for test_gen tasks
- `/root/model-router-poc/benchmarks/evaluators/plugin_tests.py` — may need diagnostic output improvements

**Estimated effort:** 1-2 hours
- Run pytest manually on each test_gen task's reference_code + model output
- Identify why tests fail (import error? assertion failure? timeout?)
- Fix model responses or reference_code to produce at least 1 passing test
- Re-run benchmark and confirm score changes

**Validation method:**
- At least 1 of 3 test_gen tasks scores > 0 after fix
- The passing test execution leaves traceable evidence (not keyword matching)
- Manually verified: the model response is a valid test for the reference code

**Dependencies:** None

**Task ID:** T-005

---

### B-006: Ceiling Effects

**Tier:** Important
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 6

**Root cause:** 6 of 15 categories have scores ≥90. This means the benchmark cannot distinguish between models at the top end. debug=100.0, research=100.0, arch_design=91.7, evaluation=91.7. The tasks are either too easy or keyword matching is too generous.

**Impact on routing quality:** A router cannot differentiate between a model that scores 92 and one that scores 100 in the same category. Both appear equally capable, which may be false. The router would fall back to secondary criteria (tiebreakers) or random selection, which may pick the wrong model.

**Files affected:**
- Task JSON files for affected categories — need harder tasks or stricter rubrics
- `/root/model-router-poc/benchmarks/evaluators/plugin_rubric.py` — keyword threshold tuning may help slightly but won't fundamentally fix ceiling

**Estimated effort:** 4-8 hours per affected category
- Analysis: is the ceiling from easy tasks or generous evaluation?
- Design: add harder tasks or stricter evaluation criteria
- Implementation: new tasks or rubric revisions
- Validation: re-run benchmark, verify score spread increases

**Validation method:**
- Ceiling categories have score spread ≥20 points between worst and best model
- After fix, category scores are not all at ceiling for any model

**Dependencies:** T-002 (needs ≥2 models to measure spread), partially T-003 (objective evaluators naturally reduce ceiling effects)

**Task ID:** T-006

---

### B-007: No Cross-Provider Calibration

**Tier:** Nice-to-have
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 3

**Root cause:** The benchmark framework applies no normalization when models use different providers. Scores from OpenAI (temperature 0.1) and Ollama (temperature 0.8) are stored with the same schema but different runtime characteristics. The file provider produces deterministic output; real providers do not.

**Impact on routing quality:** Models benchmarked with different providers or temperature settings will have scores that reflect provider characteristics, not model capability. A router treating these scores as directly comparable will make incorrect decisions.

**Files affected:**
- `/root/model-router-poc/model-capabilities.json` — needs per-model metadata
- `/root/model-router-poc/benchmarks/runner.py` — needs to record provider, temperature, max_tokens per run
- `/root/model-router-poc/benchmarks/output/reports/` — report generation should include provider info
- Router code — needs normalization logic

**Estimated effort:** 2-3 hours
- Add provider metadata to model-capabilities.json schema
- Implement normalization function (min-max scaling within each provider, or equalization)
- Document calibration assumptions

**Validation method:**
- Two runs of the same model with different temperatures produce scores within a defined tolerance (e.g., ±5%)
- After normalization, cross-provider score differences correlate with model ability, not provider choice

**Dependencies:** T-001, T-002 (needs ≥2 models and accurate data first)

**Task ID:** T-007

---

### B-008: No Non-Determinism Handling

**Tier:** Nice-to-have
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 7

**Root cause:** The benchmark runs each model once and records a single score per task. With real provider APIs, model output varies between runs (temperature > 0). Single-run scores have unknown reliability.

**Impact on routing quality:** A single run may produce outlier scores (unusually good or bad). The router would make decisions based on a sample size of 1. Score differences of 5-10 points could be noise, not signal.

**Files affected:**
- `/root/model-router-poc/benchmarks/runner.py` — needs multi-run support
- `/root/model-router-poc/model-capabilities.json` — needs confidence intervals
- `/root/model-router-poc/benchmarks/output/reports/` — needs variance reporting

**Estimated effort:** 3-4 hours
- Add `--runs N` parameter to benchmark runner
- Compute mean, stddev, and 95% CI for each task and category
- Store confidence metadata in model-capabilities.json

**Validation method:**
- Running the same model 3 times produces overlapping confidence intervals for each category
- CI widths are small enough (< ±10 points) to be useful for routing

**Dependencies:** T-002 (needs ≥2 models), T-007 (cross-provider calibration before multi-run)

**Task ID:** T-008

---

### B-009: Score Granularity

**Tier:** Nice-to-have
**Source:** ROUTER_INPUT_VALIDATION.md §3 Issue 4

**Root cause:** model-capabilities.json stores only category averages (rounded to 1 decimal). Per-task scores, pass/fail status, and evaluator identity are stored in the per-task result files but not in model-capabilities.json. A router can only access category-level aggregates.

**Impact on routing quality:** A category average hides variance. agent_execution=41.7 could mean scores 0, 50, 75 or 40, 42, 43 — very different distributions. The router has no way to distinguish these cases. Routing decisions based on averages are brittle.

**Files affected:**
- `/root/model-router-poc/model-capabilities.json` — needs per-task score array
- `/root/model-router-poc/benchmarks/reports/` — report generation

**Estimated effort:** 1 hour
- Add per-task score array alongside category average
- Add pass/fail count
- Add evaluator identity per task

**Validation method:**
- Category average in model-capabilities.json matches mean of per-task scores
- Per-task scores match the corresponding result file on disk
- Pass/fail counts match manual inspection

**Dependencies:** T-001 (update stale data first)

**Task ID:** T-009

---

### B-010: Security Sandbox Gap

**Tier:** Nice-to-have
**Source:** PHASE2_READINESS_AUDIT.md §5 Risk 8

**Root cause:** The sandbox added in Phase 0 drops privileges to `nobody` but does not isolate network, filesystem beyond UID, CPU, memory, or syscalls. Untrusted model output still has broad access.

**Impact on routing quality:** None — this is a security risk, not a scoring risk. It does not affect the router's decision quality.

**Files affected:**
- `/root/model-router-poc/benchmarks/evaluators/plugin_exact_exec.py` — `_drop_privs` function
- `/root/model-router-poc/benchmarks/evaluators/plugin_tests.py` — `_drop_privs` function

**Estimated effort:** 4-8 hours for production-grade isolation
- Add `subprocess.run` resource limits (timeout already exists)
- Add network namespace isolation (CLONE_NEWNET)
- Add filesystem sandboxing (temp directory only)
- Consider seccomp policy for Python execution

**Validation method:**
- Model output containing malicious code (`os.system('rm -rf /')`) does not affect host system
- Valid model output still executes and scores correctly
- Unit tests verify sandbox enforcement

**Dependencies:** None

**Task ID:** T-010

---

### B-011: Unused Evaluators

**Tier:** Nice-to-have
**Source:** PHASE2_READINESS_AUDIT.md §3.5

**Root cause:** `diff_match` and `manual_review` evaluators are registered in the plugin system but no task uses them. `diff_match` could replace rubric_auto for refactor tasks. `manual_review` has no implementation.

**Impact on routing quality:** Minimal. The unused evaluators are missed opportunities, not active risks. Wiring `diff_match` to refactor tasks would improve refactor score trustworthiness.

**Files affected:**
- Task JSON files for refactor category — wire `diff_match` evaluator
- `/root/model-router-poc/benchmarks/evaluators/plugin_diff.py` — verify implementation quality

**Estimated effort:** 1-2 hours
- Review diff_match implementation for correctness
- Add `expected_output` to refactor task configs
- Switch evaluator method in refactor task JSONs
- Re-run benchmark and compare scores

**Validation method:**
- refactor tasks use `diff_match` evaluator (confirmed by `test_all_eval_methods_have_plugins`)
- Diff score correlates with human judgment of refactoring quality (qualitative)

**Dependencies:** Related to T-003 (evaluator migration work)

**Task ID:** T-011

---

### B-012: No Score Provenance

**Tier:** Nice-to-have
**Source:** ROUTER_INPUT_VALIDATION.md §3 Issue 3

**Root cause:** model-capabilities.json does not link to the benchmark run that produced the scores. No `run_id`, no `dataset_version`, no evaluator version. Results can be overwritten without trace.

**Impact on routing quality:** When scores change between runs, there is no audit trail to explain why. A router consumer cannot distinguish between "benchmark was improved" and "model was improved" as causes of score change.

**Files affected:**
- `/root/model-router-poc/model-capabilities.json` — add `run_id`, `dataset_version`, `evaluator_version`
- `/root/model-router-poc/benchmarks/runner.py` — write provenance data when generating model-capabilities.json

**Estimated effort:** 30 minutes
- Add `run_id` matching benchmark output directory
- Add `dataset_version` (use a hash of the task directory)
- Add `evaluator_version` (use a manifest or hash of evaluator files)

**Validation method:**
- model-capabilities.json has non-null provenance fields
- `run_id` directory exists under `benchmarks/output/results/`
- `dataset_version` changes when tasks are added/modified

**Dependencies:** T-001 (update while refreshing model-capabilities.json)

**Task ID:** T-012

---

## Summary

| ID | Blocker | Tier | Effort | Dependencies |
|---|---|---|---|---|
| T-001 | Stale model-capabilities.json | Critical | 30 min | None |
| T-002 | Single model | Critical | 2-4 hr | T-001 |
| T-003 | 82% keyword matching | Important | 3-5 days | T-001, T-002, T-004 |
| T-004 | Category name mismatches | Important | 30 min | None |
| T-005 | test_gen scoring 0.0 | Important | 1-2 hr | None |
| T-006 | Ceiling effects | Important | 4-8 hr per cat | T-002 |
| T-007 | No cross-provider calibration | Nice-to-have | 2-3 hr | T-001, T-002 |
| T-008 | No non-determinism handling | Nice-to-have | 3-4 hr | T-002, T-007 |
| T-009 | Score granularity | Nice-to-have | 1 hr | T-001 |
| T-010 | Security sandbox gap | Nice-to-have | 4-8 hr | None |
| T-011 | Unused evaluators | Nice-to-have | 1-2 hr | T-003 (related) |
| T-012 | No score provenance | Nice-to-have | 30 min | T-001 |

### Cumulative Effort by Tier

| Tier | Tasks | Estimated Total |
|---|---|---|
| Critical | T-001, T-002 | 2.5-4.5 hours |
| Important | T-003, T-004, T-005, T-006 | 4.5-11 days |
| Nice-to-have | T-007, T-008, T-009, T-010, T-011, T-012 | 11.5-18.5 hours |

### Execution Order

```
Phase 2.0 (Critical — required for any router)
├── T-001: Fix stale data (30 min)
└── T-002: Add second model (2-4 hr)
     (Gate: router can produce non-constant output)

Phase 2.1 (Important — required for production router)
├── T-005: Fix test_gen score (1-2 hr)
├── T-004: Rename categories (30 min)
├── T-003: Reduce keyword matching (3-5 days)
└── T-006: Fix ceiling effects (4-8 hr per category)
     (Gate: router decisions correlate with actual capability)

Phase 2.2 (Nice-to-have — router v2)
├── T-007: Cross-provider calibration (2-3 hr)
├── T-008: Non-determinism handling (3-4 hr)
├── T-009: Score granularity (1 hr)
├── T-010: Security sandbox (4-8 hr)
├── T-011: Unused evaluators (1-2 hr)
└── T-012: Score provenance (30 min)
     (Gate: scores are statistically sound and auditable)
```
