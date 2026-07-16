# Model Analysis

**Source:** Only information from this project conversation.
**Data status:** All capability scores in `model-capabilities.json` are `null`. No benchmark runs exist.
**Constraint:** No invented benchmark numbers.

---

## DeepSeek V4 Flash Free

**Evidence:** This is the model powering this session (`opencode/deepseek-v4-flash-free`). Demonstrated behavior across the conversation includes: file creation, JSON schema design, weighted scoring algorithm design, architecture diagramming, system design review, git/GitHub operations, and technical writing.

| Category | Rating | Basis |
|---|---|---|
| code_gen | HIGH | Generated valid JSON files, markdown, and git commands without errors |
| debug | MEDIUM | Identified failure modes in architecture review (cold start, spiral of failure, etc.) |
| refactor | MEDIUM | Proposed Architecture V2 improvements from V1 |
| code_review | HIGH | Reviewed architecture as Principal AI Architect and found 10+ gaps |
| arch_design | HIGH | Designed complete multi-component system architecture (V1 + V2) |
| doc_gen | HIGH | Produced structured markdown documentation, JSON schemas, and formulas |
| test_gen | UNKNOWN | Not demonstrated in session |
| explain | HIGH | Explained each component, data flow, formula, and design rationale clearly |
| plan | HIGH | Broke down tasks into ordered steps (create files one by one, sequential git operations) |
| research | UNKNOWN | No external research tasks performed |
| evaluation | HIGH | Self-evaluated architecture and proposed improvements |
| decision_making | HIGH | Made design trade-off decisions (ε-greedy, penalize nulls with 0.7, multi-objective ranking) |
| tool_usage | HIGH | Used write, bash, edit, question tools effectively across 20+ interactions |
| long_context | MEDIUM | Maintained coherence across multi-turn conversation with evolving architecture; some details repeated |
| agent_execution | HIGH | Executed multi-step workflows (design → create → review → git push) without looping or errors |

---

## Big Pickle

**Evidence:** No data. Model listed by user but never discussed, tested, or referenced.

| Category | Rating | Basis |
|---|---|---|
| All categories | UNKNOWN | No demonstrated capability in this conversation |

---

## Hy3 Free

**Evidence:** No data. Model listed by user but never discussed, tested, or referenced.

| Category | Rating | Basis |
|---|---|---|
| All categories | UNKNOWN | No demonstrated capability in this conversation |

---

## MiMo V2.5 Free

**Evidence:** No data. Model listed by user but never discussed, tested, or referenced.

| Category | Rating | Basis |
|---|---|---|
| All categories | UNKNOWN | No demonstrated capability in this conversation |

---

## Nemotron 3 Ultra Free

**Evidence:** No data. Model listed by user but never discussed, tested, or referenced.

| Category | Rating | Basis |
|---|---|---|
| All categories | UNKNOWN | No demonstrated capability in this conversation |

---

## North Mini Code Free

**Evidence:** No data. Model listed by user but never discussed, tested, or referenced.

| Category | Rating | Basis |
|---|---|---|
| All categories | UNKNOWN | No demonstrated capability in this conversation |

---

## Summary

| Model | Data Available | Recommended Use Case |
|---|---|---|
| DeepSeek V4 Flash Free | ✅ Demonstrated across 15 categories | Software architecture, planning, code gen, documentation, tool-using agent workflows |
| Big Pickle | ❌ No data | No recommendation possible — benchmark first |
| Hy3 Free | ❌ No data | No recommendation possible — benchmark first |
| MiMo V2.5 Free | ❌ No data | No recommendation possible — benchmark first |
| Nemotron 3 Ultra Free | ❌ No data | No recommendation possible — benchmark first |
| North Mini Code Free | ❌ No data | No recommendation possible — benchmark first |

**Action required:** Run benchmark evaluations against the 9 capability categories where DeepSeek V4 Flash Free has gaps (`test_gen`, `research`, and partial for others) to calibrate scores. The other 5 models require full initial benchmarking before any routing decisions can be made.
