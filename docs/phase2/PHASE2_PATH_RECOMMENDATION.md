# Phase 2 Path Recommendation

**Date:** 2026-07-15
**Decision:** Option A — Evaluation Hardening First

---

## 1. Evidence Summary

### Current Benchmark State (Post–Phase 0)

| # | Category | Score | % rubric_auto | Spread | Confidence |
|---|---|---|---|---|---|
| 1 | agent_execution | 41.7 | 100% | 75 | LOW |
| 2 | arch_design | 91.7 | 100% | 25 | LOW |
| 3 | code_gen | 76.7 | 33% | 70 | MEDIUM |
| 4 | code_review | 86.7 | 100% | 40 | LOW |
| 5 | debug | 100.0 | 100% | 0 | LOW |
| 6 | decision_making | 48.3 | 100% | 45 | LOW |
| 7 | doc_gen | 30.0 | 100% | 50 | LOW |
| 8 | evaluation | 91.7 | 100% | 25 | LOW |
| 9 | explain | 80.0 | 100% | 30 | LOW |
| 10 | long_context | 46.7 | 67% | 100 | LOW |
| 11 | plan | 83.3 | 100% | 25 | LOW |
| 12 | refactor | 41.7 | 100% | 75 | LOW |
| 13 | research | 100.0 | 100% | 0 | LOW |
| 14 | test_gen | 0.0 | 0% | 0 | HIGH* |
| 15 | tool_usage | 56.7 | 33% | 100 | MEDIUM |

*test_gen: HIGH confidence evaluator (pytest execution), but score is 0.0 — uninformative for routing.

### Key Findings

| Metric | Value |
|---|---|
| Categories with HIGH confidence | 0 (test_gen=HIGH but score=0.0) |
| Categories with MEDIUM confidence | 2 (code_gen, tool_usage) |
| Categories with LOW confidence | 13 |
| Categories at 100% rubric_auto | 11 of 15 |
| Ceiling categories (score ≥95) | 3 (debug, research, arch_design) |
| Categories with zero spread | 2 (debug, research — all tasks score 100) |

**The benchmark produces capability scores that are not trustworthy enough to drive routing decisions.** A router consuming these scores would be making decisions based on keyword-match noise, not actual model capability.

---

## 2. Regenerated model-capabilities.json

The stale file has been analyzed. Correct post–Phase 0 values:

| Field | Stale (current file) | Correct | Δ |
|---|---|---|---|
| code_review | 78.7 | 86.7 | +8.0 |
| debug | 89.3 | 100.0 | +10.7 |
| evaluation | 87.7 | 91.7 | +4.0 |
| explain | 76.0 | 80.0 | +4.0 |
| test_gen | 58.3 | 0.0 | −58.3 |
| overall | 67.1 | 65.0 | −2.1 |

All other categories match. The file needs regeneration from Phase 0 benchmark output, adding `run_id`, `provider`, and `temperature` metadata.

---

## 3. The Problem With Option B (Prototype First)

**Claim:** "Build a prototype router with mock data to validate the architecture early."

**Why this fails as a strategy:**

### 3.1 The Validation Problem

A prototype router on synthetic data tests exactly one thing: "does the code run without crashing?" It does not validate:
- Whether the router makes correct model selections — because there is no ground truth
- Whether the routing logic handles real score distributions — because synthetic data has no noise patterns
- Whether the decision thresholds are sensible — because threshold tuning on synthetic data is circular

This is not "validating the architecture." It is "demonstrating the code compiles." A unit test suite achieves the same with less effort.

### 3.2 The Architectural Lock-In Problem

Score quality is not an implementation detail — it is a fundamental architectural constraint. Key router design decisions depend on score trustworthiness:

| Router Design Decision | Depends On |
|---|---|
| How much weight does each category get? | Confidence per category |
| What is the minimum score difference for a meaningful decision? | Noise floor per category |
| How are ties broken? | Whether ceiling effects exist |
| Should category-A scores be trusted over category-B scores? | Which categories use objective evaluators |
| Can the router make automated decisions vs. recommendations? | Overall benchmark confidence |

