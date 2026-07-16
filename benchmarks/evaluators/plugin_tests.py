from benchmarks.evaluators.registry import register
import subprocess
import tempfile
import os
import pwd

NOBODY_UID = pwd.getpwnam("nobody").pw_uid


def _drop_privs():
    try:
        os.setuid(NOBODY_UID)
    except (PermissionError, OSError):
        pass


class TestExecutionEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output):
        reference_code = self.config.get("reference_code", "")
        timeout_s = self.config.get("timeout_s", 30)
        errors = []

        with tempfile.TemporaryDirectory() as tmpdir:
            ref_path = os.path.join(tmpdir, "reference.py")
            test_path = os.path.join(tmpdir, "test_runner.py")

            with open(ref_path, "w") as f:
                f.write(reference_code)
            with open(test_path, "w") as f:
                f.write(model_output)

            result = subprocess.run(
                ["python3", "-m", "pytest", test_path, "-v", "--tb=short"],
                capture_output=True, text=True, timeout=timeout_s, cwd=tmpdir,
                preexec_fn=_drop_privs
            )

            output = result.stdout + result.stderr
            passed_count = output.count("PASSED")
            failed_count = output.count("FAILED")
            total = passed_count + failed_count

            if result.returncode != 0:
                errors.append(result.stderr.strip()[:500])

            score = int((passed_count / total) * 100) if total > 0 else 0

            return {
                "score": score,
                "passed": score >= self.task.get("pass_threshold", 60),
                "details": f"{passed_count}/{total} tests passed" + (f"; errors: {errors}" if errors else ""),
                "evidence": {
                    "passed": passed_count,
                    "failed": failed_count,
                    "total": total,
                    "output": output[:1000],
                    "errors": errors
                }
            }


register("test_execution", TestExecutionEvaluator)
