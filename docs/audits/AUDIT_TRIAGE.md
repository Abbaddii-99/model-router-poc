# Audit Triage — Meta-Audit of AUDIT_VERIFICATION.md

## Executive Summary

The audit was largely accurate: 10 of 12 findings are **valid** in some form. However, 4 findings were **overstated** in severity, and 1 finding was **wrong** (rubric leakage). The meta-audit reclassifies all findings by evidential confidence, actual impact on Phase 2 readiness, and implementation effort. The recommended fix order changes: the **negation bug is Critical but the test_gen evaluator mismatch delivers higher ROI** (10-min fix, 3 tasks corrected).

### Verdict on the Audit
- **False positives identified**: 1 (rubric leakage — the audit was wrong)
- **Overstated conclusions**: 4 (refactor evaluator, research category, agent_execution, statistical insufficiency)
- **Undiscovered issues**: 1 (no security sandbox for code execution evaluators)
- **Recommended Phase 2 decision**: **Go with conditions** — fix 3 items (negation bug, test_gen evaluator, research rename) before starting router

---

## Verified Findings — Classification & Confidence

### Finding 1: RubricEvaluator Negation Bug

| Dimension | Assessment |
|---|---|
| **Classification** | **Proven by code + Proven by benchmark results** |
| **Evidence** | Code at `plugin_rubric.py:54-62` (negation extraction) + `:73-82` (penalty application) + saved result `debug-03.json` showing 30/50 instead of 50/50 |
| **Confidence** | 100%. Complete execution trace reproduced from source to output file. |
| **Impact** | **Critical** — Systematically corrupts every `rubric_auto` task (40/45). Deflates scores whenever rubric condition and model output both contain "no"/"not". |
| **Effort** | **<1 hour** — Remove 8 lines of code |
| **False positive risk** | None. The bug is mathematically proven. |

---

### Finding 2: Rubric Leakage into Prompts

| Dimension | Assessment |
|---|---|
| **Classification** | **Rejected by code** |
| **Evidence** | `runner.py:72` sends only `task["prompt"]` — rubric and scoring_rubric fields are never included |
| **Confidence** | 100% |
| **Impact** | **None** — The original claim was incorrect. Benchmark is not leaking rubrics. |
| **Effort** | **None needed** |
| **Triage** | **False positive in original audit.** Downgrade from Critical to No Fix. |

---

### Finding 3: test_gen Tasks Using rubric_auto

| Dimension | Assessment |
|---|---|
| **Classification** | **Proven by code** |
| **Evidence** | `test_gen-01.json:8-10` has `"method": "rubric_auto"` + `reference_code` field (consumed only by `TestExecutionEvaluator` at `plugin_tests.py:13-14`). `RubricEvaluator` ignores `reference_code` entirely. |
| **Confidence** | 100%. Clear config mismatch — the fields were set up for one evaluator but wired to another. |
| **Impact** | **High** — 3 tasks produce unreliable scores. Category average `test_gen` (58.3 in current run) is based on keyword hits, not actual test execution. |
| **Effort** | **<1 hour** — Change 3 strings from `"rubric_auto"` to `"test_execution"` |
| **False positive risk** | None. Config error is unambiguous. |
| **Triage** | **Confirmed. Highest ROI fix in the entire audit** — max impact for minimal effort. |

---

### Finding 4: refactor Tasks Using rubric_auto

| Dimension | Assessment |
|---|---|
| **Classification** | **Reasonable inference** (not proven by benchmark results) |
| **Evidence** | Tasks use `rubric_auto` (proven). `diff_match` is available (proven). That `diff_match` is **strictly better** is an inference — not proven. |
| **Confidence** | **60%** — diff_match compares against ONE canonical expected output. Multiple valid refactorings exist. A model that writes `def discount(amount):` instead of `def apply_discount(total):` would score lower on diff_match despite being a correct refactoring. The inference that this is a strict improvement is questionable. |
| **Impact** | **Medium → Low** — The current rubric_auto evaluation for refactor tasks is noisy but not completely broken. Models that mention "extract", "function", etc. do tend to be attempting the right thing. diff_match with a single expected output introduces a different class of error (penalizing valid alternatives). |
| **Effort** | **1–4 hours** — Must write 3 canonical expected outputs and test that they don't penalize valid alternatives too harshly |
| **False positive risk** | **Medium** — The audit overstated the improvement from switching evaluators. The gain from `rubric_auto` → `diff_match` for refactoring tasks is incremental, not transformative. |
| **Triage** | **Downgrade from Medium to Low priority.** Defer to Phase 2.1. The improvement is real but marginal, and requires writing and validating canonical outputs. |

