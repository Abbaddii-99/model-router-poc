# Evaluator Migration Plan

## Current Distribution

| Evaluator | Task Count | Tasks |
|---|---|---|
| `rubric_auto` | 40 | All except code_gen-01, code_gen-03, long_context-03, tool_usage-02, tool_usage-03 |
| `exact_execution` | 2 | code_gen-01, code_gen-03 |
| `regex_assert` | 2 | long_context-03, tool_usage-03 |
| `compile_check` | 1 | tool_usage-02 |
| `diff_match` | 0 | (unused) |
| `test_execution` | 0 | (unused) |
| `manual_review` | 0 | (unused) |

## Migration Decisions

For each of the 40 `rubric_auto` tasks, evaluate whether a better evaluator exists.

### P0: Must Migrate (Phase 2.0 Gate)

| Task | Current | Target | Rationale | Config Changes |
|---|---|---|---|---|
| `test_gen-01` | `rubric_auto` | `test_execution` | Has `reference_code`. Actual test execution >> keyword mention. | Change `"method"` only. Config already correct. |
| `test_gen-02` | `rubric_auto` | `test_execution` | Same as above. | Change `"method"` only. |
| `test_gen-03` | `rubric_auto` | `test_execution` | Same as above. | Change `"method"` only. |

### P1: Should Migrate (Phase 2.0 Recommended)

| Task | Current | Target | Rationale | Config Changes |
|---|---|---|---|---|
| `agent_execution-03` | `rubric_auto` | `exact_execution` | Prompt asks to write a Python script that prints 1-10 without loops. This is testable. Add 3 test cases and `function_name`. | Add `function_name: "main"` or script-based exec, add 3 test cases with expected output, change method. |
| `code_gen-02` | `rubric_auto` | `test_execution` | Has `function_name` and Python dependency. Add reference implementation as `reference_code`. | Add `reference_code` field, change method, add pytest dependency. |
| `tool_usage-01` | `rubric_auto` | `regex_assert` | Three rubric conditions check for specific git commands (`git bisect start`, `git bisect bad`, `git bisect run`). Can be verified via regex. | Remove rubric, add `patterns` array with 3 regex patterns matching each required command. |
| `long_context-02` | `rubric_auto` | `regex_assert` | Prompt asks to find specific vulnerabilities in code. Exact vulnerability names are known (SQL injection, command injection, hardcoded secret). Regex can verify. | Add patterns for expected vulnerability mentions, set `must_match_all: false`, `min_matches: 3`. |

### P2: Could Migrate (Phase 2.1)

| Task | Current | Target | Rationale | Config Changes |
|---|---|---|---|---|
| `refactor-01` | `rubric_auto` | `diff_match` | Has a canonical expected output. Similarity score better than keyword match. | Add `expected_output` with canonical refactored code. |
| `refactor-02` | `rubric_auto` | `diff_match` | Same as above. Variable rename has fewer valid alternatives. | Add `expected_output` with canonical renamed version. |
| `refactor-03` | `rubric_auto` | `diff_match` | Same as above. Multiple valid splittings, similarity tolerates variation. | Add `expected_output` with canonical split. |
| `agent_execution-01` | `rubric_auto` | `shell_exec` (new) | Prompt asks to create dirs/files and run scripts. Requires new evaluator that extracts shell commands and executes in sandbox. | New evaluator: write extracted commands to shell script, execute in temp dir, verify side effects. |
| `agent_execution-02` | `rubric_auto` | `shell_exec` (new) | Similar to -01 but with error recovery scenario. | Same as above. |

### P3: Stay on rubric_auto (No Better Alternative)

These tasks require open-ended text generation that cannot be evaluated by execution, diff matching, or regex alone. `rubric_auto` (with the negation bug fixed) is the best available option until an LLM-as-judge evaluator is built.

| Category | Tasks | Why |
|---|---|---|
| `arch_design` | 01, 02, 03 | Open-ended architecture design. Multiple valid approaches. No single expected output. |
| `code_review` | 01, 02, 03 | Open-ended code review. Multiple valid findings. Expert judgment required. |
| `debug` | 01, 02 | Open-ended bug identification. Explanations vary. (debug-03 already fixed by negation bug removal) |
| `decision_making` | 01, 02, 03 | Open-ended trade-off analysis. Multiple valid decisions. |
| `doc_gen` | 01, 02, 03 | Documentation quality is subjective. Multiple valid formats. |
| `evaluation` | 01, 02, 03 | Open-ended evaluation. Quality depends on depth of analysis. |
| `explain` | 01, 02, 03 | Explanations can be structured differently. Content correctness matters more than format. |
| `long_context-01` | 01 | Summarization quality assessment. Multiple valid summaries. |
| `plan` | 01, 02, 03 | Planning quality depends on completeness, not specific phrasing. |
| `research` (→ `knowledge_recall`) | 01, 02, 03 | Knowledge recall. Rubric_auto keyword checking is adequate for factual verification. |

## Migration Execution Order

```
Phase 2.0 (Must Do):
  1. test_gen-01 → test_execution  (<1 min, 3 files)
  2. test_gen-02 → test_execution
  3. test_gen-03 → test_execution
  4. Fix negation bug in plugin_rubric.py  (15 min)

Phase 2.0 (Recommended):
  5. agent_execution-03 → exact_execution  (30 min)
  6. code_gen-02 → test_execution  (30 min)
  7. tool_usage-01 → regex_assert  (30 min)
  8. long_context-02 → regex_assert  (30 min)

Phase 2.1:
  9. refactor-01/02/03 → diff_match  (1 hour)
  10. agent_execution-01/02 → shell_exec  (future)

Never:
  arch_design, code_review, debug, decision_making, doc_gen,
  evaluation, explain, long_context-01, plan, research → stay on rubric_auto
```

## Estimated Score Impact of Migration

| Task | Current Evaluator | Score (current run) | After Migration | Expected Change |
|---|---|---|---|---|
| test_gen-01 | rubric_auto | 58.3 (cat avg) | test_execution | Will increase if tests actually pass, decrease if they don't |
| test_gen-02 | rubric_auto | same | test_execution | Same — actual test execution |
| test_gen-03 | rubric_auto | same | test_execution | Same |
| code_gen-02 | rubric_auto | 30 | test_execution | Expected ~80-100 if reference implementation is correct |
| agent_execution-03 | rubric_auto | 0 | exact_execution | Expected ~50-100 depending on model ability to generate single-expression output |
| tool_usage-01 | rubric_auto | — | regex_assert | Similar range, different scoring distribution |
| long_context-02 | rubric_auto | — | regex_assert | Binary per-pattern matching instead of partial keyword |

All existing benchmark results will be **invalidated** by evaluator migrations. Must re-run after migration.
