# Dataset Expansion Plan

## Current State

- 45 tasks across 15 categories
- 3 tasks per category
- All Python-only
- No held-out evaluation set

## Minimum Category Size for Statistical Validity

| Tasks/Category | CI Width (95%) | Use Case |
|---|---|---|
| 3 | ±29pp | Coarse directional signal only |
| 5 | ±22pp | Identify strong vs weak categories |
| 10 | ±15pp | Reliable category ranking |
| 20 | ±10pp | Fine-grained model comparison |

**Recommendation**: Expand to 10 tasks/category as Phase 3 target. For Phase 2, keep 3 tasks/category but add confidence intervals and document the limitation.

## New Categories to Add

| Category | Rationale | Example Task 1 | Example Task 2 | Example Task 3 |
|---|---|---|---|---|
| `security_audit` | Security is a distinct critical capability. Current `code_review` tasks touch security tangentially. | "Find OWASP Top 10 vulnerabilities in this Flask app" | "Audit this Terraform config for security misconfigurations" | "Review this JWT implementation for common exploits" |
| `api_design` | API design is a daily SWE activity not covered by current tasks. | "Design a paginated REST API for a blogging platform" | "Design a WebSocket API for real-time collaboration" | "Design a GraphQL schema for an e-commerce product catalog" |
| `multi_lang_code_gen` | All current code_gen is Python-only. Real-world SWE spans multiple languages. | "Write a TypeScript function that deep-clones an object" | "Write a Go HTTP server with middleware chaining" | "Write a Rust function that safely parses a CSV file" |
| `data_analysis` | Data tasks are common in real-world usage. | "Write a Python script that calculates moving averages from a CSV of stock prices" | "Generate a matplotlib visualization of user growth by cohort" | "Analyze this JSON log file and identify the top 5 error patterns" |

## New Task Specification Template

Each new task must include:

```json
{
  "id": "<category>-NN",
  "category": "<category>",
  "name": "short_name",
  "description": "One-line summary",
  "prompt": "The actual prompt sent to the model (self-contained)",
  "evaluation": {
    "method": "<evaluator>",
    "config": { }
  },
  "scoring_rubric": [
    {"condition": "Specific measurable criterion", "points": 25}
  ],
  "pass_threshold": 60,
  "dependencies": [],
  "weight": 1.0,
  "hidden": false
}
```

The `"hidden": false` flag is for future held-out evaluation set. Hidden tasks are excluded from training/routing data but included in final validation.

## Held-Out Evaluation Strategy

### Motivation
The current 45 tasks are **frozen and known**. A router that optimizes for these 45 tasks may overfit. We need unseen tasks to measure generalization.

### Design
- Create **15 additional tasks** (3 per category for 5 pilot categories, or 1 per category across all 15)
- Tag them with `"hidden": true`
- Store in a separate directory: `benchmarks/tasks_hidden/`
- Runner excludes hidden tasks by default
- Router training uses only visible tasks
- During router validation, run both visible and hidden tasks
- Compare scores: small gap (\(\le\)5pp) = good generalization, large gap = overfitting

### Rules
- Hidden tasks are never exposed to the model during training/routing
- Hidden tasks follow the same schema but are never published in task lists
- Hidden task evaluation methods must match visible tasks for fair comparison

## Migration Path

```
Phase 2.0: Keep 45 tasks. Add CIs. Document limitations.
Phase 2.1: Add 15 hidden tasks (1 per category) for validation.
Phase 3:   Expand to 10 tasks/category visible + 3 hidden/category.
           Add 4 new categories (security_audit, api_design, 
           multi_lang_code_gen, data_analysis) with 5 tasks each.
```
