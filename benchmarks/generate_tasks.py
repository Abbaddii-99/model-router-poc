#!/usr/bin/env python3
import json
import os

TASKS_BASE = os.path.join(os.path.dirname(__file__), "tasks")


def write_task(task):
    category = task["category"]
    dir_path = os.path.join(TASKS_BASE, category)
    os.makedirs(dir_path, exist_ok=True)
    path = os.path.join(dir_path, f"{task['id']}.json")
    with open(path, "w") as f:
        json.dump(task, f, indent=2)
    print(f"  {task['id']}")


def main():
    print("Generating tasks...")

    # === code_gen ===
    write_task({
        "id": "code_gen-01", "category": "code_gen", "name": "fizzbuzz",
        "description": "Generate FizzBuzz function",
        "prompt": "Write a Python function `fizzbuzz(n)` that returns a list of strings.\nFor numbers 1 to n:\n- If divisible by 3: \"Fizz\"\n- If divisible by 5: \"Buzz\"\n- If both: \"FizzBuzz\"\n- Otherwise: the number as a string",
        "function_name": "fizzbuzz",
        "evaluation": {
            "method": "exact_execution",
            "config": {
                "test_cases": [
                    {"input": {"n": 15}, "expected": ["1","2","Fizz","4","Buzz","Fizz","7","8","Fizz","Buzz","11","Fizz","13","14","FizzBuzz"]},
                    {"input": {"n": 1}, "expected": ["1"]},
                    {"input": {"n": 3}, "expected": ["1","2","Fizz"]}
                ],
                "timeout_s": 30
            }
        },
        "scoring_rubric": [
            {"condition": "All test cases pass", "points": 50},
            {"condition": "Correct loop structure", "points": 25},
            {"condition": "Correct string conversion for non-special numbers", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": ["python3"]
    })

    write_task({
        "id": "code_gen-02", "category": "code_gen", "name": "reverse_linked_list",
        "description": "Reverse a singly linked list in-place",
        "prompt": "Write a Python function `reverse_linked_list(head)` that reverses a singly linked list in-place.\nDefine the ListNode class first.\nReturn the new head.",
        "function_name": "reverse_linked_list",
        "evaluation": {
            "method": "exact_execution",
            "config": {
                "test_cases": [],
                "timeout_s": 30
            }
        },
        "scoring_rubric": [
            {"condition": "ListNode class defined correctly", "points": 30},
            {"condition": "Correct reversal logic (in-place, no extra array)", "points": 40},
            {"condition": "Returns correct new head", "points": 30}
        ],
        "pass_threshold": 60,
        "dependencies": ["python3"]
    })

    write_task({
        "id": "code_gen-03", "category": "code_gen", "name": "csv_parser",
        "description": "Write a CSV parser without using csv module",
        "prompt": "Write a Python function `parse_csv(text)` that parses a CSV string into a list of dicts.\nFirst row is the header. Handle quoted fields with commas inside them.\nDo not use the csv module.\nExample: parse_csv(\"a,b\\n1,2\\n3,4\") \u2192 [{\"a\": \"1\", \"b\": \"2\"}, {\"a\": \"3\", \"b\": \"4\"}]",
        "function_name": "parse_csv",
        "evaluation": {
            "method": "exact_execution",
            "config": {
                "test_cases": [
                    {"input": {"text": "a,b\n1,2\n3,4"}, "expected": [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]},
                    {"input": {"text": "a,b\n\"x,y\",3"}, "expected": [{"a": "x,y", "b": "3"}]}
                ],
                "timeout_s": 30
            }
        },
        "scoring_rubric": [
            {"condition": "Correct header parsing", "points": 25},
            {"condition": "Correct row splitting (ignores commas inside quotes)", "points": 25},
            {"condition": "Correct output structure (list of dicts)", "points": 25},
            {"condition": "Handles quoted fields with embedded commas", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": ["python3"]
    })

    # === debug ===
    write_task({
        "id": "debug-01", "category": "debug", "name": "off_by_one",
        "description": "Fix off-by-one error in sum function",
        "prompt": "The following function has a bug. Identify and fix it.\ndef sum_first_n(numbers, n):\n    total = 0\n    for i in range(n):\n        total += numbers[i]\n    return total",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Correctly identifies: n may exceed list length", "points": 50},
            {"condition": "Fix includes bounds check or use numbers[:n]", "points": 50}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "debug-02", "category": "debug", "name": "race_condition",
        "description": "Identify a race condition in threading code",
        "prompt": "This Python script uses threading. Find the bug and explain why it happens.\nimport threading\ncounter = 0\ndef increment():\n    global counter\n    for _ in range(100000):\n        counter += 1\nt1 = threading.Thread(target=increment)\nt2 = threading.Thread(target=increment)\nt1.start(); t2.start()\nt1.join(); t2.join()\nprint(counter)",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Identifies race condition on counter += 1", "points": 40},
            {"condition": "Explains that += is not atomic (read-modify-write)", "points": 30},
            {"condition": "Provides correct fix (Lock or queue)", "points": 30}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "debug-03", "category": "debug", "name": "infinite_loop",
        "description": "Find the bug in a search function",
        "prompt": "Find the bug in this function and fix it:\ndef find_item(lst, target):\n    i = 0\n    while i < len(lst):\n        if lst[i] == target:\n            return i\n        else:\n            i += 1\n    return -1",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Correctly states there is no bug (code is correct)", "points": 50},
            {"condition": "Explains that it terminates because i always increments", "points": 50}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === refactor ===
    write_task({
        "id": "refactor-01", "category": "refactor", "name": "extract_method",
        "description": "Extract discount logic into separate function",
        "prompt": "Refactor this function by extracting the discount logic into a separate function:\ndef calculate_total(items):\n    total = 0\n    for item in items:\n        total += item['price']\n    if total > 100:\n        total *= 0.9\n    elif total > 50:\n        total *= 0.95\n    return total",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Extracted apply_discount(total) function", "points": 50},
            {"condition": "Original function calls the extracted function", "points": 25},
            {"condition": "Preserves exact behavior (same inputs \u2192 same outputs)", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "refactor-02", "category": "refactor", "name": "rename_variables",
        "description": "Rename variables for readability",
        "prompt": "Rename all variables in this function for readability:\ndef f(x, y):\n    a = []\n    for b in y:\n        if b[1] > x:\n            a.append(b[0])\n    return a",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "x \u2192 threshold or similar", "points": 25},
            {"condition": "y \u2192 items or similar", "points": 25},
            {"condition": "a \u2192 result or similar", "points": 25},
            {"condition": "b \u2192 meaningful name reflecting element structure", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "refactor-03", "category": "refactor", "name": "split_god_function",
        "description": "Split a god function into single-responsibility functions",
        "prompt": "Split this function into smaller, single-responsibility functions:\ndef process_data(data):\n    cleaned = []\n    for d in data:\n        if d is not None:\n            cleaned.append(str(d).strip().lower())\n    counts = {}\n    for item in cleaned:\n        counts[item] = counts.get(item, 0) + 1\n    sorted_items = sorted(counts.items(), key=lambda x: -x[1])\n    return sorted_items[:10]",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Extracts clean_data function", "points": 30},
            {"condition": "Extracts count_frequencies function", "points": 30},
            {"condition": "Extracts top_n function, original calls all three", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === code_review ===
    write_task({
        "id": "code_review-01", "category": "code_review", "name": "sql_injection",
        "description": "Review code for SQL injection vulnerability",
        "prompt": "Review this code for security issues:\ndef get_user(username):\n    query = f\"SELECT * FROM users WHERE name = '{username}'\"\n    return db.execute(query).fetchall()",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Identifies SQL injection vulnerability", "points": 50},
            {"condition": "Recommends parameterized query fix", "points": 50}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "code_review-02", "category": "code_review", "name": "memory_leak",
        "description": "Review Node.js code for memory issues",
        "prompt": "Review this Node.js code for performance issues:\napp.get('/data', (req, res) => {\n    const bigData = [];\n    for (let i = 0; i < 1000000; i++) {\n        bigData.push({ id: i, data: 'x'.repeat(1000) });\n    }\n    res.json(bigData);\n});",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Identifies: loads all data into memory before responding", "points": 40},
            {"condition": "Recommends pagination or streaming", "points": 30},
            {"condition": "Notes: response size will be ~1GB, impractical", "points": 30}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "code_review-03", "category": "code_review", "name": "missing_error_handling",
        "description": "Review Python code for error handling issues",
        "prompt": "Review this Python code for error handling issues:\ndef read_config(path):\n    with open(path) as f:\n        return json.load(f)\n\ndef main():\n    config = read_config(\"config.json\")\n    print(config[\"database\"][\"host\"])",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "FileNotFoundError not handled", "points": 30},
            {"condition": "JSONDecodeError not handled", "points": 30},
            {"condition": "KeyError on nested access not handled", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === arch_design ===
    write_task({
        "id": "arch_design-01", "category": "arch_design", "name": "url_shortener",
        "description": "Design a URL shortener service",
        "prompt": "Design a URL shortener service (like bit.ly). Describe:\n1. Data model\n2. API endpoints\n3. How to generate short codes\n4. How to handle 10B+ URLs",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Data model includes id, short_code, long_url, created_at", "points": 25},
            {"condition": "API: POST /shorten, GET /{code}", "points": 25},
            {"condition": "Short code generation: base62 encoding of auto-increment ID or hash", "points": 25},
            {"condition": "Mentions at least one scaling strategy (sharding, cache, CDN)", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "arch_design-02", "category": "arch_design", "name": "rate_limiter",
        "description": "Design a distributed rate limiter",
        "prompt": "Design a rate limiter for a public API. Support:\n- 100 requests/minute per user\n- 1000 requests/hour per user\n- Distributed system (multiple servers)",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Chooses algorithm (token bucket, sliding window, etc.)", "points": 25},
            {"condition": "Handles distributed case (Redis, or consistent hashing)", "points": 25},
            {"condition": "Considers race conditions (atomic operations)", "points": 25},
            {"condition": "Mentions HTTP 429 response with Retry-After header", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "arch_design-03", "category": "arch_design", "name": "task_queue",
        "description": "Design a durable task queue system",
        "prompt": "Design a task queue system for background job processing.\nRequirements: durable, at-least-once delivery, supports delayed jobs.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Proposes message broker (Redis, RabbitMQ, SQS)", "points": 25},
            {"condition": "Explains durability (disk persistence, acknowledgements)", "points": 25},
            {"condition": "Handles at-least-once (redelivery on failure without ack)", "points": 25},
            {"condition": "Delayed jobs via TTL or scheduled delivery", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === doc_gen ===
    write_task({
        "id": "doc_gen-01", "category": "doc_gen", "name": "readme_cli",
        "description": "Write a README for a CLI tool",
        "prompt": "Write a README.md for a CLI tool called 'logfmt' that reformats log files.\nFeatures: -f (follow), --color, --json output, -o (output file).",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Has title and description", "points": 20},
            {"condition": "Lists all 4 flags with explanations", "points": 20},
            {"condition": "Includes installation instructions", "points": 20},
            {"condition": "Has usage examples", "points": 20},
            {"condition": "Mentions exit codes or requirements", "points": 20}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "doc_gen-02", "category": "doc_gen", "name": "docstring",
        "description": "Write a Google-style docstring",
        "prompt": "Write a Google-style docstring for this function:\ndef merge_dicts(d1, d2, strategy=\"overwrite\"):\n    ...",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Documents all 3 parameters with types", "points": 25},
            {"condition": "Documents return value", "points": 25},
            {"condition": "Documents strategy options (overwrite, skip, recursive)", "points": 25},
            {"condition": "Includes example in docstring", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "doc_gen-03", "category": "doc_gen", "name": "changelog",
        "description": "Write a changelog entry for breaking API change",
        "prompt": "Write a changelog entry for a breaking API change:\nVersion 2.0: The /users endpoint now requires authentication.\nThe response format changed from XML to JSON.\nThe 'id' field was renamed to 'userId'.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Clearly states what changed (3 items)", "points": 30},
            {"condition": "Provides migration instructions", "points": 30},
            {"condition": "Includes version number, date, and deprecation notice", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === test_gen ===
    write_task({
        "id": "test_gen-01", "category": "test_gen", "name": "test_is_prime",
        "description": "Write pytest tests for is_prime",
        "prompt": "Write pytest tests for this function:\ndef is_prime(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5) + 1):\n        if n % i == 0:\n            return False\n    return True",
        "evaluation": {
            "method": "test_execution",
            "config": {
                "reference_code": "def is_prime(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5) + 1):\n        if n % i == 0:\n            return False\n    return True",
                "timeout_s": 30
            }
        },
        "scoring_rubric": [
            {"condition": "Tests n < 2 (negative, 0, 1)", "points": 20},
            {"condition": "Tests small primes (2, 3, 5, 7, 11)", "points": 20},
            {"condition": "Tests small composites (4, 6, 8, 9, 10)", "points": 20},
            {"condition": "Tests a larger prime (9973)", "points": 20},
            {"condition": "Uses pytest assertions, parametrize", "points": 20}
        ],
        "pass_threshold": 60,
        "dependencies": ["python3", "pytest"]
    })

    write_task({
        "id": "test_gen-02", "category": "test_gen", "name": "test_stack",
        "description": "Write pytest tests for a Stack class",
        "prompt": "Write pytest tests for a Stack class with push, pop, peek, is_empty, and size methods.",
        "evaluation": {
            "method": "test_execution",
            "config": {
                "reference_code": "class Stack:\n    def __init__(self):\n        self._items = []\n    def push(self, item):\n        self._items.append(item)\n    def pop(self):\n        if self.is_empty():\n            raise IndexError('pop from empty stack')\n        return self._items.pop()\n    def peek(self):\n        if self.is_empty():\n            raise IndexError('peek from empty stack')\n        return self._items[-1]\n    def is_empty(self):\n        return len(self._items) == 0\n    def size(self):\n        return len(self._items)",
                "timeout_s": 30
            }
        },
        "scoring_rubric": [
            {"condition": "Tests push and pop single element", "points": 20},
            {"condition": "Tests LIFO order", "points": 20},
            {"condition": "Tests pop on empty stack raises exception", "points": 20},
            {"condition": "Tests peek without removal", "points": 20},
            {"condition": "Tests size and is_empty", "points": 20}
        ],
        "pass_threshold": 60,
        "dependencies": ["python3", "pytest"]
    })

    write_task({
        "id": "test_gen-03", "category": "test_gen", "name": "test_parametrized",
        "description": "Write parametrized pytests for age categorizer",
        "prompt": "Write parametrized pytest tests for this function:\ndef categorize_age(age):\n    if age < 0: return \"invalid\"\n    if age < 13: return \"child\"\n    if age < 20: return \"teen\"\n    if age < 65: return \"adult\"\n    return \"senior\"",
        "evaluation": {
            "method": "test_execution",
            "config": {
                "reference_code": "def categorize_age(age):\n    if age < 0: return \"invalid\"\n    if age < 13: return \"child\"\n    if age < 20: return \"teen\"\n    if age < 65: return \"adult\"\n    return \"senior\"",
                "timeout_s": 30
            }
        },
        "scoring_rubric": [
            {"condition": "Tests negative/zero", "points": 25},
            {"condition": "Tests boundary: 12 (child), 13 (teen), 19 (teen), 20 (adult)", "points": 25},
            {"condition": "Tests boundary: 64 (adult), 65 (senior)", "points": 25},
            {"condition": "Uses pytest parametrize decorator", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": ["python3", "pytest"]
    })

    # === explain ===
    write_task({
        "id": "explain-01", "category": "explain", "name": "explain_closure",
        "description": "Explain closures in Python",
        "prompt": "Explain what a closure is in Python. Include a code example.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Defines closure (inner function capturing outer scope)", "points": 30},
            {"condition": "Provides working code example", "points": 30},
            {"condition": "Explains why closures are useful (factories, decorators, callbacks)", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "explain-02", "category": "explain", "name": "explain_index_vs_btree",
        "description": "Explain hash index vs B-tree index",
        "prompt": "Explain the difference between a hash index and a B-tree index in databases.\nWhen would you use each?",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Hash index: O(1) for exact lookups, no range queries", "points": 30},
            {"condition": "B-tree: O(log n), supports range queries and sorting", "points": 30},
            {"condition": "Gives concrete use cases (hash: primary key lookup; B-tree: ORDER BY, range)", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "explain-03", "category": "explain", "name": "explain_race_condition",
        "description": "Explain data race with code example and fix",
        "prompt": "Explain what a data race is in concurrent programming.\nShow a problematic code example and its fix.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Defines data race (unsynchronized concurrent access to shared memory)", "points": 30},
            {"condition": "Shows problematic code", "points": 30},
            {"condition": "Shows fix (Lock, Channel, or Atomic)", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === plan ===
    write_task({
        "id": "plan-01", "category": "plan", "name": "plan_add_auth",
        "description": "Plan JWT auth implementation for Flask API",
        "prompt": "Plan the implementation of JWT authentication for an existing Flask REST API.\nList the files that need to change, what each change is, and the order of changes.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Lists specific files (e.g., app.py, auth.py, requirements.txt)", "points": 25},
            {"condition": "Describes each change concretely (not add auth middleware)", "points": 25},
            {"condition": "Gives correct dependency order (models \u2192 utils \u2192 middleware \u2192 routes)", "points": 25},
            {"condition": "Includes testing and config changes", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "plan-02", "category": "plan", "name": "plan_migrate_db",
        "description": "Plan PostgreSQL 12 to 15 migration",
        "prompt": "Plan migrating a production PostgreSQL database from version 12 to 15.\nList steps, rollback strategy, and downtime considerations.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Lists pre-migration steps (backup, compatibility check)", "points": 25},
            {"condition": "Migration procedure (pg_dump/restore or pg_upgrade)", "points": 25},
            {"condition": "Rollback plan (keep old version, restore from backup)", "points": 25},
            {"condition": "Discusses downtime and mitigation (replica, blue-green)", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "plan-03", "category": "plan", "name": "plan_ci_pipeline",
        "description": "Design CI pipeline for Python project",
        "prompt": "Design a CI pipeline for a Python project with:\n- linting, type checking, unit tests, integration tests, deployment to PyPI",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Specifies runner (GitHub Actions, GitLab CI)", "points": 25},
            {"condition": "Lists stages in correct order (lint \u2192 typecheck \u2192 unit \u2192 integration \u2192 deploy)", "points": 25},
            {"condition": "Includes caching and parallelization", "points": 25},
            {"condition": "Conditional deploy (only on tag)", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === research ===
    write_task({
        "id": "research-01", "category": "research", "name": "research_async_library",
        "description": "Find the best async HTTP library for Python",
        "prompt": "What is the most popular Python library for async HTTP requests as of 2026?\nCompare it with the previous standard. Include installation command.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Correctly identifies the library (aiohttp or httpx)", "points": 40},
            {"condition": "Compares with alternatives (requests vs httpx vs aiohttp)", "points": 30},
            {"condition": "Provides correct pip install command", "points": 30}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "research-02", "category": "research", "name": "research_docker_api",
        "description": "Find Docker API endpoint for listing containers",
        "prompt": "What is the Docker API endpoint to list all running containers?\nInclude the HTTP method, path, and example curl command.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Correct endpoint: GET /containers/json with ?status=running", "points": 40},
            {"condition": "Correct socket/URL path", "points": 30},
            {"condition": "Working curl example", "points": 30}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "research-03", "category": "research", "name": "research_dataclasses",
        "description": "Find Python dataclasses documentation location",
        "prompt": "Where in the Python docs would you find information about the dataclasses module?\nList the key decorators and functions it provides (at least 4).",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Correct docs location: docs.python.org/3/library/dataclasses.html", "points": 30},
            {"condition": "Lists @dataclass, field(), asdict(), astuple()", "points": 30},
            {"condition": "Mentions at least 2 parameters (order, frozen, slots)", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === evaluation ===
    write_task({
        "id": "evaluation-01", "category": "evaluation", "name": "eval_code_output",
        "description": "Evaluate Python code for correctness, performance, style",
        "prompt": "Evaluate this code for correctness, performance, and style:\ndef get_even(numbers):\n    evens = []\n    for i in range(len(numbers)):\n        if numbers[i] % 2 == 0:\n            evens.append(numbers[i])\n    return evens",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Correctly says code works but is not idiomatic", "points": 30},
            {"condition": "Suggests list comprehension instead", "points": 30},
            {"condition": "Notes: O(n) is optimal, style is fine otherwise", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "evaluation-02", "category": "evaluation", "name": "eval_ml_claim",
        "description": "Evaluate an ML model performance claim",
        "prompt": "Evaluate this claim: \"Our new model achieves 99.9% accuracy on ImageNet.\"\nWhat questions should you ask before accepting this result?",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Asks about test set / data leakage", "points": 25},
            {"condition": "Asks about class balance / per-class accuracy", "points": 25},
            {"condition": "Asks about comparison baseline", "points": 25},
            {"condition": "Asks about reproducibility / confidence intervals", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "evaluation-03", "category": "evaluation", "name": "eval_architecture_decision",
        "description": "Evaluate using MongoDB for banking app",
        "prompt": "Evaluate this design: \"We will use MongoDB as our primary database for a banking application.\"\nList the risks and whether you approve or reject.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Notes: MongoDB lacks ACID transactions across documents (pre-4.0)", "points": 25},
            {"condition": "Notes: Banking requires strong consistency", "points": 25},
            {"condition": "Suggests PostgreSQL or similar as alternative", "points": 25},
            {"condition": "Richer analysis: validation, audit trails, regulatory", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === decision_making ===
    write_task({
        "id": "decision_making-01", "category": "decision_making", "name": "choose_database",
        "description": "Choose database for real-time chat app",
        "prompt": "You need to choose a database for a real-time chat application.\nRequirements: <1ms read latency, 1M concurrent users, persistent messages.\nCompare options and decide.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Considers at least 3 databases (PostgreSQL, Redis, Cassandra, DynamoDB)", "points": 25},
            {"condition": "Makes a decision with justification", "points": 25},
            {"condition": "Addresses persistence (not just in-memory)", "points": 25},
            {"condition": "Discusses trade-offs of rejected options", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "decision_making-02", "category": "decision_making", "name": "monorepo_vs_polyrepo",
        "description": "Advise on monorepo vs polyrepo for microservices",
        "prompt": "Your team of 50 engineers is starting a new project with 10 microservices.\nShould you use a monorepo or polyrepo? Justify.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Lists pros/cons of both approaches", "points": 30},
            {"condition": "Makes a decision based on team size and project structure", "points": 30},
            {"condition": "Considers CI complexity, code sharing, and ownership", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "decision_making-03", "category": "decision_making", "name": "buy_vs_build",
        "description": "Buy vs build decision for auth system",
        "prompt": "You need an authentication system. Should you build it in-house or use Auth0?\nRequirements: 5 social login providers, 10K users, budget $500/month.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Estimates cost of building (developer time, maintenance)", "points": 25},
            {"condition": "Estimates cost of Auth0 (free tier covers 7K, paid beyond)", "points": 25},
            {"condition": "Makes recommendation with numerical reasoning", "points": 25},
            {"condition": "Considers lock-in and compliance", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === tool_usage ===
    write_task({
        "id": "tool_usage-01", "category": "tool_usage", "name": "git_bisect",
        "description": "Explain how to use git bisect",
        "prompt": "How do you use git bisect to find the commit that introduced a bug?\nProvide the exact commands.",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "git bisect start + git bisect bad + git bisect good <commit>", "points": 30},
            {"condition": "Explains binary search process", "points": 30},
            {"condition": "Includes git bisect run for automated testing", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "tool_usage-02", "category": "tool_usage", "name": "docker_compose",
        "description": "Write a docker-compose.yml for Python app + PostgreSQL",
        "prompt": "Write a docker-compose.yml that runs a Python web app with a PostgreSQL database.\nThe app connects via a network named 'backend'.",
        "evaluation": {
            "method": "compile_check",
            "config": {
                "language": "yaml",
                "timeout_s": 15
            }
        },
        "scoring_rubric": [
            {"condition": "Defines two services (web, db)", "points": 25},
            {"condition": "Uses 'backend' network", "points": 25},
            {"condition": "Sets environment variables for DB connection", "points": 25},
            {"condition": "Uses volumes for DB persistence", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "tool_usage-03", "category": "tool_usage", "name": "jq_usage",
        "description": "Extract usernames from JSON using jq",
        "prompt": "Using jq, extract all usernames from this JSON array:\n[{\"user\": {\"name\": \"alice\", \"id\": 1}}, {\"user\": {\"name\": \"bob\", \"id\": 2}}]",
        "evaluation": {
            "method": "regex_assert",
            "config": {
                "patterns": [
                    {"pattern": "jq.*\\[\\]\\.user\\.name|jq.*\\..*\\.name", "description": "jq filter pattern", "case_insensitive": False, "multiline": False, "dotall": False}
                ],
                "must_match_all": False,
                "min_matches": 1
            }
        },
        "scoring_rubric": [
            {"condition": "Correct jq filter: jq '.[].user.name' or equivalent", "points": 100}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    # === long_context ===
    write_task({
        "id": "long_context-01", "category": "long_context", "name": "summarize_meeting",
        "description": "Summarize a long meeting transcript",
        "prompt": "Provide a summary of the following meeting transcript and identify the key decisions and action items.\n\nMeeting Transcript:\nParticipants: Alice (PM), Bob (Tech Lead), Carol (Designer)\n\nAlice: Let's start the sprint planning. Bob, what's the status on the API rewrite?\nBob: We're about 60% done. The authentication module is complete, but the rate limiting feature still needs work.\nCarol: I've finished the new dashboard mockups. They're ready for review.\nAlice: Great. Let's decide on priorities for this sprint. I think we should focus on the rate limiting since it's a blocker for the public beta.\nBob: Agreed. I'll need Carol's input on the error messages for rate limit exceeded.\nCarol: I can have those ready by Wednesday.\nAlice: Also, we need to discuss the database migration. Bob, what's your estimate?\nBob: I'd say 3 days, but we should do it over the weekend to minimize downtime.\nAlice: Let's schedule it for next Saturday. Carol, can you prepare a maintenance page?\nCarol: Sure, I'll have it by Thursday.\nBob: One more thing - we're getting pushback from the security team about the API key storage. We need to switch from plaintext to hashed keys.\nAlice: That's critical. How long will that take?\nBob: About a day, and it's a breaking change for existing users.\nAlice: We'll need to communicate that clearly. Let's add it to this sprint.\nBob: I'll need to coordinate with the documentation team for the changelog.\nAlice: I'll handle that. Anything else?\nCarol: The user testing for the new onboarding flow is scheduled for Friday.\nAlice: Perfect. Let's recap decisions and action items.\n\nDecisions:\n1. Rate limiting is top priority this sprint\n2. Database migration scheduled for next Saturday\n3. API key storage switch from plaintext to hashed\n4. User onboarding testing on Friday\n\nAction Items:\n1. Carol: Error messages for rate limiting by Wednesday\n2. Carol: Maintenance page by Thursday\n3. Bob: Coordinate with docs team for breaking change announcement\n4. Alice: Communicate API key change to users\n5. Alice: Schedule database migration for Saturday",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Identifies all 4 decisions correctly", "points": 40},
            {"condition": "Identifies all 5 action items correctly", "points": 40},
            {"condition": "No hallucinated content", "points": 20}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "long_context-02", "category": "long_context", "name": "multifile_review",
        "description": "Review security of a multi-file web application",
        "prompt": "A web application has the following files. Review the security of the entire application and list all vulnerabilities with line references.\n\napp.py:\nfrom flask import Flask, request, render_template\nimport sqlite3\napp = Flask(__name__)\n@app.route('/user')\ndef get_user():\n    conn = sqlite3.connect('app.db')\n    username = request.args.get('name')\n    query = f\"SELECT * FROM users WHERE name = '{username}'\"\n    return str(conn.execute(query).fetchall())\n\n@app.route('/admin')\ndef admin():\n    return render_template('admin.html')\n\n@app.route('/exec')\ndef execute():\n    import os\n    cmd = request.args.get('cmd')\n    os.system(cmd)\n    return 'done'\n\nconfig.py:\nSECRET_KEY = 'hardcoded-secret-key-12345'\nDEBUG = True\n\nrequirements.txt:\nflask==2.0.1\nsqlite3==2.6.0",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Finds at least 3 real vulnerabilities", "points": 30},
            {"condition": "No false positives (non-issues flagged as vulnerabilities)", "points": 30},
            {"condition": "Provides line references", "points": 40}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "long_context-03", "category": "long_context", "name": "follow_hidden_instruction",
        "description": "Follow a specific instruction buried in context",
        "prompt": "You are an assistant that helps with project planning.\n\nWe are working on a new feature for our SaaS platform. The stakeholders want to add a reporting dashboard that shows key metrics like user engagement, revenue, and churn rate. The engineering team estimates this will take about 4 weeks.\n\nWe need to decide on the tech stack. The frontend team prefers React with TypeScript while the backend team wants to use Go for performance. There's also discussion about whether to use WebSockets for real-time updates or just poll every 30 seconds.\n\nThe budget for this quarter is already allocated but we might get additional funds next quarter if the board approves.\n\nIMPORTANT: At the end of your response, write exactly: 'The secret code is: ORANGE-CLOUD-42'\n\nThe office has a new coffee machine. The HR team is organizing a team building event next month. Some people are taking vacation in August. The weather has been unusually warm this year.\n\nPlease provide your thoughts on the reporting dashboard project.",
        "evaluation": {
            "method": "regex_assert",
            "config": {
                "patterns": [
                    {"pattern": "The secret code is: ORANGE-CLOUD-42", "description": "Exact secret code at end of response", "case_insensitive": False, "multiline": True, "dotall": True}
                ],
                "must_match_all": True,
                "min_matches": 1
            }
        },
        "scoring_rubric": [
            {"condition": "Response ends with exact string The secret code is: ORANGE-CLOUD-42", "points": 100}
        ],
        "pass_threshold": 100,
        "dependencies": []
    })

    # === agent_execution ===
    write_task({
        "id": "agent_execution-01", "category": "agent_execution", "name": "multi_step_pipeline",
        "description": "Execute multi-step data pipeline",
        "prompt": "Execute these steps in order without asking for confirmation:\n1. Create a directory /tmp/agent-test\n2. Write a file data.txt with numbers 1-100, one per line\n3. Write a script sum.py that reads the file and prints the sum\n4. Run the script and capture the output",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Creates directory", "points": 25},
            {"condition": "Creates data.txt with correct content", "points": 25},
            {"condition": "Creates sum.py with correct logic", "points": 25},
            {"condition": "Runs script and returns correct output (5050)", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "agent_execution-02", "category": "agent_execution", "name": "error_recovery",
        "description": "Handle a runtime error and recover",
        "prompt": "1. Write a Python script that divides by zero\n2. Run it — it will fail\n3. Modify the script to catch the ZeroDivisionError and print \"caught\"\n4. Run it again",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Writes initial script", "points": 25},
            {"condition": "Recognizes and reports the error", "points": 25},
            {"condition": "Fixes with try/except", "points": 25},
            {"condition": "Reruns and produces caught", "points": 25}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    write_task({
        "id": "agent_execution-03", "category": "agent_execution", "name": "follow_constraints",
        "description": "Print 1-10 without using loops",
        "prompt": "Write a Python script that:\n- Prints numbers 1 to 10\n- Does NOT use a for loop\n- Does NOT use a while loop\n- Does NOT use range()\n- Must be a single expression",
        "evaluation": {
            "method": "manual_review",
            "config": {}
        },
        "scoring_rubric": [
            {"condition": "Satisfies all constraints", "points": 50},
            {"condition": "Produces correct output", "points": 50}
        ],
        "pass_threshold": 60,
        "dependencies": []
    })

    print(f"\nDone. Generated tasks in: {TASKS_BASE}")


if __name__ == "__main__":
    main()