---

### Finding 5: code_gen-02 Evaluator Mismatch

| Dimension | Assessment |
|---|---|
| **Classification** | **Reasonable inference + Corrected** |
| **Evidence** | Task has `"test_cases": []` with `rubric_auto` (proven). Original audit said "use `exact_execution`" — this was **wrong** because linked-list inputs aren't JSON-serializable (`plugin_exact_exec.py:37-39` uses `json.dumps` for inputs). |
| **Confidence** | 80% (for the corrected version: use `test_execution`) |
| **Impact** | **Low** — Only 1 task affected. The score (30 in current run) may change but won't significantly affect the `code_gen` category average (76.7). |
| **Effort** | **1–4 hours** — Need to write reference implementation and pytest-compatible tests |
| **False positive risk** | **Low** — The audit correctly identified the mismatch. The original fix suggestion was wrong but the verification document already corrected it. |
| **Triage** | **Confirmed but Low priority.** Fix in Phase 2.0 only if time permits. Category average won't shift meaningfully. |

---

### Finding 6: research Category Validity

| Dimension | Assessment |
|---|---|
| **Classification** | **Reasonable inference** |
| **Evidence** | Task prompts ask recall questions (proven by task files). Model cannot browse web (true). That this makes the category name "misleading" is a reasonable inference. |
| **Confidence** | **90%** — The tasks are clearly knowledge-recall. Whether this matters depends on interpretation. |
| **Impact** | **Medium (not High)** — The scores measure SOMETHING real (technical knowledge recall). The category name is misleading but the score validity is not zero. A model that scores 100 on these tasks DOES know the Docker API endpoint — that's useful signal for a router. Renaming the category improves interpretability but doesn't fix a scoring bug. |
| **Effort** | **<1 hour** — Rename directory and update 3 JSON files + test constants |
| **False positive risk** | **Low** — The tasks ARE mislabeled. But "High severity" implies scores are invalid, which is overstatement. The scores are valid for "knowledge_recall" but not for "research." |
| **Triage** | **Downgrade from High to Medium.** Worth fixing for clarity but not blocking. Quick win to include in Phase 2.0. |

---

### Finding 7: agent_execution Category Validity

| Dimension | Assessment |
|---|---|
| **Classification** | **Reasonable inference** |
| **Evidence** | Task prompts use imperative "Execute these steps..." (proven). Model produces text, not side effects (proven by output files). Scores measure description quality, not execution (inferred). |
| **Confidence** | **90%** — The task-measurement mismatch is real but the current scores aren't zero-information. A model that describes correct Docker commands IS more likely to execute them correctly when given tool access. |
| **Impact** | **Medium (not High)** — The tasks measure "execution planning" (which is a real and useful capability for a router). The category name is aspirational. This is a documentation/expectation issue, not a scoring corruption issue. |
| **Effort** | **2–3 hours** for sandboxed shell exec evaluator OR 30 minutes for renaming to "execution_planning" |
| **False positive risk** | **Medium** — The audit claimed "High severity" because the category doesn't measure what it claims. But the category still measures something useful for model routing. The severity is inflated. |
| **Triage** | **Downgrade from High to Medium.** Fix by renaming category (quick) or building shell executor (better but slower). Do the rename in Phase 2.0, defer executor to Phase 2.1. |

---

### Finding 8: debug-02 ↔ explain-03 Overlap

