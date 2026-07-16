from benchmarks.evaluators.registry import register
import subprocess
import tempfile
import os


class CompileEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output):
        language = self.config.get("language", "python")
        timeout_s = self.config.get("timeout_s", 30)
        errors = []

        with tempfile.TemporaryDirectory() as tmpdir:
            if language == "python":
                filepath = os.path.join(tmpdir, "check.py")
                with open(filepath, "w") as f:
                    f.write(model_output)
                result = subprocess.run(
                    ["python3", "-c", f"import py_compile; py_compile.compile('{filepath}', doraise=True)"],
                    capture_output=True, text=True, timeout=timeout_s
                )
                if result.returncode != 0:
                    errors.append(result.stderr.strip())
            elif language == "yaml":
                try:
                    import yaml
                    yaml.safe_load(model_output)
                except ImportError:
                    errors.append("yaml module not installed (install with: pip install pyyaml)")
                except Exception as e:
                    errors.append(str(e))
            elif language == "json":
                import json
                try:
                    json.loads(model_output)
                except json.JSONDecodeError as e:
                    errors.append(str(e))
            else:
                errors.append(f"Unsupported language: {language}")

        score = 100 if not errors else 0

        return {
            "score": score,
            "passed": score >= self.task.get("pass_threshold", 60),
            "details": "Compiles/parses successfully" if not errors else f"Errors: {'; '.join(errors)}",
            "evidence": {
                "language": language,
                "errors": errors
            }
        }


register("compile_check", CompileEvaluator)
