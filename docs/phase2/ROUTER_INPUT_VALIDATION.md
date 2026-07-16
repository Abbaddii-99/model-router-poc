# Router Input Validation — model-capabilities.json Trustworthiness

**Date:** 2026-07-15
**File audited:** `/root/model-router-poc/model-capabilities.json`

---

## Current State

```json
{
  "name": "DeepSeek V4 Flash Free",
  "version": "benchmark_2026-07-15",
  "scores": {
    "agent_execution": 41.7,
    "arch_design": 91.7,
    "code_gen": 76.7,
    "code_review": 78.7,
    "debug": 89.3,
    "decision_making": 48.3,
    "doc_gen": 30.0,
    "evaluation": 87.7,
    "explain": 76.0,
    "long_context": 46.7,
    "plan": 83.3,
    "refactor": 41.7,
    "research": 100.0,
    "test_gen": 58.3,
    "tool_usage": 56.7
  },
  "overall": 67.1
}
```

## Data Freshness: STALE

The file has NOT been updated after Phase 0 remediation. Comparison against the Phase 0 benchmark run:

| Field | model-capabilities.json | Actual Phase 0 Result | Match? |
|---|---|---|---|
| debug | 89.3 | 100.0 | **NO** — off by +10.7 |
| code_review | 78.7 | 86.7 | **NO** — off by +8.0 |
| evaluation | 87.7 | 91.7 | **NO** — off by +4.0 |
| explain | 76.0 | 80.0 | **NO** — off by +4.0 |
| test_gen | 58.3 | 0.0 | **NO** — off by -58.3 |
| overall | 67.1 | 65.0 | **NO** — off by -2.1 |

10 of 15 categories match (those unaffected by Phase 0 fixes). 5 of 15 categories are **confidently wrong**.

## Structural Issues

### Issue 1: Single Model

```json
"models": [
  {
    "name": "DeepSeek V4 Flash Free",
    ...
  }
]
```

A router routes **between** models. With one model entry, no routing decision is possible. The `models/models.json` file registers 6 models, but none appear here.

### Issue 2: No Metadata for Cross-Provider Normalization

Each score lacks:
- Provider used (file, OpenAI, OpenRouter, Ollama)
- Temperature setting
- Max tokens
- Number of runs averaged over
- Confidence interval or standard deviation
- Timestamp per score (file has one global `updated_at`)

Without this, scores from different providers or runs cannot be reliably compared.

### Issue 3: No Score Provenance

The file does not link back to the benchmark run that produced the scores. There is no:
- Run ID matching `benchmarks/output/results/`
- Task-level breakdown reference
- Evaluator version or hash
- Dataset version or hash

A future rebuild of the benchmark would overwrite this file without traceability.

### Issue 4: Score Granularity

Scores are stored as rounded floats (one decimal). The underlying task scores are integers (0-100). Category averages hide:
- Per-task variance (a category with scores 0, 50, 100 averages to 50 — same as 50, 50, 50)
- Pass/fail information
- Per-task evaluator used

A router making granular decisions needs per-task data, not category-level aggregates.

## Validation Checklist

| Check | Status | Detail |
|---|---|---|
| Schema valid | ✅ | JSON is well-formed with required fields |
| All 15 categories present | ✅ | Yes |
| Scores in valid range (0-100) | ✅ | All scores are 0-100 |
| Data is fresh (post-Phase 0) | ❌ | 5 of 15 categories are stale |
| Multiple models present | ❌ | Only 1 model |
| Provider metadata present | ❌ | No provider info per score |
| Confidence intervals present | ❌ | Single-point estimates only |
| Linking run ID present | ❌ | No link to benchmark output |
| Per-task scores available | ❌ | Category aggregates only |
| Evaluator version tracked | ❌ | No evaluator identity |

**Validation score: 1/10 checks pass.**

## Verdict: NOT TRUSTWORTHY

`model-capabilities.json` in its current state **MUST NOT** be used as routing input. The data is stale, structurally incomplete, and insufficient for routing decisions.

## Minimum Required Work Before Routing Can Use This File

### P0 — Data Correctness (~30 min)

1. Re-run benchmark against Phase 0 fixes on the same model (already done).
2. **Regenerate** `model-capabilities.json` from the Phase 0 run output.
3. Add `run_id` field pointing to the benchmark run directory.

### P0 — Multiple Models (~2-4 hours per model)

4. Register at least one additional model in `models/models.json`.
5. Generate pre-written responses (or call real API) for the new model.
6. Run the benchmark against the new model.
7. Add the new model's scores to `model-capabilities.json`.

### P1 — Metadata Expansion (~1 hour)

8. Add per-score metadata: `provider`, `temperature`, `max_tokens`, `runs`, `stddev`.
9. Add `run_id` linking to benchmark output directory.
10. Add `dataset_version` linking to current task set.

### P1 — Granularity Expansion (~1 hour)

11. Add per-task score array alongside category averages.
12. Add `pass/fail` count for each category.

### P2 — Statistical Foundation (~2 hours)

13. Run each model 3+ times and record mean/stddev.
14. Add confidence intervals to scores.
15. Implement cross-model comparability check (same provider, temperature, evaluator version).

## Minimum Viable Router Input

For a Phase 2 prototype (not production), the file needs at minimum:

```json
{
  "models": [
    {
      "name": "DeepSeek V4 Flash Free",
      "scores": { /* 15 updated post-Phase-0 categories */ },
      "overall": 65.0,
      "run_id": "2026-07-15_benchmark_v1",
      "provider": "file",
      "temperature": 0.0
    },
    {
      "name": "model-2",
      "scores": { /* 15 categories */ },
      "overall": /* computed */,
      "run_id": "2026-07-15_benchmark_v1",
      "provider": "file",
      "temperature": 0.0
    }
  ],
  "dataset_version": "1.0",
  "evaluator_version": "1.0",
  "generated_at": "2026-07-15T..."
}
```

Even this minimum is insufficient for production routing. It is adequate for a Phase 2 prototype that demonstrates routing logic with synthetic or pre-populated data.
