# NIGHTFALL AI Agent Runtime

NIGHTFALL 3.0 adds a bounded model-driven coordinator. It is inspired by multi-agent orchestration patterns in security research platforms, but is an original implementation and does not copy another project's code.

## What the AI does

The coordinator receives an operator task and the selected engagement ID. It can call a small, typed tool set:

- `get_approved_scope`: read the engagement's explicit target allow-list.
- `inspect_local_device`: inspect local Android/Termux posture.
- `inspect_local_network`: read local routes and neighbor cache.
- `assess_approved_target`: run NIGHTFALL's existing DNS, HTTPS-header, and TLS checks on an exact in-scope hostname/IP.
- `read_findings`: review stored evidence.
- `write_report`: create a Markdown report.

The model plans and sequences these tools, interprets their outputs, and writes a final summary. Tool outputs and remote page content are treated as untrusted data.

## Run it

Configure an OpenAI-compatible chat-completions model as described in [MODELS.md](MODELS.md), then:

```bash
nightfall agent --engagement 1 --task "Review my approved lab target, inspect the available evidence, and recommend defensive fixes."
```

This is planning/read-only mode. Target-facing checks are blocked unless the operator adds `--approve` for that run:

```bash
nightfall agent --engagement 1 --task "Assess the approved lab target and summarize the results." --approve
```

The model must still select the target from `get_approved_scope`; the runtime re-checks scope before every target-facing assessment. Approval does not expand scope.

## Runtime limits

- Maximum 8 model turns and 8 tool calls per run.
- No arbitrary shell, browser, raw HTTP, exploit, credential, phishing, stealth, persistence, lateral movement, or command-and-control tool.
- No tool can add or widen engagement scope.
- No background execution; the process ends when the run ends.
- Model calls require an explicitly configured provider. NIGHTFALL does not include a model or API key.
- Hosted model providers receive the task and tool results needed for the run. Do not submit confidential data unless authorized.

This is an AI-assisted defensive workflow, not a general-purpose autonomous penetration tester. Model output can be wrong; review all findings and remediation advice.
