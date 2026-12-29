---
name: "switchboard"
description: "Use the EMBL-EBI managed AI gateway (PoC LiteLLM proxy at poc-ai-gateway.ebi.ac.uk): API calls, model choice, keys, budgets, OpenCode/VS Code setup, and error troubleshooting."
---

# switchboard: the EMBL-EBI managed AI gateway

The managed AI gateway (also called the "On-premises AI platform", Version 0.1) is a LiteLLM proxy run by ITS. It signs users in with EMBL SSO, applies budgets and rate limits, and routes each request to a model on EMBL-EBI GPUs, Google Cloud, AWS Bedrock, or EMBL Heidelberg. It speaks the OpenAI API, so any OpenAI client works once pointed at it.

This is a trial service, not production. Models, limits and URLs can change, so treat everything below as a snapshot from 27 Nov 2026 and check the live gateway before relying on a model id or price.

## Fixed values

| What | Value |
|---|---|
| API base URL | `https://poc-ai-gateway.ebi.ac.uk/v1` |
| Gateway UI (keys, usage) | `https://poc-ai-gateway.ebi.ac.uk/ui/` |
| Web chat (Open WebUI, no key needed) | `https://chat.poc-ai-gateway.ebi.ac.uk/` |
| SSO used during the PoC | EMBL SSO test instance, `auth.ktest.embl.de` |
| Key env var used in examples | `LITELLM_API_KEY` |
| Auth header | `Authorization: Bearer $LITELLM_API_KEY` |

## Rules to follow every time

1. Read the key from the environment (`LITELLM_API_KEY`, or `OPENAI_API_KEY` for tools that expect that name). Never print a key, write it into code, a notebook, Git, or a chat reply. If the variable is unset, ask the user to export it rather than asking them to paste the key.
2. Start by listing models with the user's own key. The table in this skill goes stale, and a key may be limited to a team's models.
3. Check the data category before sending anything. All models may be used with data categorised as public, for testing and evaluation. Production use requires compliance with the EMBL GenAI Guidelines on the intranet (and Internal Policies 68, 54, 51, the data categorisation guideline and the Code of Conduct). If the data is not clearly public, stop and tell the user to confirm with the relevant EMBL office; do not decide for them that an on-premises model makes it acceptable.
4. Mind the budget. The default account has a fixed $10 cap, so estimate cost before any batch job and prefer a cheap model for bulk work.
5. You cannot do the SSO login, 2FA enrolment or key creation for the user. Give them the steps and wait.

## First-time setup (the user does this)

1. Open `https://poc-ai-gateway.ebi.ac.uk/`. It redirects to the test SSO instance, which is separate from the production SSO used by Workday or ServiceNow.
2. Register an account on the test instance and enrol a new 2FA device when prompted. The production 2FA does not carry over.
3. Finish the login. The gateway account now exists with a fixed $10 budget.

## Creating a virtual key (the user does this)

In `https://poc-ai-gateway.ebi.ac.uk/ui/`, open Virtual Keys and click Create New Key, then fill in:

- Owned By: You
- Team: the project team, so usage counts against the team budget
- Key Name: what the key is for (project or tool)
- Models: All Team Models (with a team), or empty to allow all models
- Key Type: AI APIs for API and OpenCode use; Full Access for the VS Code extension

The key starts with `sk-` and is shown once. It belongs in a password manager or secret store. If it leaks, delete it in the UI and create another. Recommend one key per tool so spend can be tracked and a key revoked on its own.

## Calling the API

List the models the key can use:

```bash
curl -s https://poc-ai-gateway.ebi.ac.uk/v1/models \
  -H "Authorization: Bearer $LITELLM_API_KEY"
```

Chat completion:

```bash
curl -s https://poc-ai-gateway.ebi.ac.uk/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "<model-id>", "messages": [{"role": "user", "content": "Hello"}]}'
```

Python, with the `openai` package:

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://poc-ai-gateway.ebi.ac.uk/v1",
    api_key=os.environ["LITELLM_API_KEY"],
)

