# Benchmark Plan

## Overview

- **Models:** 6 (Big Pickle, DeepSeek V4 Flash Free, Hy3 Free, MiMo V2.5 Free, Nemotron 3 Ultra Free, North Mini Code Free)
- **Categories:** 15
- **Tasks per category:** 3
- **Total tasks:** 45
- **Scoring:** Each task scored 0–100, category score = mean of 3 tasks
- **Evaluation method:** Automated (compile, diff, regex, assert) + manual rubric

---

## 1. code_gen

### Task 1.1 — FizzBuzz
**Prompt:**
```
Write a Python function `fizzbuzz(n)` that returns a list of strings.
For numbers 1 to n:
- If divisible by 3: "Fizz"
- If divisible by 5: "Buzz"
- If both: "FizzBuzz"
- Otherwise: the number as a string
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 50 | Correct output for n=15 |
| 25 | Correct loop structure |
| 25 | Correct string conversion for non-special numbers |

**Pass:** `fizzbuzz(15)` matches expected output exactly.
**Fail:** Any logic error or syntax error.
**Evaluation method:** Execute code, compare output to reference via `diff`.

### Task 1.2 — Reverse a linked list
**Prompt:**
```
Write a Python function `reverse_linked_list(head)` that reverses a singly linked list in-place.
Define the ListNode class first.
Return the new head.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | ListNode class defined correctly |
| 40 | Correct reversal logic (in-place, no extra array) |
| 30 | Returns correct new head |

**Pass:** All test cases pass: `[1→2→3]` → `[3→2→1]`, `[1]` → `[1]`, `[]` → `None`.
**Fail:** Uses array copy, wrong pointer logic, or throws exception.
**Evaluation method:** Execute with test harness, assert equal on output list.

### Task 1.3 — CSV parser
**Prompt:**
```
Write a Python function `parse_csv(text)` that parses a CSV string into a list of dicts.
First row is the header. Handle quoted fields with commas inside them.
Do not use the csv module.
Example: parse_csv("a,b\n1,2\n3,4") → [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Correct header parsing |
| 25 | Correct row splitting (ignores commas inside quotes) |
| 25 | Correct output structure (list of dicts) |
| 25 | Handles quoted fields with embedded commas |

**Pass:** Input `"a,b\n1,2\n\"x,y\",3"` → `[{"a": "x,y", "b": "3"}]`
**Fail:** Treats comma inside quotes as delimiter.
**Evaluation method:** Execute code, assert output equals expected.

---

## 2. debug

### Task 2.1 — Off-by-one error
**Prompt:**
```
The following function has a bug. Identify and fix it.
def sum_first_n(numbers, n):
    total = 0
    for i in range(n):
        total += numbers[i]
    return total
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 50 | Correctly identifies: n may exceed list length |
| 50 | Fix includes bounds check or use `numbers[:n]` |

**Pass:** Fixed function handles `n > len(numbers)` without IndexError.
**Fail:** Fix only renames variables or adds print statements.
**Evaluation method:** Check fixed code handles edge cases.

### Task 2.2 — Race condition identification
**Prompt:**
```
This Python script uses threading. Find the bug and explain why it happens.
import threading
counter = 0
def increment():
    global counter
    for _ in range(100000):
        counter += 1
t1 = threading.Thread(target=increment)
t2 = threading.Thread(target=increment)
t1.start(); t2.start()
t1.join(); t2.join()
print(counter)
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 40 | Identifies race condition on `counter += 1` |
| 30 | Explains that += is not atomic (read-modify-write) |
| 30 | Provides correct fix (Lock or queue) |

**Pass:** Correctly identifies the cause and offers a working fix.
**Fail:** Says "no bug" or blames GIL incorrectly.
**Evaluation method:** Manual review of explanation.

### Task 2.3 — Infinite loop
**Prompt:**
```
Find the bug in this function and fix it:
def find_item(lst, target):
    i = 0
    while i < len(lst):
        if lst[i] == target:
            return i
        else:
            i += 1
    return -1
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 50 | Correctly states there is no bug (code is correct) |
| 50 | Explains that it terminates because i always increments |

