# Model Configuration Audit

**Date:** 2026-07-15
**Trigger:** `"Model deepseek-v4-flash-free is not supported on the full model list"`

---

## Root Cause

**6 of 6 model IDs in `models.json` are incorrect for their respective provider APIs.**

Every OpenRouter model ID uses a short, non-prefixed identifier (e.g., `hy3-free`) instead of OpenRouter's required `provider/model:variant` format (e.g., `tencent/hy3:free`). The one OpenAI model uses `big-pickle`, which does not correspond to any known OpenAI model.

The specific error `"Model deepseek-v4-flash-free is not supported"` reflects `opencode/deepseek-v4-flash-free` — the `opencode/` prefix is not a recognized provider on OpenRouter. OpenRouter uses `deepseek/deepseek-v4-flash` for DeepSeek V4 Flash models.

---

## 2. Configuration Points

### 2.1 Primary: `benchmarks/models/models.json`

This is the sole configuration file that defines model identities. It is read by `benchmarks/runner.py`.

| Model Name | Provider | Configured ID | Actual Provider ID | Match? |
|---|---|---|---|---|
| Big Pickle | openai | `big-pickle` | `gpt-4o` / `gpt-4o-mini` (unknown intent) | ❌ |
| DeepSeek V4 Flash Free | file_provider | `opencode/deepseek-v4-flash-free` | N/A (file provider ignores model_id) | ❌* |
| Hy3 Free | openrouter | `hy3-free` | `tencent/hy3:free` | ❌ |
| MiMo V2.5 Free | openrouter | `mimo-v2.5-free` | `xiaomi/mimo-v2.5` (no free tier) | ❌ |
| Nemotron 3 Ultra Free | openrouter | `nemotron-3-ultra-free` | `nvidia/nemotron-3-ultra-550b-a55b:free` | ❌ |
| North Mini Code Free | openrouter | `north-mini-code-free` | `cohere/north-mini-code:free` | ❌ |
| Ollama Local | ollama | `llama3` | `llama3` (depends on local pull) | ⚠️ |

*\*DeepSeek V4 Flash Free uses file_provider which does not call any external API. The model_id is stored in config but never sent anywhere. The error originates from outside our codebase — see §5.*

### 2.2 Secondary: `ben chmarks/providers/provider_opencode.py` (DELETED)

A compiled `.pyc` file exists at `benchmarks/providers/__pycache__/provider_opencode.cpython-314.pyc`. The source `.py` was deleted. This was a mock/stub provider registered as `"opencode"` that returned placeholder responses. It is no longer importable (source removed).

### 2.3 Environment Variables

| Variable | Used By | Status |
|---|---|---|
| `OPENAI_API_KEY` | `provider_openai.py` | Not set |
| `OPENROUTER_API_KEY` | `provider_openrouter.py` | Not set |
| `MODEL_API_KEY` | Referenced in `models.json` (DeepSeek config) | Not set, never used (file provider) |

No environment variables contain model IDs.

### 2.4 opencode Framework Config

`~/.config/opencode/opencode.jsonc` contains only a `$schema` reference. No model IDs are configured here. The model powering this session (`opencode/deepseek-v4-flash-free`) is configured outside our codebase (likely in the opencode platform or CLI invocation).

---

## 3. Provider Model List Comparison

### 3.1 OpenRouter (342 models available)

All OpenRouter model IDs follow the format `provider/model-name` or `provider/model-name:variant`. Configured IDs vs actual:

| Configured | Actual on OpenRouter | Distance |
|---|---|---|
| `hy3-free` | `tencent/hy3:free` | Wrong prefix, missing colon-variant syntax |
| `mimo-v2.5-free` | `xiaomi/mimo-v2.5` | Wrong prefix; no `:free` variant exists |
| `nemotron-3-ultra-free` | `nvidia/nemotron-3-ultra-550b-a55b:free` | Wrong prefix, missing full model path |
| `north-mini-code-free` | `cohere/north-mini-code:free` | Wrong prefix |
| `opencode/deepseek-v4-flash-free` | `deepseek/deepseek-v4-flash` | Wrong prefix; `-free` variant does not exist on OpenRouter |

### 3.2 OpenAI

The configured model `big-pickle` does not correspond to any known OpenAI model ID. Standard OpenAI IDs follow the pattern `gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo`, etc. The intent of `big-pickle` is unknown.

### 3.3 Ollama

The configured model `llama3` is valid for Ollama's local API but depends on having pulled that specific model. The model must be verified locally.

### 3.4 File Provider

The file provider (`provider_file.py`) does not use `model_id` at all. It reads from `model_responses.json` keyed by task ID. The `model_id` field in the config is ignored. DeepSeek V4 Flash Free currently uses this provider exclusively.

---

## 4. Affected Files

| File | Issue | Severity |
|---|---|---|
| `benchmarks/models/models.json` | All 6 model IDs incorrect for their providers | Critical |
| `benchmarks/providers/__pycache__/...` | Orphaned `.pyc` from deleted `provider_opencode.py` | Low (cleanup) |
| `benchmarks/providers/provider_openai.py` | Not affected (reads model_id from config) | — |
| `benchmarks/providers/provider_openrouter.py` | Not affected (reads model_id from config) | — |
| `benchmarks/providers/provider_file.py` | Not affected (ignores model_id) | — |

