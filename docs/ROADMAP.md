# Model Router — Development Roadmap

## Phase 1 — Basic LLM Benchmark (current)

Execute the 45 benchmark tasks from `BENCHMARK_PLAN.md` against all 6 registered models to produce initial capability scores.

**Deliverable:** `model-capabilities.json` populated with real scores.

---

## Phase 2 — Agentic Benchmark

Agent-focused task categories beyond single-turn Q&A:

- **SDD (System Design Document):** Generate full design docs from requirements
- **Repo Planning:** Analyze a repo structure and propose implementation order
- **Architecture Review:** Review multi-file codebases for structural issues
- **Context Retrieval:** Extract relevant information from large context windows
- **Long Horizon Tasks:** Multi-turn tasks requiring state maintenance across 10+ steps

**Deliverable:** Expanded benchmark suite + capability scores for agentic categories.

---

## Phase 3 — Dynamic Router Training

- Train the **Task Classifier** on labeled task→weight data
- Implement the **Learning Engine** with online updates from experience feedback
- Tune ε-greedy exploration policy
- Validate via **AB Experiment Framework** (holdout vs baseline)

**Deliverable:** Self-learning router that improves from real usage.

---

## Phase 4 — Production Router

- Add **Health Monitor, Cost Tracker, Latency Tracker** from Architecture V2
- Implement **Multi-Objective Pre-Filter** and **Fallback Chain**
- Deploy as a service with API endpoint
- Attach monitoring dashboards and drift alerts

**Deliverable:** Production-ready model routing service.
