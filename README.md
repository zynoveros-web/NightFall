# NIGHTFALL

### AI-coordinated defensive security. Built for Android. Powered by OverStudio.

NIGHTFALL is an original Termux-first defensive security platform with a built-in no-key specialist-agent team. Its deterministic coordinator routes tasks to local defensive agents, reviews evidence, and creates reports inside an explicit operator-approved scope. An optional model adapter remains available, but is not required.

[![Platform](https://img.shields.io/badge/platform-Android%20%7C%20Termux-black)](https://termux.dev/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org/)
[![License](https://img.shields.io/badge/license-MIT-red)](LICENSE)
[![Security](https://img.shields.io/badge/focus-defensive%20security-darkgreen)](SECURITY.md)

> Use only on systems, networks, and domains you own or have explicit written permission to assess.

## Why NIGHTFALL?

Most mobile security utilities are isolated commands. NIGHTFALL organizes authorized work into engagements: define scope, plan the assessment, run specialist checks, preserve evidence, review findings, and export a report.

- **Termux-native:** no Docker, root, desktop, or local model required.
- **Scope-first:** target-facing checks require an explicit allow-list.
- **Specialist architecture:** coordinator, recon, web audit, TLS audit, Blue Cell, verifier, and reporter roles.
- **Evidence-backed:** results are stored in a local SQLite workspace.
- **No-key agent team:** local Coordinator, Recon, Blue Cell, Network, Web/TLS, Verifier, and Reporter workflows run without API keys or a local language model.
- **Optional model adapter:** external model integration is disabled unless an operator configures it.
- **Bounded tools:** the AI cannot run arbitrary shell commands or widen scope; target checks require per-run operator approval.
- **Portable:** Python standard library; no mandatory pip dependencies.
- **Extensible foundation:** plugin manifests are discoverable without executing untrusted code.

## Feature map

| Area | NIGHTFALL capability |
|---|---|
| Engagements | Create and track separate assessment workspaces |
| Rules of engagement | Explicit hostname, IP, and operator-supplied CIDR scope |
| Planning | Scope-aware assessment plan before execution |
| Recon | DNS resolution for approved targets |
| Web audit | HTTPS response and defensive header review |
| TLS audit | Certificate-chain validation and negotiated TLS details |
| Blue Cell | Local Android / Termux posture, passive network cache, and optional Bluetooth discovery |
| Evidence | SQLite findings with timestamps and source agent |
| Reports | Markdown reports with severity summaries and evidence |
| Local agent team | Rule-based coordination, device/network posture, in-scope checks, finding review, and reports without API keys |
| Plugins | Safe manifest discovery; no automatic plugin execution |
| CLI | Interactive terminal menu plus direct commands |
| CI | Python unit tests and CodeQL workflow |

## Install on Termux

Install Termux from a trusted distribution source. Open it and run:

```bash
pkg update -y
pkg install -y git python
git clone https://github.com/zynoveros-web/NightFall.git
cd NightFall
chmod +x install.sh
./install.sh
source ~/.bashrc
nightfall
```

## Quick start

Initialize the local workspace:

```bash
nightfall init
nightfall doctor
nightfall network
nightfall bluetooth
nightfall agents
```

Create an engagement:

```bash
nightfall engage create --name "Authorized home lab"
```

Add the exact target you are authorized to assess. Replace the example with your own lab hostname:

```bash
nightfall scope add --engagement 1 --target lab.example
```

Review the planned checks, then run the assessment:

```bash
nightfall plan --engagement 1
nightfall assess --engagement 1 --target lab.example
nightfall status --engagement 1
nightfall report --engagement 1
```

Reports are saved under ~/.nightfall/reports/. The database is stored in ~/.nightfall/nightfall.db. Set NIGHTFALL_HOME to use another workspace location.

## Commands

| Command | Description |
|---|---|
| nightfall | Interactive terminal menu |
| nightfall init | Initialize workspace |
| nightfall doctor | Inspect local runtime and device posture |
| nightfall network | Read local routes and neighbor cache (passive only) |
| nightfall bluetooth | Discover nearby Bluetooth devices through optional Termux:API |
| nightfall agents | List specialist modules |
| nightfall update | Check GitHub and apply a safe fast-forward update |
| nightfall engage create --name NAME | Create an engagement |
| nightfall scope add --engagement ID --target TARGET | Add approved scope |
| nightfall plan --engagement ID | Preview assessment workflow |
| nightfall assess --engagement ID --target TARGET | Run non-invasive checks |
| nightfall status | List engagements |
| nightfall status --engagement ID | Inspect one engagement |
| nightfall report --engagement ID | Export Markdown report |
| nightfall models | Inspect optional model configuration |
| nightfall explain --engagement ID | Preview AI analysis data; no request sent |
| nightfall explain --engagement ID --send | Explicitly send finding metadata for AI explanation |
| nightfall agent --engagement ID --task TEXT | Run AI coordinator in read-only/planning mode |
| nightfall agent --engagement ID --task TEXT --approve | Allow in-scope non-invasive target checks for this run |
| nightfall plugins | List plugin manifests |

## Local agent team (no API key)

NIGHTFALL runs deterministic local agents by default. No account, API key, subscription, or local language model is required. Ask the coordinator to route a task:

```bash
nightfall agent --engagement 1 --task "Inspect my engagement, review current findings, and recommend defensive improvements."
```

Local workflows are read-only by default. To authorize the existing non-invasive checks against targets already in the engagement allow-list for this run, add `--approve`:

```bash
nightfall agent --engagement 1 --task "Assess the approved lab target, review evidence, and write a report." --approve
```

The coordinator cannot add scope or run arbitrary shell commands. Target checks require explicit per-run approval and remain limited to the engagement allow-list. These built-in agents use predefined logic; they are not a generative AI brain. Remote model mode is disabled by default and requires setting NIGHTFALL_ENABLE_REMOTE_AI=1 as well as configuring a provider. See [AI Agent Runtime](docs/AI_AGENTS.md).

## Automatic GitHub updates

On each NIGHTFALL launch, the updater checks the `main` branch when the installation is a Git clone and a network connection is available. If GitHub has a newer revision, NIGHTFALL warns the operator, refuses to overwrite uncommitted local edits, performs a `git pull --ff-only`, then replaces the old CLI process with the updated version before continuing the requested command. It never kills other NIGHTFALL sessions. Disable automatic checks with `export NIGHTFALL_AUTO_UPDATE=0`; run `nightfall update` for a manual check. Updates are sourced from this repository, so use only a trusted installation.

## Optional AI explanations

Core NIGHTFALL works without AI. To enable report explanations, configure an OpenAI-compatible endpoint using environment variables:

```bash
export NIGHTFALL_LLM_BASE_URL="https://api.openai.com/v1"
export NIGHTFALL_LLM_MODEL="your-model-name"
export NIGHTFALL_LLM_API_KEY="your-api-key"
nightfall models
nightfall explain --engagement 1
nightfall explain --engagement 1 --send
```

The --send flag is required before any finding data leaves the device. Only target names, severity labels, finding titles, and descriptions are sent; raw evidence is excluded. Provider privacy and retention terms apply. Never send confidential client data unless authorized.

See [Model Providers](docs/MODELS.md).

## Architecture

See [AI Agent Runtime](docs/AI_AGENTS.md), [Architecture](docs/ARCHITECTURE.md), [Operator Guide](docs/OPERATIONS.md), and [Plugin Contract](docs/PLUGIN_API.md).

```text
NIGHTFALL
├── Coordinator
├── Recon Agent
├── Web Audit Agent
├── TLS Audit Agent
├── Blue Cell Agent
├── Finding Verifier
├── Report Agent
├── Optional Model Adapter
└── Local Workspace (SQLite)
```

## Roadmap

- [x] Termux-first installation
- [x] Engagement and scope management
- [x] Specialist module registry
- [x] DNS, HTTPS header, and TLS checks
- [x] Local SQLite evidence store
- [x] Markdown assessment reports
- [x] Optional OpenAI-compatible report explanations
- [x] CI tests and CodeQL workflow
- [ ] Rich terminal dashboard and progress display
- [ ] More defensive Android posture checks
- [ ] Structured CVE advisory enrichment
- [ ] Signed report bundles
- [ ] Explicitly approved plugin execution sandbox

Roadmap items are plans, not claims of shipped functionality.

## Security boundaries

NIGHTFALL v3.0 is an AI-assisted, non-invasive defensive platform. It does not implement autonomous exploitation, credential attacks, stealth, persistence, lateral movement, or command-and-control. Agents do not execute arbitrary shell commands. Every target assessment must pass the engagement scope gate. HTTP redirects are not followed by the web audit module.

See [SECURITY.md](SECURITY.md) and [Contributing](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).

---

**NIGHTFALL 3.1 by OverStudio — Think clearly. Secure responsibly.**