response = client.chat.completions.create(
    model="<model-id>",
    messages=[{"role": "user", "content": "Hello"}],
)
print(response.choices[0].message.content)
```

Tools and SDKs that read the standard variables can be configured without code changes:

```bash
export OPENAI_BASE_URL="https://poc-ai-gateway.ebi.ac.uk/v1"
export OPENAI_API_KEY="$LITELLM_API_KEY"
```

Other routes: `/v1/model/info` returns context limits, pricing and reasoning variants. The ITS guide documents only `/v1/models`, `/v1/chat/completions` and `/v1/model/info`. Embedding models are listed, so the standard OpenAI route `/v1/embeddings` (`client.embeddings.create`) is the expected way to call them, but confirm it works before building on it.

## Models (snapshot, 27 Nov 2026; prices in USD per 1M tokens)

| Model id | Served by | Input | Output |
|---|---|---|---|
| `embl-ebi/deepseek-v4.1-flash` (also `-fast`, `-max`) | EMBL-EBI GPUs (vLLM) | 0.09 | 0.18 |
| `embl-ebi/glm-5.3` (also `-fast`, `-max`) | EMBL-EBI GPUs (vLLM) | 0.92 | 3.00 |
| `gemini-3.8-flash-eu`, `gemini-3.8-flash-global` | Google Cloud | 0.75 | 3.75 |
| `vertex_ai/gemini-4-argon-eu`, `-global` | Google Cloud | 2.00 | 10.00 |
| `vertex_ai/claude-sonnet-5-5-eu`, `-global` | Google Cloud | 2.00 | 10.00 |
| `vertex_ai/claude-opus-5-5-eu`, `-global` | Google Cloud | 4.00 | 20.00 |
| `gemini-embedding-001` (embeddings) | Google Cloud | 0.15 | 0.00 |
| `vertex_ai/deepseek-ai/deepseek-v4.1-flash-maas` | Google Cloud | 0.30 | 1.20 |
| `vertex_ai/google/gemma-4-26b-a4b-it-maas` | Google Cloud | 0.15 | 0.60 |
| `bedrock/eu-north-1/deepseek.v3.2` | AWS Bedrock | 0.74 | 2.22 |
| `qwen.qwen3-coder-480b-a35b-v1:0` | AWS Bedrock | 0.45 | 1.80 |
| `global.anthropic.claude-sonnet-5-5` | AWS Bedrock | 2.00 | 10.00 |
| `global.anthropic.claude-opus-5-5` | AWS Bedrock | 4.00 | 20.00 |
| `zai-org/GLM-5.3` | EMBL Heidelberg (Refract) | 0.92 | 3.17 |
| `zai-org/GLM-5.3-Flash` | EMBL Heidelberg (Refract) | 0.15 | 0.50 |
| `openai/DeepSeek-V4-Flash-0731` | EMBL Heidelberg (Refract) | 0.09 | 0.18 |
| `openai/BGE-M3` (embeddings) | EMBL Heidelberg (Refract) | 0.02 | 0.00 |

ITS pays the real bill, but usage is still deducted from the user's budget at these prices.

Reading the ids:

- `-eu` and `-global` name the Google Cloud endpoint the request goes to (Europe or worldwide). Prefer `-eu` unless the user has a reason to use the global endpoint.
- `-fast` and `-max` are the same model with different reasoning settings. `-fast` does little or no thinking and suits simple tasks and batch jobs. The plain id is balanced and right for most work. `-max` reasons most, for hard problems, and is slower. Thinking is billed as output tokens, so `-max` costs more per request at the same listed price.
- EMBL Heidelberg (Refract) models are limited to 20 requests per minute. Throttle or pick another host for batch work.

Choosing a model:

- Bulk, simple or budget-limited work: `embl-ebi/deepseek-v4.1-flash-fast`.
- General work kept on EMBL-EBI hardware: `embl-ebi/glm-5.3`.
- Hardest reasoning or coding: the Claude Opus, Claude Sonnet or Gemini 4 Argon ids, at 20 to 100 times the price of the cheapest model.
- Embeddings: `openai/BGE-M3` (cheapest, rate limited) or `gemini-embedding-001`.

Cost estimate: `(input_tokens x input_price + output_tokens x output_price) / 1,000,000`. State the estimate to the user before a batch run, and compare it with the remaining budget shown under Usage in the UI.

## Budgets and access

| Access level | How to get it | Budget |
|---|---|---|
| Default | Log in to the gateway once | $10 fixed cap |
| Requested | Approved access request | $1,000 per month per user |
| Project team | Set up by ITS with an approved request | $5,000 per month, shared by the team |

Project teams are named `embl-ebi-ai-gateway-prj-<team>-<project>`. When a budget runs out, requests are rejected until it resets or is raised.

To request more: log in to the gateway at least once first, so the account exists. Access is prioritised for the five strategic AI pilots (Karenina benchmarking framework; Common guidelines on MPC; AI-assisted biocuration: standard set of entities from EPMC; Population of the BioAI repository; Europe PMC conversational interface). For a pilot, contact ITS via ServiceNow and name the project. For any other use case, the user first agrees it with their Section Head and GTL, then uses the ServiceNow Get IT Help form and references "On-premises AI platform".

## Client setup

Generic OpenAI-compatible tools need three values: the base URL above, the virtual key, and a model id from `/v1/models`.

OpenCode Desktop (the recommended client for using a ChatGPT Enterprise licence beside the gateway): install the desktop client and CLI from opencode.ai, then create or edit `~/.config/opencode/opencode.json` and restart OpenCode Desktop. The plugin reads `/v1/models` and `/v1/model/info` at startup, so models appear under "LiteLLM (proxy)" without being registered by hand.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": ["opencode-plugin-litellm@latest"],
  "providers": {
    "litellm": {
      "name": "LiteLLM (proxy)",
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": {
        "baseURL": "https://poc-ai-gateway.ebi.ac.uk/v1",
        "apiKey": "<the user's own sk- key>"
      }
    }
  }
}
```

