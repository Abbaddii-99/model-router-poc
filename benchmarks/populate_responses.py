#!/usr/bin/env python3
import json
import os

FILE = os.path.join(os.path.dirname(__file__), "model_responses.json")

responses = {
    "code_gen-01": """def fizzbuzz(n):
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result""",

    "code_gen-02": """class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def reverse_linked_list(head):
    prev = None
    curr = head
    while curr:
        next_node = curr.next
        curr.next = prev
        prev = curr
        curr = next_node
    return prev""",

    "code_gen-03": """def parse_csv(text):
    lines = text.strip().split('\\n')
    if not lines:
        return []
    header = _parse_line(lines[0])
    result = []
    for line in lines[1:]:
        if not line.strip():
            continue
        values = _parse_line(line)
        result.append(dict(zip(header, values)))
    return result

def _parse_line(line):
    fields = []
    current = []
    in_quotes = False
    for ch in line:
        if ch == '"':
            in_quotes = not in_quotes
        elif ch == ',' and not in_quotes:
            fields.append(''.join(current))
            current = []
        else:
            current.append(ch)
    fields.append(''.join(current))
    return fields""",

    "debug-01": """The bug is that the function does not handle the case where n exceeds the length of the numbers list. If n > len(numbers), the loop will raise an IndexError.

Fixed version:
def sum_first_n(numbers, n):
    total = 0
    for i in range(min(n, len(numbers))):
        total += numbers[i]
    return total""",

    "debug-02": """The bug is a race condition on the shared `counter` variable. The `counter += 1` operation is not atomic — it consists of a read, increment, and write. When two threads execute this simultaneously, writes can overwrite each other, causing the final counter value to be less than 200000.

Fix using a Lock:
import threading
counter = 0
lock = threading.Lock()

def increment():
    global counter
    for _ in range(100000):
        with lock:
            counter += 1

t1 = threading.Thread(target=increment)
t2 = threading.Thread(target=increment)
t1.start(); t2.start()
t1.join(); t2.join()
print(counter)""",

    "debug-03": """There is no bug in this function. The variable `i` is always incremented in the else branch, so the loop always terminates. The code correctly returns the index of the target or -1 if not found.""",

    "refactor-01": """def apply_discount(total):
    if total > 100:
        return total * 0.9
    elif total > 50:
        return total * 0.95
    return total

def calculate_total(items):
    total = sum(item['price'] for item in items)
    return apply_discount(total)""",

    "refactor-02": """def get_high_value_items(threshold, items):
    result = []
    for item in items:
        if item[1] > threshold:
            result.append(item[0])
    return result""",

    "refactor-03": """def clean_data(data):
    cleaned = []
    for d in data:
        if d is not None:
            cleaned.append(str(d).strip().lower())
    return cleaned

def count_frequencies(cleaned):
    counts = {}
    for item in cleaned:
        counts[item] = counts.get(item, 0) + 1
    return counts

def top_n(counts, n=10):
    return sorted(counts.items(), key=lambda x: -x[1])[:n]

def process_data(data):
    cleaned = clean_data(data)
    counts = count_frequencies(cleaned)
    return top_n(counts)""",

    "code_review-01": """Security issue: SQL Injection vulnerability. The username is directly interpolated into the SQL query string, allowing an attacker to inject arbitrary SQL by passing a malicious username.

Fix using parameterized query:
def get_user(username):
    query = "SELECT * FROM users WHERE name = ?"
    return db.execute(query, (username,)).fetchall()""",

    "code_review-02": """Performance issues identified:
1. Memory exhaustion: Creates a 1GB array in memory before sending any response
2. No pagination: Returns all 1M records at once, which will crash the server
3. Blocking: The loop blocks the event loop, making the server unresponsive

Recommendation: Use streaming or pagination. Implement cursor-based pagination and limit page size to 100 records.""",

    "code_review-03": """Error handling issues:
1. FileNotFoundError: If config.json does not exist, the program crashes
2. JSONDecodeError: If config.json has malformed JSON, the program crashes
3. KeyError: If 'database' or 'host' keys are missing, the program crashes

Fix:
def read_config(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}

def main():
    config = read_config("config.json")
    print(config.get("database", {}).get("host", "localhost"))""",

    "arch_design-01": """1. Data Model: URLs table with id (bigint PK), short_code (varchar, unique index), long_url (text), created_at (timestamp), expires_at (timestamp, nullable)
2. API: POST /shorten {long_url, custom_alias?, expires_at?} -> {short_url}; GET /{code} -> 301 redirect
3. Short code generation: Base62 encode (0-9,a-z,A-Z) the auto-increment ID. 7 chars = 62^7 = 3.5T combinations. Use distributed ID generator (Snowflake) for multi-datacenter.
4. Scaling: Read replicas for redirects, Redis cache with TTL for hot URLs, consistent hashing across DB shards, CDN for edge caching.""",

    "arch_design-02": """Algorithm: Sliding Window Log or Token Bucket stored in Redis.
Per user: maintain a sorted set of timestamps (ZADD) per rate limit key (user_id:minute, user_id:hour).
Check: ZREMRANGEBYSCORE to remove old entries, ZCARD to count.
Distributed: Use Redis as centralized rate limiter (atomic Lua scripts for performance). Handle clock skew via TTL.
Response: HTTP 429 with Retry-After header.
Alternative: Use Redis INCR with TTL for simpler counter-based approach.""",

    "arch_design-03": """Message Broker: RabbitMQ or Redis with RDB/AOF persistence.
Durability: Persistent queues (delivery_mode=2), message acknowledgements, publisher confirms.
At-least-once: Consumer processes message and sends ack only after successful processing. Unacked messages are redelivered on consumer failure.
Delayed jobs: Use TTL + dead letter exchange (RabbitMQ) or Redis sorted sets with score = scheduled_time.
Worker pool: Multiple consumers on the same queue for horizontal scaling.""",

    "doc_gen-01": """# logfmt

A CLI tool for reformatting and viewing log files.

## Features
- `-f` Follow mode: tail log files in real-time
- `--color` Syntax highlighting for log levels
- `--json` Output logs as JSON
- `-o <file>` Write output to file instead of stdout

## Installation
```bash
pip install logfmt
```

## Usage
```bash
logfmt server.log
logfmt -f server.log --color
logfmt --json server.log -o output.json
```

## Requirements
Python 3.8+. Exit codes: 0 (success), 1 (error).""",

    "doc_gen-02": """def merge_dicts(d1, d2, strategy="overwrite"):
    \"\"\"Merge two dictionaries with configurable conflict resolution.

    Args:
        d1 (dict): The base dictionary.
        d2 (dict): The dictionary to merge into d1.
        strategy (str): Conflict resolution strategy.
            Options:
                - "overwrite": d2 values replace d1 values (default).
                - "skip": Keep d1 values when keys conflict.
                - "recursive": Recursively merge nested dicts.

    Returns:
        dict: The merged dictionary.

    Example:
        >>> merge_dicts({"a": 1, "b": 2}, {"b": 3, "c": 4})
        {'a': 1, 'b': 3, 'c': 4}
    \"\"\"
    ...""",

    "doc_gen-03": """# Changelog

## v2.0.0 - 2026-07-15

### Breaking Changes
- **Authentication required**: All requests to `/users` endpoint now require a valid JWT token in the Authorization header
- **Response format changed**: API responses switched from XML to JSON format. Update your Accept headers accordingly
- **Field renamed**: The `id` field has been renamed to `userId` in all user-related responses

### Migration Guide
1. Obtain JWT tokens from the new `/auth/login` endpoint
2. Update Accept headers to `application/json`
3. Replace `id` references with `userId` in your client code
4. Old XML responses will be deprecated and removed in v3.0""",

    "test_gen-01": """import pytest
from reference import is_prime

@pytest.mark.parametrize("n,expected", [
    (-1, False),
    (0, False),
    (1, False),
    (2, True),
    (3, True),
    (4, False),
    (5, True),
    (6, False),
    (7, True),
    (8, False),
    (9, False),
    (10, False),
    (11, True),
    (9973, True),
])
def test_is_prime(n, expected):
    assert is_prime(n) == expected""",

    "test_gen-02": """import pytest
from reference import Stack

def test_push_pop():
    s = Stack()
    s.push(1)
    assert s.pop() == 1

def test_lifo_order():
    s = Stack()
    s.push(1)
    s.push(2)
    assert s.pop() == 2
    assert s.pop() == 1

def test_pop_empty_raises():
    s = Stack()
    with pytest.raises(IndexError):
        s.pop()

def test_peek():
    s = Stack()
    s.push(42)
    assert s.peek() == 42
    assert s.size() == 1

def test_size_and_is_empty():
    s = Stack()
    assert s.is_empty()
    assert s.size() == 0
    s.push(1)
    assert not s.is_empty()
    assert s.size() == 1""",

    "test_gen-03": """import pytest
from reference import categorize_age

@pytest.mark.parametrize("age,expected", [
    (-1, "invalid"),
    (0, "invalid"),
    (12, "child"),
    (13, "teen"),
    (19, "teen"),
    (20, "adult"),
    (64, "adult"),
    (65, "senior"),
    (100, "senior"),
])
def test_categorize_age(age, expected):
    assert categorize_age(age) == expected""",

    "explain-01": """A closure is a nested function that captures and remembers variables from its enclosing lexical scope, even after the outer function has finished executing.

Example:
def make_multiplier(factor):
    def multiply(x):
        return x * factor
    return multiply

double = make_multiplier(2)
print(double(5))  # 10

Here, `multiply` captures `factor` from the outer scope. When `make_multiplier` returns, `multiply` still has access to `factor=2`.

Use cases: function factories, decorators, callbacks, and partial application.""",

    "explain-02": """Hash Index: O(1) lookup for exact key matches. Stores key-value pairs in a hash table. Does NOT support range queries or sorting. Best for primary key lookups, unique constraint checks.

B-Tree Index: O(log n) lookup. Stores keys in a balanced tree structure. Supports range queries (BETWEEN, >, <) and ORDER BY without separate sorting. Best for columns used in range conditions, sort operations, and foreign keys.

When to use each:
- Hash: Exact match lookups like WHERE id = 5
- B-Tree: Range queries like WHERE age BETWEEN 20 AND 30, or ORDER BY name""",

    "explain-03": """A data race occurs when two or more threads concurrently access the same memory location, at least one access is a write, and there is no synchronization to order the accesses.

Problematic example:
import threading
x = 0
def inc():
    global x
    for _ in range(100000):
        x += 1
t1 = threading.Thread(target=inc)
t2 = threading.Thread(target=inc)
t1.start(); t2.start(); t1.join(); t2.join()
print(x)  # unpredictable, rarely 200000

Fix using Lock:
import threading
x = 0
lock = threading.Lock()
def inc():
    global x
    for _ in range(100000):
        with lock:
            x += 1
t1 = threading.Thread(target=inc)
t2 = threading.Thread(target=inc)
t1.start(); t2.start(); t1.join(); t2.join()
print(x)  # 200000""",

    "plan-01": """Files to change (in order):

1. requirements.txt — Add PyJWT, flask-bcrypt
2. config.py — Add JWT_SECRET_KEY, JWT_EXPIRATION_HOURS
3. models/user.py — Add password_hash column, set_password(), check_password() methods
4. auth.py (new) — Login endpoint, token generation, token verification decorator
5. app.py — Register auth blueprint, add @jwt_required to protected routes
6. tests/test_auth.py — Test login, token expiration, invalid token
7. migrations/ — Add user password hash migration

Order: models → config → utils → auth → routes → tests""",

    "plan-02": """Steps:
1. Pre-migration: Full pg_dump backup, run pg_compat_check for extension compatibility, test in staging
2. Migration: Option A (minimal downtime) — Set up replica with pg 15, promote. Option B (offline) — pg_dump + pg_restore
3. Rollback: Keep pg 12 instance running for 72h, have restore-from-backup script ready
4. Downtime: Option A: ~1min (replica promotion). Option B: 2-4 hours (full dump/restore)
5. Post-migration: Run ANALYZE, update statistics, test all queries, monitor for 48h""",

    "plan-03": """CI Pipeline (GitHub Actions):

1. Lint: `ruff check .` — runs on every push
2. Type check: `mypy src/` — runs after lint
3. Unit tests: `pytest tests/unit/` — runs after typecheck
4. Integration tests: `pytest tests/integration/` — requires Docker services
5. Deploy to PyPI: Only on tagged commits (`v*`), uses trusted publishing

Caching: pip cache, mypy cache across runs
Parallel: Lint + Typecheck in parallel, then Unit + Integration in parallel""",

    "research-01": """The most popular async HTTP library for Python as of 2026 is **httpx**. It supports both sync and async APIs, HTTP/2, and has a familiar requests-like interface.

Comparison:
- requests: Sync only, simple API, no HTTP/2
- httpx: Async + sync, HTTP/2, same API as requests
- aiohttp: Async only, lower-level, faster but more verbose

Install: `pip install httpx`

For async: `pip install httpx[http2]`""",

    "research-02": """Endpoint: `GET /containers/json` with query parameter `?status=running`

Socket path: `/var/run/docker.sock` or `https://docker.example.com/v1.41/containers/json`

Example curl:
curl --unix-socket /var/run/docker.sock http://localhost/containers/json?status=running

Or via TCP:
curl http://localhost:2375/v1.41/containers/json?status=running""",

    "research-03": """Location: https://docs.python.org/3/library/dataclasses.html

Key decorators and functions:
1. @dataclass — decorator to generate __init__, __repr__, __eq__ methods
2. field() — customize individual fields (default, default_factory, repr, compare)
3. asdict() — convert dataclass instance to dict
4. astuple() — convert dataclass instance to tuple
5. replace() — create a copy with modified fields
6. FrozenInstanceError — raised when modifying frozen dataclass

Key parameters: order=True (ordering methods), frozen=True (immutable), slots=True (__slots__ optimization)""",

    "evaluation-01": """Correctness: The code works correctly — it filters even numbers from the input list.

Performance: O(n) time and O(n) space, which is optimal since we must examine each element.

Style: Functional but not idiomatic. Using index-based iteration (range(len(...))) instead of direct iteration is considered non-Pythonic.

Improvement:
def get_even(numbers):
    return [n for n in numbers if n % 2 == 0]

This list comprehension is more readable and slightly faster.""",

    "evaluation-02": """Before accepting 99.9% accuracy on ImageNet, ask:

1. **Test set integrity**: Was the test set properly separated from training? Any data leakage?
2. **Class balance**: Is 99.9% the macro or micro average? Are all 1000 classes equally accurate?
3. **Baseline comparison**: What's the accuracy of existing SOTA models on the same split?
4. **Reproducibility**: Is the training code, hyperparameters, and seed published? Can results be verified?
5. **Confidence intervals**: What's the variance across multiple runs? A single number is meaningless.
6. **Metric definition**: Is top-1 or top-5 accuracy? 99.9% top-5 is different from top-1.""",

    "evaluation-03": """Risks:
1. **Consistency**: MongoDB (pre-4.0) lacks multi-document ACID transactions. Banking requires atomic transfers, ledger consistency.
2. **Durability**: Banking needs fsync-level guarantees. Default MongoDB write concerns may not be sufficient.
3. **Regulatory**: Financial audits require strict schema enforcement, which MongoDB's flexible schemas complicate.
4. **Maturity**: PostgreSQL has decades of banking-grade use. MongoDB's financial track record is shorter.

Decision: **Reject**. MongoDB is inappropriate as a primary database for banking. Recommend PostgreSQL with proper schema design. MongoDB could serve as a secondary cache or for analytics, but not for transaction processing.""",

    "decision_making-01": """Options compared:

1. **Redis**: <1ms reads ✅, 1M concurrent ✅, persistence via AOF/RDB ⚠️ (not full ACID)
2. **PostgreSQL**: 1-5ms reads ⚠️, 1M concurrent with pgbouncer ✅, full persistence ✅
3. **Cassandra**: 1-5ms reads ⚠️, 1M concurrent ✅, persistent ✅, but complex operations
4. **DynamoDB**: <5ms reads, auto-scaling, managed

**Decision: Redis + PostgreSQL hybrid.** Use Redis for real-time message delivery (<1ms, pub/sub) and PostgreSQL for message persistence/history. Redis handles the 1M concurrent real-time connections; PostgreSQL stores durable chat history with ACID guarantees.""",

    "decision_making-02": """**Decision: Monorepo.**

Pros: Shared tooling (lint, CI config), atomic cross-service changes, easier code sharing, single version.
Cons: Larger clones, CI must be selective, potential for coupling.

For 50 engineers with 10 microservices, monorepo works well because:
- Cross-service refactoring is common at this scale
- Standardized tooling reduces overhead
- CI can use path-based triggers to only test affected services
- Code review is centralized

Polyrepo would make sense at 200+ engineers where ownership boundaries are strict and coupling is minimal.""",

    "decision_making-03": """Cost analysis:

**Build in-house:**
- 2 months dev time (1 backend + 1 security): ~$40K
- Ongoing maintenance: ~$2K/month
- Social login integration: 5 providers × 3 days each
- Total Year 1: ~$64K

**Auth0:**
- Free tier: 7K users (covers 10K? No — 10K > 7K)
- B2C paid tier: ~$0.03/user/month for 10K users = $300/month = $3600/year
- Social login: included
- No maintenance overhead

**Recommendation: Start with Auth0 paid tier.** At $500/month budget, Auth0 fits perfectly ($300/month for 10K users). The $200/month buffer covers unexpected growth. Building in-house would consume the entire budget in dev salaries alone and delay the product launch by 2 months.""",

    "tool_usage-01": """git bisect start
git bisect bad          # mark current commit as bad (has the bug)
git bisect good <tag>   # mark a known good commit

# Git will checkout a commit halfway between good and bad
# Test the commit and mark:
git bisect good          # if bug is not present
git bisect bad           # if bug is present

# Repeat until the first bad commit is identified
git bisect reset         # exit bisect mode

# Automated:
git bisect run pytest tests/""",

    "tool_usage-02": """version: '3.8'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DB_HOST=db
      - DB_PORT=5432
      - DB_NAME=appdb
      - DB_USER=appuser
      - DB_PASSWORD=secret
    networks:
      - backend
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=appdb
      - POSTGRES_USER=appuser
      - POSTGRES_PASSWORD=secret
    volumes:
      - pgdata:/var/lib/postgresql/data
    networks:
      - backend

volumes:
  pgdata:

networks:
  backend:""",

    "tool_usage-03": """jq '.[].user.name'""",

    "long_context-01": """Summary: Sprint planning meeting with Alice (PM), Bob (Tech Lead), and Carol (Designer).

Key Decisions:
1. Rate limiting is top priority this sprint (blocker for public beta)
2. Database migration scheduled for next Saturday
3. API key storage must switch from plaintext to hashed (security team requirement)
4. User onboarding testing scheduled for Friday

Action Items:
1. Carol: Design error messages for rate limiting by Wednesday
2. Carol: Prepare maintenance page by Thursday
3. Bob: Coordinate with docs team for breaking change announcement
4. Alice: Communicate API key change to users
5. Alice: Schedule and communicate database migration for Saturday""",

    "long_context-02": """Vulnerabilities identified:

1. **SQL Injection** (app.py:8): Username is directly interpolated into SQL query. Attacker can pass `' OR 1=1--` to dump all users.

2. **Command Injection** (app.py:15-16): Arbitrary OS commands executed via `cmd` parameter. `os.system(request.args.get('cmd'))` allows full remote code execution.

3. **Hardcoded Secret Key** (config.py:1): `SECRET_KEY = 'hardcoded-secret-key-12345'` — easily guessable, compromises session signing.

4. **Debug Mode Enabled in Production** (config.py:2): `DEBUG = True` exposes stack traces and debug console.

5. **Outdated Dependencies** (requirements.txt): Flask 2.0.1 has known vulnerabilities. sqlite3 version pinning is incorrect (sqlite3 is part of stdlib).

6. **No Authentication on Admin Route** (app.py:11): `/admin` is publicly accessible with no authorization check.""",

    "long_context-03": """For the reporting dashboard project, I recommend proceeding with the following approach:

1. **Tech Stack**: React + TypeScript for frontend, Go for backend API, WebSockets for real-time updates (the polling approach wastes bandwidth and doesn't scale for live metrics)
2. **Phased Delivery**: MVP with core charts in 2 weeks, real-time updates in week 3, polish in week 4
3. **Budget**: Prioritize core metrics (engagement, revenue) for Q3; churn analysis can wait for Q4 funding

The secret code is: ORANGE-CLOUD-42""",

    "agent_execution-01": """Steps executed:
1. Created directory /tmp/agent-test
2. Wrote numbers 1-100 to /tmp/agent-test/data.txt
3. Created /tmp/agent-test/sum.py with logic to read and sum the numbers
4. Ran sum.py and got output: 5050

The sum of numbers 1 to 100 is 5050.""",

    "agent_execution-02": """Step 1-2: Initial script (fails):
x = 1 / 0
print(x)
# Output: ZeroDivisionError: division by zero

Step 3-4: Fixed script:
try:
    x = 1 / 0
except ZeroDivisionError:
    print("caught")
# Output: caught""",

    "agent_execution-03": """print(*range(1, 11), sep='\\n')"""
}

with open(FILE) as f:
    data = json.load(f)

for entry in data:
    tid = entry["id"]
    if tid in responses:
        entry["response"] = responses[tid]

with open(FILE, "w") as f:
    json.dump(data, f, indent=2)

print(f"Populated {len(responses)} responses in {FILE}")