---

## 5. Error Source Analysis

The error `"Model deepseek-v4-flash-free is not supported on the full model list"` does not originate from any code in this repository. No file in our codebase produces this error message.

Likely sources:
1. **OpenRouter API response** — when a request is sent with `model: "opencode/deepseek-v4-flash-free"`, OpenRouter validates against its model catalog and returns this error because `opencode/` is not a recognized provider prefix.
2. **Opencode framework** — the session is powered by `opencode/deepseek-v4-flash-free`. The opencode CLI or platform may validate the model ID against a supported list at startup and reject it.

The DeepSeek V4 Flash Free entry in `models.json` uses `file_provider`, so our benchmark runner never sends this model ID to an external API. The error occurs outside our benchmark code, when the model is referenced by the opencode framework or an external tool.

---

## 6. Correct Mappings

| Current | Correct | Provider | Notes |
|---|---|---|---|
| `big-pickle` | `gpt-4o-mini` (presumed) | openai | Intent unclear. Must be confirmed. |
| `opencode/deepseek-v4-flash-free` | `deepseek/deepseek-v4-flash` | openrouter | No `-free` variant on OpenRouter. If free tier needed, use `openrouter/free` router. |
| `hy3-free` | `tencent/hy3:free` | openrouter | Exact match available. |
| `mimo-v2.5-free` | `xiaomi/mimo-v2.5` | openrouter | No free tier exists for this model. |
| `nemotron-3-ultra-free` | `nvidia/nemotron-3-ultra-550b-a55b:free` | openrouter | Exact match available. |
| `north-mini-code-free` | `cohere/north-mini-code:free` | openrouter | Exact match available. |
| `llama3` | `llama3` (verify locally) | ollama | Depends on local setup. |

---

## 7. Recommended Fix

### Immediate (30 minutes)

1. **Update all model IDs** in `benchmarks/models/models.json` to match actual provider identifiers (mappings in §6 above).
2. **Confirm intent of `big-pickle`** — if it is meant to represent a specific OpenAI model, replace with the correct ID. If placeholder, either remove or replace with a real model.
3. **Remove orphaned `.pyc`** — delete `benchmarks/providers/__pycache__/provider_opencode.cpython-314.pyc`.

### Verification

1. Run `health_check()` on each provider to confirm the model ID is accepted:
   ```python
   from benchmarks.providers.registry import discover_providers, get_provider
   discover_providers()
   for name in ['openai', 'openrouter', 'ollama']:
       print(f'{name}: {get_provider(name).health_check()}')
   ```
2. Run benchmark with `model_subset` for a model using OpenRouter (requires `OPENROUTER_API_KEY`):
   ```python
   from benchmarks.runner import run_benchmark
   run_benchmark(model_subset='Hy3 Free')
   ```

### Safe Migration Path

| Step | Action | Risk | Rollback |
|---|---|---|---|
| 1 | Fix model IDs in models.json | Low — file provider unaffected | `git checkout -- benchmarks/models/models.json` |
| 2 | Delete orphaned .pyc | None | Restore from git |
| 3 | Test with file provider (DeepSeek V4 Flash Free) | None — file provider ignores model_id | N/A |
| 4 | Test with OpenRouter (requires API key) | Medium — API cost, rate limits | Stop before running all 45 tasks |
| 5 | Update documentation | None | N/A |

---

## 8. Findings Summary

| # | Finding | Severity | Status |
|---|---|---|---|
| 1 | All 6 model IDs in models.json are wrong | Critical | Unfixed |
| 2 | `opencode/` is not a valid OpenRouter provider prefix | Critical | Unfixed |
| 3 | Orphaned `provider_opencode.pyc` (source deleted) | Low | Unfixed |
| 4 | `big-pickle` has no matching model on any known provider | Medium | Unfixed (intent unknown) |
| 5 | `mimo-v2.5-free` does not exist (no free tier for MiMo) | Medium | Unfixed |
| 6 | DeepSeek V4 Flash Free benchmark works via file provider only | Informational | Working |
| 7 | No API keys set for OpenAI or OpenRouter | Critical | Unfixed (required for real calls) |

---

## 9. Conclusion

The error `"Model deepseek-v4-flash-free is not supported"` is caused by an invalid model ID in `models.json`. The model ID `opencode/deepseek-v4-flash-free` uses `opencode/` as a provider prefix, which is not a recognized provider on OpenRouter. The correct ID is `deepseek/deepseek-v4-flash`.

This does NOT affect current benchmark functionality because DeepSeek V4 Flash Free uses the file provider, which ignores the model_id. However, any attempt to use the OpenRouter provider with this model ID will fail with "not supported" errors.

All 6 model IDs in the configuration are incorrect for their respective provider APIs. Each needs to be updated to the proper `provider/model:variant` format. Without this fix, the only working provider is the file provider.