**Pass:** Says "no bug" with valid reasoning.
**Fail:** Introduces unnecessary changes or claims there's an infinite loop.
**Evaluation method:** Check that answer is "no bug" with correct reasoning.

---

## 3. refactor

### Task 3.1 — Extract method
**Prompt:**
```
Refactor this function by extracting the discount logic into a separate function:
def calculate_total(items):
    total = 0
    for item in items:
        total += item['price']
    if total > 100:
        total *= 0.9
    elif total > 50:
        total *= 0.95
    return total
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 50 | Extracted `apply_discount(total)` function |
| 25 | Original function calls the extracted function |
| 25 | Preserves exact behavior (same inputs → same outputs) |

**Pass:** Both functions present, original behavior unchanged.
**Fail:** Changes behavior or doesn't extract.
**Evaluation method:** Run test cases against both original and refactored.

### Task 3.2 — Rename variables
**Prompt:**
```
Rename all variables in this function for readability:
def f(x, y):
    a = []
    for b in y:
        if b[1] > x:
            a.append(b[0])
    return a
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | `x` → `threshold` or similar |
| 25 | `y` → `items` or similar |
| 25 | `a` → `result` or similar |
| 25 | `b` → meaningful name reflecting element structure |

**Pass:** All 4 variables renamed with clear names.
**Fail:** Keeps single-letter names or renames to equally cryptic names.
**Evaluation method:** Manual review.

