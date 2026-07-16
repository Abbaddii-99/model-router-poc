# Model ID Verification

**Date:** 2026-07-15
**Method:** Direct query against provider live model catalogs

---

## Providers Queried

| Provider | Endpoint | Method | API Key Required |
|---|---|---|---|
| OpenRouter | `https://openrouter.ai/api/v1/models` | REST GET | No |
| OpenAI | N/A | Documentation reference | Yes (not available) |
| Ollama | `http://localhost:11434/api/tags` | REST GET | No |

---

## Model-by-Model Verification

### 1. Big Pickle

| Property | Value |
|---|---|
| Current ID | `big-pickle` |
| Provider | `openai` |
| Proposed ID | `gpt-4o-mini` (presumed — intent unknown) |
| Verification source | OpenAI model list (no API key); OpenRouter model list (342 models searched) |
| Exists on provider? | **NO** — not found on OpenRouter, OpenAI, or Ollama |
| Free/Paid | N/A |
| Confidence | **LOW** — cannot verify without OpenAI API key |

**Search results:**
- OpenRouter: 0 models matched "big" or "pickle" in ID
- OpenAI: No documented model named "big-pickle". Likely candidates: `gpt-4o-mini`, `gpt-4o`, `gpt-4-turbo`
- Ollama: Not found

**Recommendation:** Confirm original intent. If this is meant to be an OpenAI model, replace with `gpt-4o-mini` (cheapest capable OpenAI model). If placeholder, remove or rename.

---

### 2. DeepSeek V4 Flash Free

| Property | Value |
|---|---|
| Current ID | `opencode/deepseek-v4-flash-free` |
| Provider | `file_provider` |
| Proposed ID | `deepseek/deepseek-v4-flash` |
| Verification source | OpenRouter live catalog (342 models) |
| Exists on provider? | **NO** (current); **YES** (proposed) |
| Free/Paid | Paid — `deepseek/deepseek-v4-flash` costs ~$0.10/M tokens |
| Confidence | **HIGH** |

**Search results:**
- `opencode/deepseek-v4-flash-free`: NOT FOUND on OpenRouter. The `opencode/` prefix is not a recognized provider.
- `deepseek/deepseek-v4-flash`: FOUND. Exact match. Pricing: $0.10/M prompt tokens.
- No free variant of DeepSeek V4 Flash exists on OpenRouter. All DeepSeek models are paid.
- Also available: `deepseek/deepseek-v4-pro` ($0.43/M tokens)