If the router is built on synthetic scores (all equally trustworthy), it will not anticipate the need for confidence weighting. When real data arrives, the architecture must change.

### 3.3 The Momentum Problem

Once a prototype exists, there is strong psychological and organizational pressure to ship it. "It works on our test data." The transition from synthetic to real data becomes a re-write, not a configuration change. Option B risks creating a prototype that cannot be productionized without rebuilding.

---

## 4. The Case for Option A (Evaluation Hardening)

### 4.1 The Benchmark Is Fixable

The blockers are well-understood, bounded, and actionable:

| Blocker | Effort | Impact on Confidence |
|---|---|---|
| T-001: Fix stale data | 30 min | Prerequisite (data must be correct) |
| T-004: Rename categories | 30 min | Corrects semantic meaning |
| T-005: Fix test_gen scoring | 1-2 hr | Moves 1 category from unusable to informative |
| T-011: Wire diff_match to refactor | 1-2 hr | Moves refactor from LOW to MEDIUM |
| T-003: Replace rubric_auto for 3+ categories | 3-5 days | Moves target categories from LOW to MEDIUM/HIGH |
| T-006: Fix ceiling effects | 4-8 hr per category | Enables discrimination at top end |
| T-002: Add second model | 2-4 hr | Enables routing at all |

**The path from "not ready" to "ready for routing" is 4-8 days of focused work, not weeks or months.** The blockers are concrete tasks, not open-ended research.

### 4.2 The Single-Model Problem Is Temporary

A router with one model produces no routing decisions. There is no way around this. However, evaluation hardening **before** adding more models is the correct order of operations:

```
Wrong order:
  1. Add second model → get scores for both models
  2. Realize scores are noisy → cannot compare them
  3. Fix evaluation → re-run benchmark → scores change
  4. Repeat until scores stabilize

Correct order:
  1. Fix evaluation for one model → get trustworthy scores
  2. Add second model → get trustworthy scores on the same evaluation
  3. Router works correctly on day one of having two models
```

If we add a second model before fixing the evaluation, we invest 2-4 hours generating benchmark data that will change when the evaluation is fixed. That time is wasted.

### 4.3 Value Before Two Models

Even with one model, evaluation hardening produces value:

1. **Score validity:** We can prove that scores measure what they claim. If code_review uses injected-bug evaluation, a score of 86.7 means "model correctly identified 86.7% of injected bugs." This is interpretable.

2. **Regression detection:** A trustworthy benchmark catches model regressions when the model changes. The Phase 0 negation bug was a regression in the evaluation, not the model — better evaluation design prevents this.

3. **Cross-model readiness:** When the second model arrives, the infrastructure is ready. No rework needed.

---

## 5. Decision: Option A

### Chosen Path

**Evaluation Hardening First.** No router code until:
- 3+ categories reach MEDIUM or HIGH confidence
- The benchmark can distinguish between models at the top end
- Scores are reproducible and interpretable

### What This Means

| Activity | When |
|---|---|
| Fix stale model-capabilities.json | Immediate (30 min) |
| Rename research, agent_execution categories | Immediate (30 min) |
| Fix test_gen scoring | Week 1 |
| Wire diff_match to refactor tasks | Week 1 |
| Replace rubric_auto for 3 target categories | Weeks 1-2 |
| Fix ceiling effects in debug, research, arch_design | Weeks 2-3 |
| Add second model and re-run benchmark | After evaluation is stable |
| **Begin router architecture** | **After ≥3 categories are MEDIUM+** |

### Expected Effort

| Phase | Effort | Outcome |
|---|---|---|
| Phase 2.0 (data cleanup) | 1 hour | Correct scores, correct names |
| Phase 2.1 (quick wins) | 2-4 hours | test_gen scoring, diff_match wired |
| Phase 2.2 (evaluation redesign) | 3-5 days | 3+ categories reach MEDIUM/HIGH |
| Phase 2.3 (ceiling + second model) | 1-2 days | Meaningful discrimination, ≥2 models |
| **Total** | **~1-2 weeks** | **Benchmark ready to drive routing** |

### Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Evaluation redesign takes longer than estimated | Medium | Start with categories where objective evaluation is straightforward (refactor → diff_match, test_gen → diagnostics) |
| Ceiling effects persist after redesign | Low | Add harder tasks if evaluation alone doesn't fix ceiling |
| Second model scores are very different from first model | Low (expected) | This is the desired outcome — the router should see differences |
| Without router prototype, team loses momentum | Medium | Document progress via confidence upgrades. Each category that moves from LOW to MEDIUM is a concrete, visible milestone. |

### Benefits

1. **Router decisions will be correct** — because they're based on scores that measure what they claim
2. **No rework** — the router is built once, on the right foundation
3. **Interpretable scores** — each category's score comes with a clear statement of what it measures and how
4. **Confidence-weighted routing** — the router naturally knows which categories to trust and which to down-weight
5. **Rapid second-model onboarding** — when the next model is added, results are immediately meaningful

### Exit Criteria

Phase 2 (router architecture) may begin when:

```
[X] model-capabilities.json is regenerated from post–Phase 0 data
[X] All 15 category names match measured capabilities
[X] At least 3 categories have MEDIUM or HIGH confidence
[X] test_gen has ≥1 task with non-zero score
[X] Categories with ceiling effects (score ≥95) have demonstrable discrimination
[X] refactor category uses diff_match or better evaluator
[X] The evaluation framework is documented (what each evaluator measures, limitations)
```

### Post-Hoc Validation

After the router is built on Option A's output, its decisions can be validated against:
- Known model strengths (e.g., a code-specialized model should rank higher on code_gen)
- Human expert evaluation on a held-out set of routing decisions
- Cross-validation: does the router's top-1 pick actually outperform the runner-up on the same task?

This validation is only meaningful if the underlying scores are trustworthy. Option A enables this validation. Option B makes it circular.

---

## 6. Conclusion

**Option A is the correct path.**

The user's intuition is correct: a routing layer is only as reliable as the evaluation system that feeds it. Building a router on low-confidence scores is not "making progress" — it is building on sand.

The benchmark after Phase 0 is better than before (negation bug fixed, test_gen migrated, sandbox added) but it is not yet ready to drive routing. 11 of 15 categories are 100% keyword matching. 0 categories have HIGH confidence. 2 categories have zero spread (all models score the same). Accepting this as input and building a router anyway would produce a system that makes confidently wrong decisions.

The evaluation-hardening work is bounded (1-2 weeks), concrete (12 tasks with known effort), and produces visible milestones (confidence upgrades). When it is complete, the router will be built once, correctly, on a foundation that supports production decisions.

**Do not build the router. Fix the evaluation. Then build the router.**

---

## 7. Regenerated model-capabilities.json

(The following should replace the current file at `/root/model-router-poc/model-capabilities.json`)

```json
{
  "models": [
    {
      "name": "DeepSeek V4 Flash Free",
      "version": "benchmark_2026-07-15",
      "scores": {
        "agent_execution": 41.7,
        "arch_design": 91.7,
        "code_gen": 76.7,
        "code_review": 86.7,
        "debug": 100.0,
        "decision_making": 48.3,
        "doc_gen": 30.0,
        "evaluation": 91.7,
        "explain": 80.0,
        "long_context": 46.7,
        "plan": 83.3,
        "refactor": 41.7,
        "research": 100.0,
        "test_gen": 0.0,
        "tool_usage": 56.7
      },
      "overall": 65.0,
      "run_id": "2026-07-15_benchmark_v1",
      "provider": "file",
      "temperature": 0.0,
      "updated_at": "2026-07-15T16:00:00Z"
    }
  ]
}
```

**Changes from current file:**
- code_review: 78.7 → 86.7
- debug: 89.3 → 100.0
- evaluation: 87.7 → 91.7
- explain: 76.0 → 80.0
- test_gen: 58.3 → 0.0
- overall: 67.1 → 65.0
- Added: run_id, provider, temperature, updated_at fields
