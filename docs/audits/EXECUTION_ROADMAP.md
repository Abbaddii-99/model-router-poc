# Execution Roadmap

## Phase 0: Mandatory Before Phase 2 (Week 1)

Must complete before any router work begins.

| # | Task | Type | Effort | Dependencies |
|---|---|---|---|---|
| P0-1 | Fix negation bug in RubricEvaluator | Fix | 15 min | None |
| P0-2 | Switch test_gen tasks to test_execution | Migration | 10 min | pytest installed |
| P0-3 | Security sandbox for code exec evaluators | Security | 2-3 hr | None |
| P0-4 | Rename research → knowledge_recall | Rename | 15 min | None |
| **Gate** | All 16 validation tests pass | — | — | P0-1 through P0-4 |

**Freeze criteria**: `python3 benchmarks/run_tests.py` passes, benchmark run completes without error, scores are reproducible.

## Phase 1: Reliability (Week 2-3)

| # | Task | Type | Effort | Dependencies |
|---|---|---|---|---|
| P1-1 | Re-run benchmark with fixed evaluators | Run | 30 min | Phase 0 |
| P1-2 | Add confidence intervals to all scores | Feature | 1 hr | Phase 0 |
| P1-3 | Add task difficulty weights | Feature | 1 hr | Phase 0 |
| P1-4 | Switch agent_execution-03 to exact_execution | Migration | 30 min | Phase 0 |
| P1-5 | Switch code_gen-02 to test_execution | Migration | 30 min | Phase 0, pytest |
| P1-6 | Switch tool_usage-01 to regex_assert | Migration | 30 min | Phase 0 |
| P1-7 | Switch long_context-02 to regex_assert | Migration | 30 min | Phase 0 |
| P1-8 | Fix token counting in interface.py | Fix | 30 min | None |

**Gate**: Category scores stable across 3 repeated runs. CIs narrower than ±15pp.

## Phase 2: Accuracy (Week 4-6)

| # | Task | Type | Effort | Dependencies |
|---|---|---|---|---|
| P2-1 | Switch refactor tasks to diff_match | Migration | 1 hr | Phase 1 |
| P2-2 | Rename agent_execution → execution_planning | Rename | 30 min | Phase 0 |
| P2-3 | Add LLM-as-judge evaluator (parallel mode) | Feature | 2-3 days | Phase 1, LLM API key |
| P2-4 | Calibrate LLM judge against rubric_auto on 30 tasks | Analysis | 1 day | P2-3 |
| P2-5 | Transition 10-15 tasks to LLM judge | Migration | 1 day | P2-4 |
| P2-6 | Update validation tests for new evaluator configs | Test | 1 hr | P2-1 through P2-5 |

**Gate**: LLM judge shows >80% agreement with human evaluation on a held-out sample of 15 tasks.

## Phase 3: Scale (Week 7-10)

| # | Task | Type | Effort | Dependencies |
|---|---|---|---|---|
| P3-1 | Expand to 10+ tasks per category | Dataset | 2-3 days per 15 tasks | Phase 2 |
| P3-2 | Add security auditing category | Dataset | 1 day | P3-1 |
| P3-3 | Add API design category | Dataset | 1 day | P3-1 |
| P3-4 | Add multi-language code gen tasks | Dataset | 2 days | P3-1 |
| P3-5 | Create hidden evaluation set (15 tasks, unseen) | Dataset | 1 day | Phase 2 |
| P3-6 | Hybrid evaluation engine (exact + regex + judge) | Architecture | 3-5 days | P3-5 |
| P3-7 | Parallel model evaluation (multi-model run) | Performance | 2 days | P3-6 |
| P3-8 | Replace rubric_auto with LLM judge for remaining tasks | Migration | 1 day | P3-6 |

**Gate**: 100+ tasks across 18+ categories, hidden eval set for final validation, <1 hour for full benchmark run across 6 models.

## Total Timeline

```
Week 1:   Phase 0 — Mandatory fixes → Router work can begin
Week 2-3: Phase 1 — Reliability improvements
Week 4-6: Phase 2 — Accuracy improvements (parallel with router)
Week 7-10: Phase 3 — Scale (parallel with router)
```