| Dimension | Assessment |
|---|---|
| **Classification** | **Reasonable inference** |
| **Evidence** | Both tasks involve race conditions in Python threading (proven by task files). |
| **Confidence** | 100% on factual overlap; 70% on "this is a problem" — overlapping tasks across categories is common in benchmarks (MMLU, HumanEval all have related items). |
| **Impact** | **Low** — Slight over-weighting of race-condition knowledge in overall score. Minor. |
| **Effort** | **<1 hour** to replace one task |
| **Triage** | **Confirmed but Low. Defer indefinitely.** Not blocking for Phase 2. |

---

### Finding 9: exact_execution Output Parsing Risk

| Dimension | Assessment |
|---|---|
| **Classification** | **Speculation (not triggered by any task)** |
| **Evidence** | Code at `plugin_exact_exec.py:63-70` has a fallback path. No current task triggers the failure mode. |
| **Confidence** | 10% (that the risk materializes for current tasks) — 100% (that the code would break for exotic types) |
| **Impact** | **Low** — Fallback to `str(expected)` handles all current task types correctly |
| **Effort** | **<1 hour** to clean up the parsing logic |
| **Triage** | **Low priority. Defer.** Not triggered by any existing task. Cosmetic concern only. |

---

### Finding 10: Token Counting Is Wrong

| Dimension | Assessment |
|---|---|
| **Classification** | **Proven by code** |
| **Evidence** | `interface.py:37-38` — `len(text.split())` is word count, not token count. |
| **Confidence** | 100% |
| **Impact** | **Low** — Recorded in output but not consumed by scoring. Only affects metadata. |
| **Effort** | **<1 hour** — Use tiktoken or a heuristic |
| **Triage** | **Low priority. Defer.** Cosmetic until cost-per-token calculations matter. |

---

### Finding 11: Statistical Insufficiency (3 tasks/category)

| Dimension | Assessment |
|---|---|
| **Classification** | **Reasonable inference** |
| **Evidence** | `runner.py:122-123` averages 3 scores per category. Statistical power with n=3 is low (proven by math). |
| **Confidence** | **85%** — The math is correct, but whether this blocks model selection depends on the use case. For identifying STRONG vs WEAK categories (e.g., code_gen=77 vs doc_gen=30), 3 tasks is sufficient. For fine-grained ranking (e.g., code_gen=77 vs code_review=79), 3 tasks is not sufficient. |
| **Impact** | **High → Medium** — The audit said "cannot be reliably rank-ordered." This is true for close scores but not for widely separated ones. The gap between `research` (100) and `doc_gen` (30) is real even with n=3. The impact is overstated. |
| **Effort** | **Multi-day** for expanding to 10+/category (105 new tasks) |
| **False positive risk** | **Low** — The concern is valid but the severity is exaggerated. The benchmark can produce useful coarse-grained signals with 3 tasks per category. |
| **Triage** | **Downgrade from High to Medium.** The fix (105 new tasks) is Phase 2.1 work, not a Phase 2 gate. Document the limitation and add CIs instead. |

---

### Finding 12: Unused Evaluators

| Dimension | Assessment |
|---|---|
| **Classification** | **Proven by code** |
| **Evidence** | `plugin_diff.py:32`, `plugin_tests.py:55`, `plugin_manual.py:26` — all registered, all unused. |
| **Confidence** | 100% on registration status. 80% on whether each should be used. |
| **Impact** | **Varies by evaluator:** `test_execution` = High (3 misconfigured tasks), `diff_match` = Low (debatable improvement), `manual_review` = None (intentionally idle) |
| **Effort** | **Varies:** test_gen fix = <1hr (already covered in Finding 3); refactor fix = 1-4hr; manual_review = 0 |
| **Triage** | **Split into sub-findings.** test_execution is High and covered by Finding 3. diff_match is Low and covered by Finding 4. manual_review is Not Actionable. |

---

## What the Audit Missed

### Finding 13: No Security Sandbox for Code Execution

