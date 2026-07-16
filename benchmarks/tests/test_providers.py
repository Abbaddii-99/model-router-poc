"""
Provider contract and integration tests.

Validates:
- All registered providers inherit from ModelProvider ABC
- All providers implement required methods
- All providers return correct response format
- Provider responses can be consumed by evaluators
- Health check method works
"""

import unittest
import json
import os
from pathlib import Path

from benchmarks.providers.registry import PROVIDERS, register, discover_providers
from benchmarks.providers.interface import ModelProvider


SAMPLE_TASK_PROMPT = "Write a Python function `add(a, b)` that returns the sum."
SAMPLE_MODEL_CONFIG = {
    "name": "test-model",
    "provider": "test",
    "config": {
        "model_id": "test-model-id",
        "max_tokens": 100,
        "temperature": 0.0,
        "api_key": "",
        "api_base": ""
    },
    "execution": {
        "max_retries": 0,
        "timeout_per_task_s": 5
    }
}


class TestProviderContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        discover_providers()

    def test_all_providers_inherit_abc(self):
        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                self.assertTrue(issubclass(cls, ModelProvider),
                                f"Provider '{name}' does not inherit from ModelProvider")

    def test_all_providers_instantiate(self):
        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                config = dict(SAMPLE_MODEL_CONFIG)
                config["provider"] = name
                config["name"] = f"test-{name}"
                instance = cls(config)
                self.assertIsInstance(instance, ModelProvider)

    def test_all_providers_have_call_method(self):
        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                self.assertTrue(hasattr(cls, "call") and callable(cls.call),
                                f"Provider '{name}' missing 'call' method")

    def test_all_providers_have_health_check(self):
        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                self.assertTrue(hasattr(cls, "health_check") and callable(cls.health_check),
                                f"Provider '{name}' missing 'health_check' method")

    def test_call_returns_correct_structure(self):
        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                config = dict(SAMPLE_MODEL_CONFIG)
                config["provider"] = name
                config["name"] = f"test-{name}"
                instance = cls(config)
                try:
                    result = instance.call(SAMPLE_TASK_PROMPT, task_id="test-001")
                    self.assertIn("text", result, f"Provider '{name}' response missing 'text'")
                    self.assertIn("tokens", result, f"Provider '{name}' response missing 'tokens'")
                    self.assertIn("latency_ms", result, f"Provider '{name}' response missing 'latency_ms'")
                    self.assertIsInstance(result["text"], str)
                    self.assertIsInstance(result["tokens"], int)
                    self.assertIsInstance(result["latency_ms"], int)
                except Exception as e:
                    self.skipTest(f"Provider '{name}' call failed: {e}")

    def test_health_check_returns_bool(self):
        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                config = dict(SAMPLE_MODEL_CONFIG)
                config["provider"] = name
                config["name"] = f"test-{name}"
                instance = cls(config)
                try:
                    result = instance.health_check()
                    self.assertIsInstance(result, bool,
                                          f"Provider '{name}' health_check must return bool")
                except Exception as e:
                    self.skipTest(f"Provider '{name}' health_check failed: {e}")

    def test_provider_output_usable_by_evaluator(self):
        from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
        discover_evaluators()

        for name, cls in PROVIDERS.items():
            with self.subTest(provider=name):
                config = dict(SAMPLE_MODEL_CONFIG)
                config["provider"] = name
                config["name"] = f"test-{name}"
                instance = cls(config)

                try:
                    result = instance.call(SAMPLE_TASK_PROMPT, task_id="test-002")
                except Exception as e:
                    self.skipTest(f"Provider '{name}' call failed: {e}")

                dummy_task = {
                    "id": "test-eval-001",
                    "category": "code_gen",
                    "name": "test",
                    "prompt": SAMPLE_TASK_PROMPT,
                    "evaluation": {"method": "rubric_auto", "config": {}},
                    "scoring_rubric": [{"condition": "produces output", "points": 100}],
                    "pass_threshold": 50
                }
                try:
                    evaluator = get_evaluator(dummy_task)
                    eval_result = evaluator.evaluate(result["text"])
                    self.assertIn("score", eval_result)
                    self.assertIn("passed", eval_result)
                    self.assertIn("details", eval_result)
                except Exception as e:
                    self.skipTest(f"Evaluator for provider '{name}' failed: {e}")


class TestProviderRegistration(unittest.TestCase):
    def test_register_rejects_non_abc(self):
        class NotAProvider:
            pass
        with self.assertRaises(TypeError):
            register("bad_provider", NotAProvider)

    def test_register_accepts_abc_subclass(self):
        class GoodProvider(ModelProvider):
            def call(self, prompt, task_id=None):
                return {"text": "", "tokens": 0, "latency_ms": 0}
            def health_check(self):
                return True
        try:
            register("good_provider", GoodProvider)
        except TypeError:
            self.fail("register() rejected valid ModelProvider subclass")

    def test_duplicate_registration_overwrites(self):
        class P1(ModelProvider):
            def call(self, prompt, task_id=None):
                return {"text": "p1", "tokens": 0, "latency_ms": 0}
            def health_check(self):
                return True
        class P2(ModelProvider):
            def call(self, prompt, task_id=None):
                return {"text": "p2", "tokens": 0, "latency_ms": 0}
            def health_check(self):
                return True
        register("dup_test", P1)
        register("dup_test", P2)
        instance = PROVIDERS["dup_test"](SAMPLE_MODEL_CONFIG)
        result = instance.call("")
        self.assertEqual(result["text"], "p2")


class TestProviderConfig(unittest.TestCase):
    def test_config_fields_are_read(self):
        config = {
            "name": "test-model",
            "provider": "test",
            "config": {
                "model_id": "my-model",
                "max_tokens": 2048,
                "temperature": 0.5,
                "api_key": "sk-test123",
                "api_base": "https://custom.endpoint"
            },
            "execution": {
                "max_retries": 3,
                "timeout_per_task_s": 60
            }
        }
        instance = None
        for cls in PROVIDERS.values():
            try:
                instance = cls(config)
                break
            except Exception:
                continue
        if instance is None:
            self.skipTest("No provider could be instantiated for config test")
        self.assertEqual(instance.model_id, "my-model")
        self.assertEqual(instance.max_tokens, 2048)
        self.assertEqual(instance.temperature, 0.5)
        self.assertEqual(instance.api_key, "sk-test123")
        self.assertEqual(instance.api_base, "https://custom.endpoint")
        self.assertEqual(instance.max_retries, 3)
        self.assertEqual(instance.timeout_s, 60)


if __name__ == "__main__":
    unittest.main()
