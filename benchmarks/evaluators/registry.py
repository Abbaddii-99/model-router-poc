import importlib
import pkgutil
import os

EVALUATORS = {}


def register(name, plugin_class):
    EVALUATORS[name] = plugin_class


def get_evaluator(task):
    method = task["evaluation"]["method"]
    if method not in EVALUATORS:
        raise ValueError(f"Unknown evaluator method: {method}. Available: {list(EVALUATORS.keys())}")
    return EVALUATORS[method](task)


def discover_evaluators():
    package = __import__("benchmarks.evaluators", fromlist=["benchmarks"])
    path = os.path.dirname(package.__file__)
    for importer, modname, ispkg in pkgutil.iter_modules([path]):
        if modname.startswith("plugin_"):
            importlib.import_module(f"benchmarks.evaluators.{modname}")
