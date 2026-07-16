import importlib
import pkgutil
import os
from benchmarks.providers.interface import ModelProvider

PROVIDERS = {}


def register(name, provider_class):
    if not issubclass(provider_class, ModelProvider):
        raise TypeError(f"Provider '{name}' must inherit from ModelProvider ABC")
    PROVIDERS[name] = provider_class


def get_provider(model_config):
    provider_name = model_config["provider"]
    if provider_name not in PROVIDERS:
        raise ValueError(f"Unknown provider: {provider_name}. Available: {list(PROVIDERS.keys())}")
    return PROVIDERS[provider_name](model_config)


def discover_providers():
    package = __import__("benchmarks.providers", fromlist=["benchmarks"])
    path = os.path.dirname(package.__file__)
    for importer, modname, ispkg in pkgutil.iter_modules([path]):
        if modname.startswith("provider_"):
            importlib.import_module(f"benchmarks.providers.{modname}")