| Dimension | Assessment |
|---|---|
| **Classification** | **Speculation (by omission)** |
| **Evidence** | `plugin_exact_exec.py:46-49` runs arbitrary model output as Python in a temp directory. `plugin_tests.py:26-29` runs model output with pytest. Model output is untrusted. |
| **Confidence** | 100% that sandbox is absent. 10% that a malicious output is generated during normal benchmarking (but 100% risk if the benchmark is used in untrusted settings). |
| **Impact** | **Critical** (in worst case) — Model output could contain `os.system("rm -rf /")`, `subprocess.run(["curl", ...])`, etc. Currently runs as the calling user with full filesystem access. |
| **Effort** | **1–4 hours** — Run code in a container/cgroup/pod with dropped capabilities, no-network, read-only root, tmpfs only |
| **Triage** | **New finding. Add to Phase 2.0 as Critical security issue.** |

---

## Summary: Recommended Fix Order

### Phase 2.0 Gates (Must Fix Before Router Work)

| Rank | Finding | Impact | Confidence | Effort | ROI Score | Go/No-Go Gate? |
|---|---|---|---|---|---|---|
| 1 | **test_gen evaluator mismatch** (F3) | High | 100% | <1hr | **46.7** | **Yes** — 10-min fix corrects 3 tasks |
| 2 | **Negation bug** (F1) | Critical | 100% | <1hr | **40.0** | **Yes** — corrupts 40/45 tasks |
| 3 | **Security sandbox** (F13) | Critical | 100% | 1-4hr | **~10** | **Yes** — safety gate |
| 4 | **Research rename** (F6) | Medium | 90% | <1hr | **10.8** | **Yes** — quick clarity fix |
| 5 | **Agent_execution rename** (F7) | Medium | 90% | <1hr | **~10** | **Recommended** — 30-min rename |

### Phase 2.0 Nice-to-Haves (If Time Permits)

| Rank | Finding | Impact | Confidence | Effort | ROI Score |
|---|---|---|---|---|---|
| 6 | **code_gen-02 evaluator** (F5) | Low | 80% | 1-4hr | 4.8 |
| 7 | **Token counting** (F10) | Low | 100% | <1hr | 4.0 |

### Phase 2.1 (Deferred)

| Rank | Finding | Impact | Confidence | Effort | ROI Score |
|---|---|---|---|---|---|
| 8 | **Refactor evaluator** (F4) | Low | 60% | 1-4hr | 1.6 |
| 9 | **Agent_execution executor** (F7 part 2) | Medium | 90% | 2-3hr | 1.8 |
| 10 | **Statistical expansion** (F11) | Medium | 85% | Multi-day | 0.5 |

### Explicitly Excluded from Phase 2

| Finding | Reason |
|---|---|
| **Rubric leakage** (F2) | Did not exist. Original audit was wrong. |
| **exact_execution output parsing** (F9) | Fallback works correctly for all current tasks |
| **debug-02 ↔ explain-03 overlap** (F8) | Trivial overlap, no impact on router decisions |
| **manual_review unused** (F12 subset) | Intentionally idle |
| **Refactor evaluator** (F4) | Debatable improvement, effort > benefit |

---

## Go / No-Go Decision for Phase 2

### Recommended: **GO WITH CONDITIONS**

Phase 2 (router logic) can begin after completing these **3 mandatory fixes**:

1. ✅ Fix negation bug (15 min)
2. ✅ Switch test_gen to test_execution (10 min)
3. ✅ Add security sandbox to code execution evaluators (2-3 hours)

And these **2 recommended fixes**:
4. ✅ Rename research → knowledge_recall (15 min)
5. ✅ Rename agent_execution → execution_planning OR add documentation clarifying the scope (30 min)

### Rationale

The negation bug and test_gen config error produce **demonstrably incorrect scores** — these must be fixed. The security sandbox is a **safety requirement** for running untrusted model output. The renames are quick wins that prevent the router from making misleading capability claims.

Everything else — refactor evaluators, statistical expansion, code_gen-02, token counting — can be done in parallel with Phase 2 router work. These are refinements, not blockers.

The benchmark is not perfect after these fixes, but it is **methodologically honest** — the scores will reflect real model capabilities (within known limitations) rather than being corrupted by bugs.
