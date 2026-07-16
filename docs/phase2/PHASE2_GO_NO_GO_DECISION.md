# Phase 2 Go/No-Go Decision

**Date:** 2026-07-15
**Based on:** `PHASE2_READINESS_AUDIT.md`, `ROUTER_INPUT_VALIDATION.md`, `PHASE0_COMPLETION_REPORT.md`

---

## Decision

# NO GO

Phase 2 (router architecture implementation) **MUST NOT** begin in production-capable form.

---

## Decision Rationale

### Fatal Blockers

| # | Blocker | Severity | Detail |
|---|---|---|---|
| 1 | model-capabilities.json is stale | FATAL | 5 of 15 category scores are incorrect. Any router reading this file will compute wrong decisions. |
| 2 | Single model with capability data | FATAL | A router routes **between** models. With one model, no routing decision is possible. 6 models are registered; 5 have no benchmark data. |
| 3 | 82% of tasks use keyword matching | CRITICAL | The scores that drive routing decisions are fundamentally unreliable. 0 of 15 categories have HIGH confidence. |

### Critical Limitations

| # | Limitation | Impact |
|---|---|---|
| 4 | Category name mismatch (research, agent_execution) | Router assigns wrong meaning to scores |
| 5 | No cross-provider calibration | Scores from different providers are not comparable |
| 6 | No non-determinism handling | Single-run scores have unknown reliability |
| 7 | Ceiling effects in 6 categories | Router cannot distinguish model quality at top end |
| 8 | test_gen scores at 0.0 | Uninformative for routing — model + evaluator mismatch, not capability absence |

### What Would Need to Change for a GO

| Condition | Current | Required | Effort |
|---|---|---|---|
| model-capabilities.json updated | Stale in 5 categories | All 15 categories match latest run | 30 min |
| ≥2 models with benchmark data | 1 model | ≥2 models | 2-4 hours per model |
| ≥3 categories with HIGH confidence | 0 categories | ≥3 categories | Variable (redesign evaluators) |
| Category names match measured capability | 2 mismatches | 0 mismatches | 30 min (rename) |
| test_gen with non-zero scores | 0.0 across all 3 | ≥1 passing task | 1-2 hours (diagnose test failure) |

---

## Alternative Decisions Considered

### GO WITH LIMITATIONS — REJECTED

Reasoning: "GO WITH LIMITATIONS" would mean implementing router logic but flagging it as experimental/untrustworthy. This is rejected because:

1. The router's output would still be consumed by other code. A "limitations" label does not prevent misuse.
2. With 1 model and stale data, the router produces **exactly one output** regardless of input — this is not routing, it's a pass-through.
3. Building router logic on fundamentally unreliable input metrics creates debt: the router would need to be re-architected when better metrics arrive.

### GO (prototype only, not production) — CONDITIONALLY ACCEPTABLE

A prototype-only Phase 2 could proceed under these conditions:
1. Router logic is implemented with **synthetic/mock data**, not model-capabilities.json.
2. The prototype is explicitly labeled "NOT FOR PRODUCTION USE" at every entry point.
3. No production deployment infrastructure is created.
4. The prototype exists solely to validate the routing algorithm's structure (classify task → pick model → dispatch).

**Recommendation:** If the goal is to demonstrate the router architecture pattern, allow a prototype with mock data and document all caveats. If the goal is a production-capable router, enforce NO GO.

---

## Recommended Path Forward

### Immediate (Phase 2 Preparation — ~1 week)

1. **Update model-capabilities.json** with Phase 0 results (30 min).
2. **Add a second model** — generate responses and run benchmark (2-4 hours).
3. **Diagnose test_gen failures** — fix evaluator integration so at least 1 task scores non-zero (1-2 hours).
4. **Rename research → knowledge_recall** and **agent_execution → execution_planning** (30 min).

### Short-term (Phase 2 Prerequisites — ~2 weeks)

5. **Add cross-model normalization** — ensure comparable evaluation conditions.
6. **Replace rubric_auto for 3+ categories** with objective evaluators.
7. **Add multi-run confidence intervals** to scores.
8. **Verify model-capabilities.json passes ROUTER_INPUT_VALIDATION.md checks.**

### Phase 2 Start Gate

Phase 2 MAY begin when:

```
[X] model-capabilities.json is post-Phase-0 and accurate
[X] At least 2 models have benchmark data
[X] At least 3 categories have HIGH confidence ratings
[X] All category names match measured capabilities
[X] ROUTER_INPUT_VALIDATION.md passes validation score ≥ 6/10
```

---

## Sign-off

| Role | Decision | Date |
|---|---|---|
| Audit | NO GO | 2026-07-15 |
| Condition | Prototype with mock data is acceptable if production safeguards are documented | — |

**Next action:** Re-audit after model-capabilities.json is updated and a second model is benchmarked.
