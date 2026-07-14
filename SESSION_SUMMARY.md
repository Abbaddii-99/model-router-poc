# Model Router POC — Session Summary

## Files Created

| File | Description |
|---|---|
| `MODEL_CAPABILITIES.md` | Placeholder |
| `model-capabilities.json` | 6 models with null capability scores |
| `benchmark-results.json` | 6 models with null benchmark scores |
| `SESSION_SUMMARY.md` | This file |

## Models Registered

- Big Pickle
- DeepSeek V4 Flash Free
- Hy3 Free
- MiMo V2.5 Free
- Nemotron 3 Ultra Free
- North Mini Code Free

## Capability Taxonomy (15 categories)

code_gen, debug, refactor, code_review, arch_design, doc_gen, test_gen, explain, plan, research, evaluation, decision_making, tool_usage, long_context, agent_execution

## Benchmark Categories (5)

coding, debugging, planning, research, evaluation

## Scoring Algorithm

Weighted sum: `score(m) = Σ wᵢ × s(m, cᵢ)`
Nulls penalized: `if null → 0.7 × μ_c`
Confidence: `known_categories / |C|`

## Architecture V2 — Components

1. **Task Classifier** — rule-based + LLM fallback, outputs w⃗
2. **Cache (LRU)** — dedupes task classification
3. **Multi-Objective Pre-Filter** — removes down/slow/over-budget models
4. **Exploration Controller** — ε-greedy for explore-vs-exploit
5. **Scoring Engine** — weighted sum with null penalization
6. **Multi-Objective Ranking** — score + cost + latency
7. **Fallback Chain** — cascade on failure
8. **Feedback Validator** — cross-checks self-reported outcomes
9. **Experience Registry** — two-tier storage (online + offline with TTL/rollup)
10. **Learning Engine** — online per-experience update + batch drift detection
11. **Capability Registry** — per-model scores per category with staleness flag
12. **Benchmark Registry** — standardized baselines for drift comparison
13. **AB Experiment Framework** — holdout for measuring router improvement
14. **Health Monitor** — uptime/error tracking
15. **Cost Tracker** — token cost awareness
16. **Latency Tracker** — per-model latency profiles
17. **Drift Detector** — rolling 7d μ vs benchmark μ

## Data Flow

```
Task → Cache → Classifier → Pre-Filter → Exploration Controller
  → Scoring Engine → Ranking → Fallback Chain → Execution
  → Feedback Validator → Experience Registry → Learning Engine → Capability Registry
```

## Key Risks Mitigated in V2

- Cold start → ε-greedy exploration + fallback model
- Bad feedback → Feedback Validator cross-checks
- Selection bias → exploration ensures coverage
- Model unavailability → Health Monitor + Fallback Chain
- Unbounded growth → TTL + rollups
- Stale scores → staleness flag + drift detector
- No cost/latency awareness → multi-objective ranking
