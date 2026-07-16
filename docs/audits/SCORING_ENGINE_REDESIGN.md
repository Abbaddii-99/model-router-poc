# Scoring Engine Redesign — rubric_auto Analysis

## Background

`rubric_auto` (`benchmarks/evaluators/plugin_rubric.py`) is used by 40 of 45 tasks. It extracts keywords from rubric conditions and checks for their presence in model output. After fixes (negation removal, evaluator migrations), it will still be used by ~30 tasks.

## Options

### Option A: Fix rubric_auto In Place

**What**: Keep keyword matching, fix the negation bug, improve keyword extraction.

**Pros**:
- Minimal change (already planned)
- No new dependencies
- Zero migration cost
- Predictable behavior

**Cons**:
- Keyword matching has fundamental semantic blindness
- "Mentions the right words" ≠ "gives the right answer"
- Easily gamed by verbose models that cover more keywords
- False negatives from synonyms (e.g., "parameterized query" vs "prepared statement")
- No concept of correctness, coherence, or completeness

**Scores**: Can be gamed from ~30 to ~80 by strategic word choice

**Verdict**: Acceptable as **stopgap only** for the ~30 open-ended tasks. Not acceptable as long-term scoring engine.

### Option B: Embedding Similarity

**What**: Use sentence embeddings (e.g., `sentence-transformers`) to compute semantic similarity between model output and an ideal reference answer. Score = cosine similarity scaled to 0-100.

**Pros**:
- Understands synonyms and paraphrasing
- Harder to game than keyword matching
- Continuous score (not binary keyword hits)
- No LLM API costs (runs locally)

**Cons**:
- Requires reference answer per task (doesn't exist yet)
- Embedding quality varies by domain (code embeddings need different models than prose)
- Sensitive to length (longer outputs tend to score higher due to more content)
- Requires `sentence-transformers` dependency (~500MB download)
- Doesn't capture factual correctness (two sentences saying opposite things can have high similarity)

**When it fails**: A model that writes "Use Redis" vs "Use PostgreSQL" for the same task — both are valid but embedding similarity to a reference "Use PostgreSQL" would penalize "Use Redis."

**Effort**: 2-3 days to implement, write reference answers, validate

### Option C: LLM-as-Judge

**What**: Use a separate LLM call to evaluate model output against rubric criteria. Prompt the judge LLM with the task, rubric, and model output. Ask: "Score 0-100 based on rubric."

**Pros**:
- Highest potential accuracy
- Understands semantics, not just keywords
- Can evaluate coherence, correctness, completeness
- Handles open-ended tasks well
- Can provide detailed reasoning

**Cons**:
- **Dependency on another LLM** — the judge LLM becomes a single point of trust
- **Judge LLM must be more capable than evaluated model** — to evaluate a strong model, you need an even stronger judge
- **Cost**: 45 tasks × N models × 1 judge call = 45-450 extra LLM calls per benchmark run
- **Latency**: Adds 2-10 seconds per task
- **Bias**: Judge LLM may prefer outputs that match its own style
- **Calibration**: Different judges give different scores for the same output

**When it fails**: Evaluating GPT-4 with a Llama-2 judge produces unreliable scores. Evaluating a fine-tuned coding model with a general-purpose judge misses code-specific quality.

**Effort**: 1-2 days for basic implementation, ongoing calibration work

### Option D: Hybrid Evaluation

**What**: Use multiple evaluation signals combined into a weighted score. For example:
- 40% exact_execution or test_execution (for code-producing tasks)
- 30% regex_assert (for tasks with known patterns)
- 30% LLM-as-judge (for open-ended quality)

**Pros**:
- Best of all worlds
- Each signal compensates for another's weakness
- Can be tuned per task or per category
- Graceful degradation (if LLM judge is down, fall back to rubric_auto)

**Cons**:
- Complex architecture
- Weight calibration is non-trivial
- Multiple evaluators = multiple potential failure modes
- Debugging is harder when scores come from multiple sources

**Effort**: 3-5 days for initial design

## Comparison Matrix

| Criterion | A: Fix rubric_auto | B: Embedding | C: LLM Judge | D: Hybrid |
|---|---|---|---|---|
| Semantic understanding | ❌ No | ✅ Medium | ✅ High | ✅ High |
| Gaming resistance | ❌ Low | ✅ Medium | ✅ High | ✅ High |
| Cost | $0 | $0 | $$ (API calls) | $$ |
| Latency | 0 | +100ms | +2-10s/task | +2-10s/task |
| Dependencies | None | sentence-transformers | LLM API | Multiple |
| Implementation effort | 15 min | 2-3 days | 1-2 days | 3-5 days |
| Reference answers needed | No | Yes (30+ tasks) | No | Yes (some tasks) |
| Calibration required | No | Yes | Yes (ongoing) | Yes (complex) |
| Works for open-ended tasks | ⚠️ Partial | ⚠️ Partial | ✅ Yes | ✅ Yes |
| Works for code tasks | ❌ No | ❌ No | ⚠️ Partial | ✅ Yes |
| Suitability for Phase 2 | ✅ Yes (after fix) | ❌ No (too much work) | ❌ No (too much work) | ❌ No (too much work) |

## Recommendation

### Phase 2.0 (Immediate): Fix rubric_auto (Option A)

**Rationale**: 
- Phase 2 router work must start now. We don't have time for a full scoring engine rewrite.
- After fixing the negation bug and migrating 7 tasks to better evaluators, rubric_auto covers ~30 tasks where it's the best available option.
- The scores won't be perfect, but they'll be **methodologically honest** — not systematically corrupted.

**Implementation**: Remove negation penalty (already in FIX_PLAN).

### Phase 2.1 (After Router Prototype): Add LLM-as-Judge as Secondary Evaluator (Option C)

**Rationale**:
- Once the router prototype is working, we can benchmark its recommendations against human judgment.
- Add an LLM-as-judge evaluator that runs in parallel with rubric_auto.
- Compare scores from both systems. If LLM judge consistently disagrees with rubric_auto, investigate and recalibrate.
- Gradually transition tasks from rubric_auto to LLM judge.

**Implementation**:

```python
class LLMJudgeEvaluator:
    def __init__(self, task):
        self.task = task
        self.judge_model = "gpt-4"  # or deepseek, claude, etc.
        
    def evaluate(self, model_output):
        # Build judge prompt from task + rubric + model output
        judge_prompt = f"""
        Task: {self.task['prompt']}
        Rubric: {json.dumps(self.task['scoring_rubric'])}
        Model output: {model_output}
        
        Score the model output against each rubric criterion (0-{max_points}).
        Return a JSON object with: {{"score": int, "passed": bool, "reasoning": str}}
        """
        # Call judge LLM
        response = judge_model.call(judge_prompt)
        return json.loads(response)
```

### Phase 3 (Production): Hybrid Evaluation (Option D)

**Rationale**:
- Long-term, no single evaluator is sufficient for all task types.
- Build a routing layer within the evaluator: for each task, select the best evaluator(s) based on task type, model output format, and available signals.
- Weight and combine scores from multiple evaluators.

## Timeline

```
Now (Phase 2.0):    Fix rubric_auto + migrate 7 tasks
                     → 30 tasks on rubric_auto, 15 tasks on better evaluators

3 months (Phase 2.1): Add LLM-as-judge
                     → Run LLM judge in parallel, compare scores
                     → Transition 10-15 tasks from rubric_auto to LLM judge

6 months (Phase 3):  Hybrid evaluation
                     → All 45 tasks have optimal evaluator configuration
                     → rubric_auto deprecated or reduced to <5 tasks
```
