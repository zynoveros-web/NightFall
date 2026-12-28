# NIGHTFALL

### Defensive security operations. Built for Android. Powered by OverStudio.

NIGHTFALL is an original Termux-first security research and assessment platform. It brings engagement management, explicit target scope, specialist check modules, evidence storage, and reporting into one lightweight CLI.

[![Platform](https://img.shields.io/badge/platform-Android%20%7C%20Termux-black)](https://termux.dev/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org/)
[![License](https://img.shields.io/badge/license-MIT-red)](LICENSE)
[![Security](https://img.shields.io/badge/focus-defensive%20security-darkgreen)](SECURITY.md)

> Use only on systems, networks, and domains you own or have explicit written permission to assess.

## Why NIGHTFALL?

Most mobile security utilities are isolated commands. NIGHTFALL organizes authorized work into engagements: define scope, run specialist checks, preserve evidence, review findings, and export a report.

- **Termux-native:** no Docker, root, desktop, or local model required.
- **Scope-first:** target-facing checks require an explicit allow-list.
- **Specialist architecture:** coordinator, recon, web audit, TLS audit, Blue Cell, verifier, and reporter roles.
- **Evidence-backed:** results are stored in a local SQLite workspace.
- **Portable:** Python standard library; no mandatory pip dependencies.
- **Extensible foundation:** plugin manifests are discoverable without executing untrusted code.

## Feature map

| Area | NIGHTFALL capability |
|---|---|
| Engagements | Create and track separate assessment workspaces |
| Rules of engagement | Explicit hostname, IP, and operator-supplied CIDR scope |
| Recon | DNS resolution for approved targets |
| Web audit | HTTPS response and defensive header review |
| TLS audit | Certificate-chain validation and negotiated TLS details |
| Blue Cell | Local Android / Termux posture and route metadata |
| Evidence | SQLite findings with timestamps and source agent |
| Reports | Markdown reports with severity summaries and evidence |
| Agents | Specialist registry and workflow-oriented architecture |
| Plugins | Safe manifest discovery; no automatic plugin execution |
| CLI | Interactive terminal menu plus direct commands |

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
nightfall agents
```

Create an engagement:

```bash
nightfall engage create --name "Authorized home lab"
``

Add the exact target you are authorized to assess. Replace the example with your own lab hostname:

```bash
nightfall scope add --engagement 1 --target lab.example
``

Run the assessment:

```bash
nightfall assess --engagement 1 --target lab.example
nightfall status --engagement 1
nightfall report --engagement 1
```

Reports are saved under `~/.nightfall/reports/`. The database is stored in `~/.nightfall/nightfall.db`. Set `NIGHTFALL_HOME` to use another workspace location.

## Commands

| Command | Description |
|---|---|
| `nightfall` | Interactive terminal menu |
| `nightfall init` | Initialize workspace |
| `nightfall doctor` | Inspect local runtime and device posture |
| `nightfall agents` | List specialist modules |
| `nightfall engage create --name NAME` | Create an engagement |
| `nightfall scope add --engagement ID --target TARGET` | Add approved scope |
| `nightfall assess --engagement ID --target TARGET` | Run non-invasive checks |
| `nightfall status` | List engagements |
| `nightfall status --engagement ID` | Inspect one engagement |
| `nightfall report --engagement ID` | Export Markdown report |
| `nightfall plugins` | List plugin manifests |

## Architecture

See [Architecture](docs/ARCHITECTURE.md), [Operator Guide](docs/OPERATIONS.md), and [Plugin Contract](docs/PLUGIN_API.md).

```text
NIGHTFALL
├── Coordinator
├── Recon Agent
├── Web Audit Agent
├── TLS Audit Agent
├── Blue Cell Agent
├── Finding Verifier
├── Report Agent
└── Local Workspace (SQLite)
```

## Roadmap

- [x] Termux-first installation
- [x] Engagement and scope management
- [x] Specialist agent registry
- [x] DNS, HTTPS header, and TLS checks
- [x] Local SQLite evidence store
- [x] Markdown assessment reports
- [x] Basic CI and unit tests
- [ ] Rich terminal dashboard and progress display
- [ ] More defensive Android posture checks
- [ ] Structured CVE advisory enrichment
- [ ] Signed report bundles
- [ ] Explicitly approved plugin execution sandbox
- [ ] Optional AI provider adapter for report explanation

Roadmap items are plans, not claims of shipped functionality.

## Security boundaries

NIGHTFALL v2.0 is a non-invasive defensive platform. It does not implement autonomous exploitation, credential attacks, stealth, persistence, lateral movement, or command-and-control. Agents do not execute arbitrary shell commands. Every target assessment must pass the engagement scope gate.

See [SECURITY.md](SECURITY.md) and [Contributing](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).

---

**NIGHTFALL by OverStudio — See clearly. Secure responsibly.**
