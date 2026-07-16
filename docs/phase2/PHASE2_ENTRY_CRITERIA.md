# Phase 2 Entry Criteria

**Date:** 2026-07-15
**Based on:** `PHASE2_BLOCKERS_RESOLUTION_PLAN.md`, `PHASE2_READINESS_AUDIT.md`, `ROUTER_INPUT_VALIDATION.md`, `PHASE2_GO_NO_GO_DECISION.md`

---

## 1. Minimum Benchmark Credibility Target

What is the smallest amount of benchmark improvement needed before a router's output is **not worse than random**?

### Threshold: "Better than Random"

A router's decisions are "better than random" when:

```
P(correct_route | router) > P(correct_route | random)
```

For this to hold, the benchmark input must satisfy three conditions:

| # | Condition | Why | Current Status |
|---|---|---|---|
| 1 | Scores are factually correct | Router cannot learn from wrong data | ❌ 5/15 categories wrong |
| 2 | ≥2 models have scores | Random choice between 1 model is always correct | ❌ 1 model |
| 3 | Category names match measured capability | Router selects for the right skill | ❌ 2 mismatches |

### Minimum Credibility Gate

```
[X] T-001: model-capabilities.json has correct scores
[X] T-002: ≥2 models with benchmark data
[X] T-004: Category names match measured capabilities
```

**Estimated time:** 3-5 hours (T-001: 30 min, T-002: 2-4 hr, T-004: 30 min)

At this gate, the router's output is "better than random" because:
- Scores are factually correct for the chosen evaluators
- The router can make a non-trivial choice between ≥2 models
- The choice is semantically correct (research → knowledge_recall, etc.)

The router's output is **still noisy** due to keyword matching (T-003 is not resolved), but it is directionally correct for categories where keyword matching is a reasonable proxy (arch_design, explain, plan).

### Limitations Acknowledged at Minimum Gate

| Limitation | Impact | Acceptable for prototype? |
|---|---|---|
| Keyword matching inflates scores | Router overestimates capability for keyword-dense models | Yes, if documented |
| Ceiling effects | Router cannot discriminate at top end | Yes, falls back to tiebreaker |
| No confidence intervals | Single-run scores may be noisy | Yes, for prototype |
| test_gen = 0.0 | One category is uninformative | Yes, router can skip this category or weight it 0 |

---

## 2. NO GO → GO WITH LIMITATIONS

### Current State

```
NO GO
Based on: 3 fatals (stale data, 1 model, 82% keyword matching)
```

### What Changes

The NO GO exists because of 3 fatal blockers. If we resolve:

| Blockers to Resolve | Tier | Effort |
|---|---|---|
| T-001: Stale model-capabilities.json | Critical | 30 min |
| T-002: Single model | Critical | 2-4 hr |
| T-004: Category name mismatches | Important | 30 min |

And accept (document rather than fix):

| Blockers to Accept as Limitations | Reason |
|---|---|
| B-003: 82% keyword matching | Scores are noisy but directionally correct for many categories. Document as known limitation. |
| B-005: test_gen = 0.0 | Informative — model cannot write passing tests. Router excludes this category. |
| B-006: Ceiling effects | Router uses tiebreakers for top-tier decisions. Document limited discriminability. |
| B-007: No cross-provider calibration | Only file provider is used in benchmark. Both models use the same provider, so scores are comparable. |
| B-008: No non-determinism handling | File provider is deterministic. Real APIs aren't used yet. |

Then the decision becomes **GO WITH LIMITATIONS**.

### GO WITH LIMITATIONS Contract

If this decision is taken, the following MUST be true:

```
1. model-capabilities.json is verified correct for all 15 categories
2. ≥2 models have benchmark data with comparable evaluation conditions
3. Category names match what they measure (no misleading names)
4. Every router output includes a confidence/provenance annotation
5. The router's documentation explicitly lists known score limitations:
   - Keyword matching inflates scores for verbose models
   - Ceiling effects in categories ≥90
   - test_gen score may not reflect true test-writing ability
   - Scores are single-run, no confidence intervals
6. A re-audit is scheduled after T-003 (keyword matching reduction)
```

### Effort to Move to GO WITH LIMITATIONS

**3-5 hours.** All critical fixes + documentation.

Compare to FULL GO which requires T-003 (3-5 days), T-006 (4-8 hr per category), and T-005 (1-2 hr).

### Recommendation

**GO WITH LIMITATIONS is the correct intermediate decision** IF:
- The router's output is used for recommendation, not automated action
- Every routing decision includes a confidence score
- Consumer code is designed to handle uncertain recommendations
- A re-audit date is set for when T-003 is complete

**GO WITH LIMITATIONS is NOT appropriate** IF:
- The router's output directly controls production deployments
- No human reviews router recommendations before action
- Consumer code treats router output as ground truth