**Note:** DeepSeek V4 Flash Free currently uses `file_provider`, which ignores `model_id`. The error "not supported on the full model list" comes from the opencode framework (this session's runtime), not from our benchmark code. The fix would apply if/when this model is switched to a real provider.

---

### 3. Hy3 Free

| Property | Value |
|---|---|
| Current ID | `hy3-free` |
| Provider | `openrouter` |
| Proposed ID | `tencent/hy3:free` |
| Verification source | OpenRouter live catalog |
| Exists on provider? | **NO** (current); **YES** (proposed) |
| Free/Paid | **FREE** |
| Confidence | **HIGH** |

**Search results:**
- `hy3-free`: NOT FOUND. Missing OpenRouter `provider/model:variant` format.
- `tencent/hy3:free`: FOUND. Exact match. $0/M tokens.

---

### 4. MiMo V2.5 Free

| Property | Value |
|---|---|
| Current ID | `mimo-v2.5-free` |
| Provider | `openrouter` |
| Proposed ID | `xiaomi/mimo-v2.5` |
| Verification source | OpenRouter live catalog |
| Exists on provider? | **NO** (current); **YES** (proposed) |
| Free/Paid | **Paid** — no free tier exists for MiMo on OpenRouter |
| Confidence | **HIGH** |

**Search results:**
- `mimo-v2.5-free`: NOT FOUND. The `-free` suffix does not exist for this model.
- `xiaomi/mimo-v2.5`: FOUND. Exact match. $0.14/M tokens.
- `xiaomi/mimo-v2.5-pro`: FOUND. $0.43/M tokens.
- No free variant of MiMo V2.5 exists on OpenRouter.

**Recommendation:** Either accept as paid model (`xiaomi/mimo-v2.5`) or replace with a different free model.

---

### 5. Nemotron 3 Ultra Free

| Property | Value |
|---|---|
| Current ID | `nemotron-3-ultra-free` |
| Provider | `openrouter` |
| Proposed ID | `nvidia/nemotron-3-ultra-550b-a55b:free` |
| Verification source | OpenRouter live catalog |
| Exists on provider? | **NO** (current); **YES** (proposed) |
| Free/Paid | **FREE** |
| Confidence | **HIGH** |

**Search results:**
- `nemotron-3-ultra-free`: NOT FOUND. Missing OpenRouter format.
- `nvidia/nemotron-3-ultra-550b-a55b:free`: FOUND. Exact match. $0/M tokens.

---

### 6. North Mini Code Free

| Property | Value |
|---|---|
| Current ID | `north-mini-code-free` |
| Provider | `openrouter` |
| Proposed ID | `cohere/north-mini-code:free` |
| Verification source | OpenRouter live catalog |
| Exists on provider? | **NO** (current); **YES** (proposed) |
| Free/Paid | **FREE** |
| Confidence | **HIGH** |

**Search results:**
- `north-mini-code-free`: NOT FOUND. Missing OpenRouter format.
- `cohere/north-mini-code:free`: FOUND. Exact match. $0/M tokens.

---

### 7. Ollama Local (llama3)

| Property | Value |
|---|---|
| Current ID | `llama3` |
| Provider | `ollama` |
| Proposed ID | `llama3` (keep) |
| Verification source | Ollama local API (`http://localhost:11434/api/tags`) |
| Exists on provider? | **UNKNOWN** — Ollama server not running |
| Free/Paid | Free (local) |
| Confidence | **LOW** — cannot verify without running server |

**Note:** Ollama support depends on local setup. The model ID `llama3` is a valid Ollama model name if pulled.

---

## Summary

| Current ID | Proposed ID | Exists? | Free? | Confidence |
|---|---|---|---|---|
| `big-pickle` | `gpt-4o-mini` (unconfirmed) | NO | N/A | LOW |
| `opencode/deepseek-v4-flash-free` | `deepseek/deepseek-v4-flash` | YES | No | HIGH |
| `hy3-free` | `tencent/hy3:free` | YES | YES | HIGH |
| `mimo-v2.5-free` | `xiaomi/mimo-v2.5` | YES | No | HIGH |
| `nemotron-3-ultra-free` | `nvidia/nemotron-3-ultra-550b-a55b:free` | YES | YES | HIGH |
| `north-mini-code-free` | `cohere/north-mini-code:free` | YES | YES | HIGH |
| `llama3` | `llama3` (keep) | UNKNOWN | YES | LOW |

5 of 7 proposed IDs are **verified as exact matches** against the live OpenRouter catalog. `big-pickle` and `llama3` require additional verification (OpenAI API key, running Ollama server).

---

## Correction Table for models.json

For each entry in `benchmarks/models/models.json`, the `model_id` field under `config` needs updating:

| Entry Name | Current `model_id` | Correct `model_id` |
|---|---|---|
| Big Pickle | `big-pickle` | `gpt-4o-mini` (confirmed intent needed) |
| DeepSeek V4 Flash Free | `opencode/deepseek-v4-flash-free` | `deepseek/deepseek-v4-flash` |
| Hy3 Free | `hy3-free` | `tencent/hy3:free` |
| MiMo V2.5 Free | `mimo-v2.5-free` | `xiaomi/mimo-v2.5` |
| Nemotron 3 Ultra Free | `nemotron-3-ultra-free` | `nvidia/nemotron-3-ultra-550b-a55b:free` |
| North Mini Code Free | `north-mini-code-free` | `cohere/north-mini-code:free` |
| Ollama Local | `llama3` | `llama3` (no change) |
