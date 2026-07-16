from benchmarks.evaluators.registry import register
import tempfile
import os
import pwd
import subprocess
import json

NOBODY_UID = pwd.getpwnam("nobody").pw_uid


def _drop_privs():
    try:
        os.setuid(NOBODY_UID)
    except (PermissionError, OSError):
        pass


class ExactExecutionEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output):
        test_cases = self.config.get("test_cases", [])
        setup_cmd = self.config.get("setup", "")
        timeout_s = self.config.get("timeout_s", 30)
        passed = 0
        total = len(test_cases)
        errors = []
        test_results = []

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = os.path.join(tmpdir, "script.py")
            with open(script_path, "w") as f:
                f.write(model_output)

            if setup_cmd:
                try:
                    subprocess.run(setup_cmd, shell=True, cwd=tmpdir, capture_output=True, timeout=timeout_s)
                except subprocess.TimeoutExpired:
                    errors.append(f"Setup timed out after {timeout_s}s")
                except subprocess.CalledProcessError as e:
                    errors.append(f"Setup failed: {e.stderr.decode()}")

            for tc in test_cases:
                try:
                    input_args = tc.get("input", {})
                    arg_str = ", ".join(f"{json.dumps(v)}" for v in input_args.values())
                    func_call = f"\nprint({self.task.get('function_name', 'solution')}({arg_str}))"

                    full = model_output + func_call
                    full_path = os.path.join(tmpdir, "runner.py")
                    with open(full_path, "w") as f:
                        f.write(full)

                    result = subprocess.run(
                        ["python3", full_path],
                        capture_output=True, text=True, timeout=timeout_s, cwd=tmpdir,
                        preexec_fn=_drop_privs
                    )

                    if result.returncode != 0:
                        test_results.append({
                            "input": input_args,
                            "passed": False,
                            "error": result.stderr.strip()
                        })
                        errors.append(f"Test case {tc} failed: {result.stderr.strip()}")
                        continue

                    output = result.stdout.strip()
                    expected = tc.get("expected")

                    if isinstance(expected, str):
                        match = output == expected
                    else:
                        try:
                            parsed = json.loads(output)
                            match = parsed == expected
                        except (json.JSONDecodeError, TypeError):
                            match = output == str(expected)

                    test_results.append({
                        "input": input_args,
                        "expected": expected,
                        "got": output,
                        "passed": match
                    })
                    if match:
                        passed += 1
                    else:
                        errors.append(f"Test case {tc}: expected {expected}, got {output}")

                except subprocess.TimeoutExpired:
                    test_results.append({
                        "input": input_args,
                        "passed": False,
                        "error": f"Timed out after {timeout_s}s"
                    })
                    errors.append(f"Test case {tc} timed out")
                except Exception as e:
                    test_results.append({
                        "input": input_args,
                        "passed": False,
                        "error": str(e)
                    })
                    errors.append(str(e))

        score = int((passed / total) * 100) if total > 0 else 0

        return {
            "score": score,
            "passed": score >= self.task.get("pass_threshold", 60),
            "details": f"{passed}/{total} test cases passed" + (f"; errors: {errors}" if errors else ""),
            "evidence": {
                "test_results": test_results,
                "errors": errors
            }
        }


register("exact_execution", ExactExecutionEvaluator)