---

## 3. Prototype Router Evaluation

Can a prototype router be built before the benchmark is trustworthy?

### Option 1: Synthetic Capability Data

**What:** Generate artificial `model-capabilities.json` with plausible but invented scores for 2+ models.

**How:**
```python
synthetic = {
    "model-A": {"code_gen": 85, "debug": 70, "explain": 90, ...},
    "model-B": {"code_gen": 60, "debug": 95, "explain": 75, ...}
}
```

**Advantages:**
- Immediate — no benchmark work needed
- Controlled — test specific routing scenarios (winner per category, ties, ceilings)
- Fast iteration — change scores, re-run router, observe behavior

**Disadvantages:**
- No validation against reality — router might work on synthetic data but fail on real scores
- Synthetic scores may have unrealistic distributions (no noise, no correlation patterns)
- Creates illusion of progress without fixing the benchmark

**Verdict: APPROVED for isolated router logic validation only.** Do not use synthetic data to calibrate router thresholds or weights.

### Option 2: Manually Curated Capability Scores

**What:** Expert assigns scores based on known model characteristics (model size, training data, benchmark leaderboards).

**How:** Use public benchmark data (MMLU, HumanEval, SWE-bench) as proxies. Map external scores to internal categories.

**Advantages:**
- More realistic than synthetic
- Based on real model behavior
- Can verify router decisions against known model strengths

**Disadvantages:**
- External benchmarks measure different capabilities — mapping is lossy
- Subject to curator bias
- One-time effort — hard to update when models change

**Verdict: APPROVED as interim input for prototype phase.** Useful for validating that router decisions align with established knowledge, but do not ship to production.

### Option 3: Benchmark Data with Confidence Weighting

**What:** Use actual benchmark data but weight each category by its confidence rating (LOW/MEDIUM/HIGH). Categories with LOW confidence contribute less to routing decisions.

**How:**
```python
weights = {
    "agent_execution": 0.3,  # LOW confidence
    "arch_design": 0.7,      # MEDIUM confidence
    "code_gen": 0.7,         # MEDIUM confidence
    ...
}
final_score = sum(score * weight for score, weight in zip(scores, weights))
```

**Advantages:**
- Uses real data
- Honest about uncertainty
- Router degrades gracefully as confidence decreases
- Weight system forces explicit documentation of category trustworthiness

**Disadvantages:**
- Requires T-001 and T-002 to be complete first
- Weight selection is subjective
- LOW confidence categories may contribute noise even with low weight

**Verdict: APPROVED as the best option for a production-like prototype.** Requires completing the minimum credibility gate first (3-5 hours of benchmark work).

### Comparison

| Dimension | Synthetic | Curated | Benchmark + Weighting |
|---|---|---|---|
| Time to first router output | 0 hours | 1-2 hours | 3-5 hours |
| Realism | Low | Medium | High |
| Validates routing logic | Yes | Yes | Yes |
| Validates data pipeline | No | Partially | Yes |
| Can ship to production | No | No | Not without T-003 |
| Effort to transition to production | Full rewrite | Partial rewrite | Gradual (increase weights) |

**Recommendation:** Use Benchmark + Weighting as the primary data source. Supplement with Synthetic for edge-case testing (missing categories, all-equal scores, etc.).

---

## 4. Path Recommendation

Three strategic paths to Phase 2:

### Path A: Benchmark-First

```
Phase 2.0 fixes (T-001, T-002, T-004)  →  Phase 2.1 fixes (T-003, T-005, T-006)
  →  Benchmark credible  →  Build router  →  Validate  →  Ship
```

**Timeline:** 2-4 weeks to reach "router starts being built"

**Pros:**
- Router built on solid foundation
- No rework risk
- Clean architecture decisions

**Cons:**
- No visible progress on router for weeks
- Risk of over-engineering benchmark (diminishing returns)
- Unclear when "benchmark is good enough" — could extend indefinitely

### Path B: Prototype-Router-First

```
Build router with synthetic data  →  Validate architecture
  →  Start benchmark fixes  →  Plug in real data  →  Ship
```

**Timeline:** 1-2 days to first prototype, 2-4 weeks to production

**Pros:**
- Immediate visible progress
- Router architecture validated early
- Synthetic data exposes edge cases before real data

**Cons:**
- Router may need redesign when real data behaves differently
- Synthetic data may hide fundamental assumptions
- Team may resist replacing synthetic data with real data ("it works already")

### Path C: Hybrid (Recommended)

```
Parallel tracks:
  Track 1: Build router prototype with synthetic data
  Track 2: Apply critical benchmark fixes (T-001, T-002, T-004)
  
  When Track 2 completes:
    Switch prototype to benchmark+confidence data
    
  Continue Track 1: Polish router architecture
  Continue Track 2: Apply important fixes (T-003, T-005, T-006)
```