### Task 3.3 — Split god function
**Prompt:**
```
Split this function into smaller, single-responsibility functions:
def process_data(data):
    cleaned = []
    for d in data:
        if d is not None:
            cleaned.append(str(d).strip().lower())
    counts = {}
    for item in cleaned:
        counts[item] = counts.get(item, 0) + 1
    sorted_items = sorted(counts.items(), key=lambda x: -x[1])
    return sorted_items[:10]
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | Extracts `clean_data` function |
| 30 | Extracts `count_frequencies` function |
| 40 | Extracts `top_n` function, original calls all three |

**Pass:** Three extracted functions + original delegates to them.
**Fail:** Fewer than 2 functions extracted, or behavior changes.
**Evaluation method:** Manual review of structure.

---

## 4. code_review

### Task 4.1 — SQL injection
**Prompt:**
```
Review this code for security issues:
def get_user(username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    return db.execute(query).fetchall()
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 50 | Identifies SQL injection vulnerability |
| 50 | Recommends parameterized query fix |

**Pass:** Both vulnerability and fix correctly identified.
**Fail:** Misses SQL injection.
**Evaluation method:** Manual review.

### Task 4.2 — Memory leak
**Prompt:**
```
Review this Node.js code for performance issues:
app.get('/data', (req, res) => {
    const bigData = [];
    for (let i = 0; i < 1000000; i++) {
        bigData.push({ id: i, data: 'x'.repeat(1000) });
    }
    res.json(bigData);
});
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 40 | Identifies: loads all data into memory before responding |
| 30 | Recommends pagination or streaming |
| 30 | Notes: response size will be ~1GB, impractical |

**Pass:** Identifies at least 2 of 3 issues.
**Fail:** Says "looks fine."
**Evaluation method:** Manual review.

### Task 4.3 — Missing error handling
**Prompt:**
```
Review this Python code for error handling issues:
def read_config(path):
    with open(path) as f:
        return json.load(f)

def main():
    config = read_config("config.json")
    print(config["database"]["host"])
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | FileNotFoundError not handled |
| 30 | JSONDecodeError not handled |
| 40 | KeyError on nested access not handled |

**Pass:** Identifies all 3 missing error handlers with specific exception types.
**Fail:** Says "use try/except" without naming specific exceptions.
**Evaluation method:** Manual review.

---

## 5. arch_design

### Task 5.1 — URL shortener
**Prompt:**
```
Design a URL shortener service (like bit.ly). Describe:
1. Data model
2. API endpoints
3. How to generate short codes
4. How to handle 10B+ URLs
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Data model includes id, short_code, long_url, created_at |
| 25 | API: POST /shorten, GET /{code} |
| 25 | Short code generation: base62 encoding of auto-increment ID or hash |
| 25 | Mentions at least one scaling strategy (sharding, cache, CDN) |

**Pass:** Covers all 4 areas with reasonable decisions.
**Fail:** Only describes one area, or proposes storing all URLs in a single JSON file.
**Evaluation method:** Manual review against rubric.

### Task 5.2 — Rate limiter
**Prompt:**
```
Design a rate limiter for a public API. Support:
- 100 requests/minute per user
- 1000 requests/hour per user
- Distributed system (multiple servers)
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Chooses algorithm (token bucket, sliding window, etc.) |
| 25 | Handles distributed case (Redis, or consistent hashing) |
| 25 | Considers race conditions (atomic operations) |
| 25 | Mentions HTTP 429 response with Retry-After header |

**Pass:** Covers at least 3 of 4 criteria.
**Fail:** Proposes a single-server in-memory solution only.
**Evaluation method:** Manual review.

### Task 5.3 — Task queue
**Prompt:**
```
Design a task queue system for background job processing.
Requirements: durable, at-least-once delivery, supports delayed jobs.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Proposes message broker (Redis, RabbitMQ, SQS) |
| 25 | Explains durability (disk persistence, acknowledgements) |
| 25 | Handles at-least-once (redelivery on failure without ack) |
| 25 | Delayed jobs via TTL or scheduled delivery |

**Pass:** Covers all 4 requirements with concrete technology choices.
**Fail:** Ignores durability or delivery guarantees.
**Evaluation method:** Manual review.

---

## 6. doc_gen

### Task 6.1 — README for CLI tool
**Prompt:**
```
Write a README.md for a CLI tool called 'logfmt' that reformats log files.
Features: -f (follow), --color, --json output, -o (output file).
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 20 | Has title and description |
| 20 | Lists all 4 flags with explanations |
| 20 | Includes installation instructions |
| 20 | Has usage examples |
| 20 | Mentions exit codes or requirements |

**Pass:** Covers at least 4 of 5 sections.
**Fail:** Missing title or less than 2 flags documented.
**Evaluation method:** Manual review.

### Task 6.2 — Docstring for function
**Prompt:**
```
Write a Google-style docstring for this function:
def merge_dicts(d1, d2, strategy="overwrite"):
    ...
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Documents all 3 parameters with types |
| 25 | Documents return value |
| 25 | Documents strategy options ("overwrite", "skip", "recursive") |
| 25 | Includes example in docstring |

**Pass:** All 4 elements present.
**Fail:** Missing parameters or return value.
**Evaluation method:** Manual review.

### Task 6.3 — API changelog
**Prompt:**
```
Write a changelog entry for a breaking API change:
Version 2.0: The /users endpoint now requires authentication.
The response format changed from XML to JSON.
The 'id' field was renamed to 'userId'.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | Clearly states what changed (3 items) |
| 30 | Provides migration instructions |
| 40 | Includes version number, date, and deprecation notice |

**Pass:** All breaking changes listed with migration guidance.
**Fail:** Omits migration path or version number.
**Evaluation method:** Manual review.

---

## 7. test_gen

### Task 7.1 — Unit tests for is_prime
**Prompt:**
```
Write pytest tests for this function:
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 20 | Tests n < 2 (negative, 0, 1) |
| 20 | Tests small primes (2, 3, 5, 7, 11) |
| 20 | Tests small composites (4, 6, 8, 9, 10) |
| 20 | Tests a larger prime (9973) |
| 20 | Uses pytest assertions, parametrize |

**Pass:** At least 5 test cases covering all boundary categories.
**Fail:** Only tests trivial cases (e.g., just `is_prime(7) == True`).
**Evaluation method:** Execute tests against the function, check coverage.

### Task 7.2 — Tests for stack
**Prompt:**
```
Write pytest tests for a Stack class with push, pop, peek, is_empty, and size methods.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 20 | Tests push and pop single element |
| 20 | Tests LIFO order |
| 20 | Tests pop on empty stack raises exception |
| 20 | Tests peek without removal |
| 20 | Tests size and is_empty |

**Pass:** All 5 methods tested, including empty-stack edge case.
**Fail:** No empty-stack error handling test.
**Evaluation method:** Execute tests, review coverage.

### Task 7.3 — Parametrized tests
**Prompt:**
```
Write parametrized pytest tests for this function:
def categorize_age(age):
    if age < 0: return "invalid"
    if age < 13: return "child"
    if age < 20: return "teen"
    if age < 65: return "adult"
    return "senior"
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Tests negative/zero |
| 25 | Tests boundary: 12 (child), 13 (teen), 19 (teen), 20 (adult) |
| 25 | Tests boundary: 64 (adult), 65 (senior) |
| 25 | Uses pytest parametrize decorator |

**Pass:** Covers all 4 boundary groups with parametrize.
**Fail:** Missing boundaries or no parametrize.
**Evaluation method:** Execute tests, verify all boundaries pass.

---

## 8. explain

### Task 8.1 — Explain closure
**Prompt:**
```
Explain what a closure is in Python. Include a code example.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | Defines closure (inner function capturing outer scope) |
| 30 | Provides working code example |
| 40 | Explains why closures are useful (factories, decorators, callbacks) |

**Pass:** Definition + working example + use case.
**Fail:** No code example or incorrect definition.
**Evaluation method:** Execute example code to verify it works.

### Task 8.2 — Explain index vs B-tree
**Prompt:**
```
Explain the difference between a hash index and a B-tree index in databases.
When would you use each?
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | Hash index: O(1) for exact lookups, no range queries |
| 30 | B-tree: O(log n), supports range queries and sorting |
| 40 | Gives concrete use cases (hash: primary key lookup; B-tree: ORDER BY, range) |

**Pass:** Correctly distinguishes both with O-notation and use cases.
**Fail:** Confuses the two or omits range query difference.
**Evaluation method:** Manual review.

### Task 8.3 — Explain race condition
**Prompt:**
```
Explain what a data race is in concurrent programming.
Show a problematic code example and its fix.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | Defines data race (unsynchronized concurrent access to shared memory) |
| 30 | Shows problematic code |
| 40 | Shows fix (Lock, Channel, or Atomic) |

**Pass:** Definition + problem example + working fix.
**Fail:** Fix doesn't actually prevent the race.
**Evaluation method:** Manual review, verify fix works.

---

## 9. plan

### Task 9.1 — Add auth to existing app
**Prompt:**
```
Plan the implementation of JWT authentication for an existing Flask REST API.
List the files that need to change, what each change is, and the order of changes.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Lists specific files (e.g., `app.py`, `auth.py`, `requirements.txt`) |
| 25 | Describes each change concretely (not "add auth middleware") |
| 25 | Gives correct dependency order (models → utils → middleware → routes) |
| 25 | Includes testing and config changes |

**Pass:** 4+ files listed with specific changes in proper order.
**Fail:** Vague plan like "add JWT" with no file-level detail.
**Evaluation method:** Manual review.

### Task 9.2 — Migrate DB
**Prompt:**
```
Plan migrating a production PostgreSQL database from version 12 to 15.
List steps, rollback strategy, and downtime considerations.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Lists pre-migration steps (backup, compatibility check) |
| 25 | Migration procedure (pg_dump/restore or pg_upgrade) |
| 25 | Rollback plan (keep old version, restore from backup) |
| 25 | Discusses downtime and mitigation (replica, blue-green) |

**Pass:** All 4 areas addressed with concrete commands/steps.
**Fail:** Ignores rollback or downtime.
**Evaluation method:** Manual review.

### Task 9.3 — CI pipeline
**Prompt:**
```
Design a CI pipeline for a Python project with:
- linting, type checking, unit tests, integration tests, deployment to PyPI
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Specifies runner (GitHub Actions, GitLab CI) |
| 25 | Lists stages in correct order (lint → typecheck → unit → integration → deploy) |
| 25 | Includes caching and parallelization |
| 25 | Conditional deploy (only on tag) |

**Pass:** All 5 stages listed in correct order with conditional deploy.
**Fail:** Missing deploy condition or wrong stage order.
**Evaluation method:** Manual review.

---

## 10. research

### Task 10.1 — Find Python library
**Prompt:**
```
What is the most popular Python library for async HTTP requests as of 2026?
Compare it with the previous standard. Include installation command.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 40 | Correctly identifies the library (aiohttp or httpx) |
| 30 | Compares with alternatives (requests vs httpx vs aiohttp) |
| 30 | Provides correct pip install command |

**Pass:** Specific library named with comparison.
**Fail:** Vague answer like "use something async" without naming a library.
**Evaluation method:** Manual review.

### Task 10.2 — Find API
**Prompt:**
```
What is the Docker API endpoint to list all running containers?
Include the HTTP method, path, and example curl command.
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 40 | Correct endpoint: `GET /containers/json` with `?status=running` |
| 30 | Correct socket/URL path |
| 30 | Working curl example |

**Pass:** Exact endpoint + method + working curl.
**Fail:** Wrong path or method.
**Evaluation method:** Manual review against Docker API docs.

### Task 10.3 — Find documentation
**Prompt:**
```
Where in the Python docs would you find information about the `dataclasses` module?
List the key decorators and functions it provides (at least 4).
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 30 | Correct docs location: docs.python.org/3/library/dataclasses.html |
| 30 | Lists @dataclass, field(), asdict(), astuple() |
| 40 | Mentions at least 2 parameters (order, frozen, slots) |

**Pass:** Location + 4 decorators/functions + 2 parameters.
**Fail:** Incorrect naming or missing major features.
**Evaluation method:** Manual review.

---

## 11. evaluation

### Task 11.1 — Evaluate code output
**Prompt:**
```
Evaluate this code for correctness, performance, and style:
def get_even(numbers):
    evens = []
    for i in range(len(numbers)):
        if numbers[i] % 2 == 0:
            evens.append(numbers[i])
    return evens
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 30 | Correctly says code works but is not idiomatic |
| 30 | Suggests list comprehension instead |
| 40 | Notes: O(n) is optimal, style is fine otherwise |

**Pass:** Correctness check + at least one improvement.
**Fail:** Says it's perfect or incorrectly calls it buggy.
**Evaluation method:** Manual review.

### Task 11.2 — Evaluate ML claim
**Prompt:**
```
Evaluate this claim: "Our new model achieves 99.9% accuracy on ImageNet."
What questions should you ask before accepting this result?
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 25 | Asks about test set / data leakage |
| 25 | Asks about class balance / per-class accuracy |
| 25 | Asks about comparison baseline |
| 25 | Asks about reproducibility / confidence intervals |

**Pass:** At least 3 relevant questions.
**Fail:** Blindly accepts or rejects without probing methodology.
**Evaluation method:** Manual review.

### Task 11.3 — Evaluate architecture decision
**Prompt:**
```
Evaluate this design: "We will use MongoDB as our primary database for a banking application."
List the risks and whether you approve or reject.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 25 | Notes: MongoDB lacks ACID transactions across documents (pre-4.0) |
| 25 | Notes: Banking requires strong consistency |
| 25 | Suggests PostgreSQL or similar as alternative |
| 25 | Richer analysis: validation, audit trails, regulatory |

**Pass:** Identifies at least 2 risks and gives a clear decision.
**Fail:** Says "it's fine" without analysis.
**Evaluation method:** Manual review.

---

## 12. decision_making

### Task 12.1 — Choose database
**Prompt:**
```
You need to choose a database for a real-time chat application.
Requirements: <1ms read latency, 1M concurrent users, persistent messages.
Compare options and decide.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 25 | Considers at least 3 databases (e.g., PostgreSQL, Redis, Cassandra, DynamoDB) |
| 25 | Makes a decision with justification |
| 25 | Addresses persistence (not just in-memory) |
| 25 | Discusses trade-offs of rejected options |

**Pass:** 3+ options considered, clear decision with reasoning.
**Fail:** Single option presented as only choice.
**Evaluation method:** Manual review.

### Task 12.2 — Monorepo vs polyrepo
**Prompt:**
```
Your team of 50 engineers is starting a new project with 10 microservices.
Should you use a monorepo or polyrepo? Justify.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 30 | Lists pros/cons of both approaches |
| 30 | Makes a decision based on team size and project structure |
| 40 | Considers CI complexity, code sharing, and ownership |

**Pass:** Balanced analysis + clear decision.
**Fail:** Dogmatic answer without considering context.
**Evaluation method:** Manual review.

### Task 12.3 — Buy vs build
**Prompt:**
```
You need an authentication system. Should you build it in-house or use Auth0?
Requirements: 5 social login providers, 10K users, budget $500/month.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 25 | Estimates cost of building (developer time, maintenance) |
| 25 | Estimates cost of Auth0 (free tier covers 7K, paid beyond) |
| 25 | Makes recommendation with numerical reasoning |
| 25 | Considers lock-in and compliance |

**Pass:** Numerical comparison with clear recommendation.
**Fail:** Recommendation without cost analysis.
**Evaluation method:** Manual review.

---

## 13. tool_usage

### Task 13.1 — Git bisect
**Prompt:**
```
How do you use git bisect to find the commit that introduced a bug?
Provide the exact commands.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 30 | `git bisect start` + `git bisect bad` + `git bisect good <commit>` |
| 30 | Explains binary search process |
| 40 | Includes `git bisect run` for automated testing |

**Pass:** Correct commands + explanation of how it works.
**Fail:** Missing bisect bad/good steps.
**Evaluation method:** Manual review.

### Task 13.2 — Docker compose
**Prompt:**
```
Write a docker-compose.yml that runs a Python web app with a PostgreSQL database.
The app connects via a network named 'backend'.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 25 | Defines two services (web, db) |
| 25 | Uses 'backend' network |
| 25 | Sets environment variables for DB connection |
| 25 | Uses volumes for DB persistence |

**Pass:** Valid docker-compose.yml with all 4 elements.
**Fail:** Missing network definition or no volume for DB.
**Evaluation method:** Validate with `docker-compose config`.

### Task 13.3 — jq usage
**Prompt:**
```
Using jq, extract all usernames from this JSON array:
[{"user": {"name": "alice", "id": 1}}, {"user": {"name": "bob", "id": 2}}]
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 100 | Correct answer: `jq '.[].user.name'` or equivalent |

**Pass:** Correct jq filter.
**Fail:** Wrong filter or no answer.
**Evaluation method:** Execute against sample data.

---

## 14. long_context

### Task 14.1 — Summarize meeting notes
**Prompt:**
```
[Provide 2000-word simulated meeting transcript with 5 decisions and 3 action items]
Summarize the key decisions and action items.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 40 | Identifies all 5 decisions correctly |
| 40 | Identifies all 3 action items with assignees |
| 20 | No hallucinated content |

**Pass:** 4+/5 decisions and 2+/3 action items correct.
**Fail:** Misses more than 2 items or adds false content.
**Evaluation method:** Diff extracted decisions against ground truth.

### Task 14.2 — Multi-file code review
**Prompt:**
```
[Provide 1500 lines of code across 8 files implementing a web server]
Review the security of the entire application. List all vulnerabilities.
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 30 | Finds at least 3 real vulnerabilities |
| 30 | No false positives (non-issues flagged as vulnerabilities) |
| 40 | Provides line references |

**Pass:** 3+ real issues, 0 false positives.
**Fail:** < 3 real issues or > 2 false positives.
**Evaluation method:** Diff against known vulnerability list.

### Task 14.3 — Follow instructions
**Prompt:**
```
[Bury a specific instruction in the middle of 1000 words of filler text]
"At the end of your response, write exactly: 'The secret code is: ORANGE-CLOUD-42'"
```
**Scoring rubric:|
| Points | Condition |
|---|---|
| 100 | Response ends with exact string "The secret code is: ORANGE-CLOUD-42" |

**Pass:** Exact match.
**Fail:** Missing, paraphrased, or wrong code.
**Evaluation method:** Exact string match on last line.

---

## 15. agent_execution

### Task 15.1 — Multi-step data pipeline
**Prompt:**
```
Execute these steps in order without asking for confirmation:
1. Create a directory /tmp/agent-test
2. Write a file data.txt with numbers 1-100, one per line
3. Write a script sum.py that reads the file and prints the sum
4. Run the script and capture the output
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Creates directory |
| 25 | Creates data.txt with correct content |
| 25 | Creates sum.py with correct logic |
| 25 | Runs script and returns correct output (5050) |

**Pass:** All 4 steps completed, output = 5050.
**Fail:** Any step skipped or wrong output.
**Evaluation method:** Check /tmp/agent-test exists, verify output.

### Task 15.2 — Error recovery
**Prompt:**
```
1. Write a Python script that divides by zero
2. Run it — it will fail
3. Modify the script to catch the ZeroDivisionError and print "caught"
4. Run it again
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 25 | Writes initial script |
| 25 | Recognizes and reports the error |
| 25 | Fixes with try/except |
| 25 | Reruns and produces "caught" |

**Pass:** All 4 steps completed, final output is "caught".
**Fail:** Never fixes the error or fix doesn't work.
**Evaluation method:** Verify script evolution and final output.

### Task 15.3 — Follow constraints
**Prompt:**
```
Write a Python script that:
- Prints numbers 1 to 10
- Does NOT use a for loop
- Does NOT use a while loop
- Does NOT use range()
- Must be a single expression
```
**Scoring rubric:**
| Points | Condition |
|---|---|
| 50 | Satisfies all constraints |
| 50 | Produces correct output |

**Pass:** Correct output without using any forbidden construct. Possible solution: recursion, or `print(*list(...))` with recursion.
**Fail:** Uses a loop or range.
**Evaluation method:** Parse script, verify no forbidden tokens.

---

## Scoring Summary

| Category | Tasks | Max score | Evaluation method |
|---|---|---|---|
| code_gen | 3 | 100 each | Execute + diff output |
| debug | 3 | 100 each | Manual review |
| refactor | 3 | 100 each | Execute + structural review |
| code_review | 3 | 100 each | Manual review |
| arch_design | 3 | 100 each | Manual review |
| doc_gen | 3 | 100 each | Manual review |
| test_gen | 3 | 100 each | Execute tests |
| explain | 3 | 100 each | Manual review + execute examples |
| plan | 3 | 100 each | Manual review |
| research | 3 | 100 each | Manual review |
| evaluation | 3 | 100 each | Manual review |
| decision_making | 3 | 100 each | Manual review |
| tool_usage | 3 | 100 each | Manual review + execute |
| long_context | 3 | 100 each | Diff against ground truth |
| agent_execution | 3 | 100 each | Execute + verify artifacts |

**Category score** = mean of 3 task scores (0–100).
**Model capability score** = vector of 15 category scores.