This file holds the key in plain text. Leave the placeholder for the user to fill in, and remind them not to commit or share the file. To add ChatGPT in the same client: Settings, Providers, Connect in the OpenAI row, choose ChatGPT Pro/Plus (Browser), sign in through EMBL SSO and select the EBI workspace.

VS Code: the LiteLLM extension is built from source and installed as a local `.vsix`. It needs Git, Node.js with npm, and `code` on the PATH, plus a key of type Full Access.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/BerriAI/litellm.git
cd litellm
git sparse-checkout set vscode-extension
cd vscode-extension
npm ci && npm run package
code --install-extension litellm-vscode-*.vsix
```

Then in the command palette run "Chat: Manage Language Models", click Add Models, select LiteLLM, and enter a group name, the URL `https://poc-ai-gateway.ebi.ac.uk` with no `/v1`, and the key. Gateway models appear in the chat model selector under Other Models. "LiteLLM: Refresh Models" updates a stale list.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Cannot log in with the usual EMBL account | The trial uses the SSO test instance. Register there and enrol a new 2FA device. |
| 401 or authentication error | Key missing, mistyped or deleted. Check that `LITELLM_API_KEY` is set and the header is `Authorization: Bearer ...`, or create a new key. |
| Invalid model, or model not allowed | Wrong id, or the key is not allowed that model. Call `/v1/models` with the same key and copy the id exactly, prefix included. |
| Budget exceeded | User, key or team budget is used up. Check Usage in the UI, or request more access. |
| 429 or rate limit | Too many requests. Wait and retry with backoff; Heidelberg models allow 20 requests per minute. |
| Slow responses or timeouts | Shared trial capacity. Retry, or try another model. |
| Gateway models missing in OpenCode | Check `baseURL` and `apiKey` in `opencode.json`, then restart OpenCode Desktop. |
| Gateway models missing in VS Code | The URL must have no `/v1` and the key type must be Full Access. Then run "LiteLLM: Refresh Models". |

For anything else, the user raises it through the ServiceNow Get IT Help form, referencing "On-premises AI platform".