**Timeline:** 
- Day 1: Synthetic prototype + start benchmark fixes
- Day 2-3: Benchmark fixes complete, switch to real data
- Week 1-2: Router architecture validated on real data
- Week 3-4: Important fixes applied, production-ready

**Pros:**
- Fastest path to validated router on real data
- No idle time — both tracks run in parallel
- Natural transition from synthetic → real data
- Benchmark fixes have clear deadline (when prototype switches over)
- Synthetic prototype exposes data shape requirements early (informs T-002, T-003)

**Cons:**
- Requires coordinated parallel work
- Risk of prototype assumptions diverging from real data (mitigated by early switch, day 2-3)

### Recommendation: Path C (Hybrid)

**Technical justification:**

1. **Time-to-validated-output is minimized.** The hybrid path produces a working router prototype on day 1 (synthetic) and validates it on real data by day 3 (benchmark fixes complete). Path A produces nothing for 2-4 weeks. Path B validates on synthetic data which may be misleading.

2. **Critical fixes are fast.** T-001 (30 min), T-004 (30 min), and T-002 (2-4 hr) are quick wins. They do not block router prototype work because the prototype starts with synthetic data. There is no resource contention.

3. **The synthetic→real transition is low-risk.** The router's architecture is: classify task → score each model on capability → select highest. This is independent of whether scores come from synthetic or real data. The transition is a data swap, not a redesign.

4. **Hard deadline prevents benchmark drift.** Benchmark improvements often lack clear stopping criteria ("just one more fix"). By setting a hard switch date (day 3), the hybrid path enforces pragmatic completion of critical fixes while deferring nice-to-haves.

5. **Risk distribution.** If benchmark work stalls, the synthetic prototype still exists. If router architecture needs redesign, benchmark work continues uninterrupted. The paths are decoupled.

### Gate Diagram

```
Day 0                              Day 3                              Week 3-4
│                                  │                                  │
├─ Track 1 (Router) ───────────────┼─────────────────────────────────┤
│  Build prototype  │  Validate on │  Polish architecture            │
│  with synthetic   │  real data   │  Add confidence weighting       │
│                   │              │  Add category-specific routing  │
▼                   ▼              ▼                                  ▼
Synthetic data ──► Benchmark data ──► Production data (post T-003)
                   (T-001, T-002,    (T-003, T-005, T-006,
                    T-004 done)       T-007, T-008 done)
                   GO WITH          FULL GO
                   LIMITATIONS

├─ Track 2 (Benchmark) ──────────────────────────────────────────────┤
│  T-001   │  T-002   │  T-003 (benchmark evaluator improvements)    │
│  T-004   │  T-005   │  T-006 (harder tasks, ceiling fixes)        │
│          │          │  T-007 (cross-provider calibration)          │
```

---

## 5. Summary Decision

| Question | Answer | Detail |
|---|---|---|
| Minimum credibility target | T-001 + T-002 + T-004 | 3-5 hours, "better than random" |
| NO GO → GO WITH LIMITATIONS | Yes, if T-001, T-002, T-004 done and limitations documented | 3-5 hours of work, then router is safe for recommended use |
| Prototype with synthetic data | Yes, for logic validation only | Do not calibrate thresholds on synthetic data |
| Prototype with curated scores | Yes, as interim input | Use public benchmarks as proxies |
| Prototype with benchmark + weighting | Yes, best option | Requires minimum credibility gate first |
| Recommended path | C (Hybrid) | Parallel router prototype + benchmark fixes |

### Final Recommendation

**Adopt Path C (Hybrid). Execute in this order:**

1. **Day 1 morning:** Build router prototype with synthetic data. Validate the core loop: classify → score → select. Test edge cases (ties, missing categories, all-equal scores). **Do not** calibrate thresholds or weights on synthetic data.

2. **Day 1-2:** Apply T-001 (fix stale data, 30 min), T-004 (rename categories, 30 min). Apply T-002 (add second model, 2-4 hr).

3. **Day 3:** Switch router prototype from synthetic to real benchmark data. Add confidence weighting (LOW=0.3, MEDIUM=0.7, HIGH=1.0). Validate that routing decisions are non-trivial (different models selected for different tasks).

4. **Day 3-5:** Apply T-005 (fix test_gen scoring, 1-2 hr). Begin T-003 (reduce keyword matching, 3-5 days).

5. **Week 2:** Re-audit. If benchmark input passes minimum credibility gate, transition router from GO WITH LIMITATIONS to FULL GO. Begin production integration planning.

This path produces a working, validated router prototype on real data within 3 days while building toward production-grade scoring quality on a parallel track. No path produces a better result faster.
