from benchmarks.providers.registry import register
from benchmarks.providers.interface import ModelProvider
import time
import json
import os


class FileProvider(ModelProvider):
    def __init__(self, model_config):
        super().__init__(model_config)
        responses_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), "model_responses.json")
        self.responses = {}
        if os.path.exists(responses_file):
            with open(responses_file) as f:
                for entry in json.load(f):
                    self.responses[entry["id"]] = entry.get("response", "")

    def call(self, prompt, task_id=None):
        for attempt in range(1 + self.max_retries):
            try:
                start = time.time()
                if int(time.time() - start) > self.timeout_s:
                    raise TimeoutError(f"Exceeded timeout of {self.timeout_s}s")
                text = self.responses.get(task_id, "")
                if not text and task_id:
                    text = f"[Missing response for {task_id}]"
                elapsed = int((time.time() - start) * 1000)
                return {
                    "text": text,
                    "tokens": self._count_tokens(text),
                    "latency_ms": elapsed
                }
            except Exception as e:
                if attempt < self.max_retries:
                    time.sleep(1 * (attempt + 1))
                else:
                    raise

    def health_check(self):
        return len(self.responses) > 0


register("file_provider", FileProvider)
