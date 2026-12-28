# NIGHTFALL Architecture

NIGHTFALL is an original Termux-first defensive security operations platform.

## Components

| Component | Responsibility |
|---|---|
| CLI | Interactive shell and commands |
| Coordinator | Orders scope-aware workflow stages |
| Recon Agent | DNS resolution and endpoint metadata |
| Web Audit Agent | Defensive HTTP response-header review |
| TLS Audit Agent | Certificate and protocol validation |
| Blue Cell Agent | Local Android / Termux posture |
| Verifier | Evidence completeness and uncertainty |
| Reporter | Markdown assessment reports |
| Workspace | SQLite engagements, scope, findings, evidence |
| Plugin inventory | Discovers manifests without executing code |

## Engagement lifecycle

1. Initialize a local workspace.
2. Create an engagement.
3. Add exact approved hostnames, IPs, or explicitly authorized CIDR ranges.
4. Run non-invasive checks only against an in-scope target.
5. Store each result and evidence in SQLite.
6. Generate a Markdown report.

## Trust boundaries

- The operator is responsible for authorization.
- A scope gate runs before target-facing checks.
- No arbitrary shell execution is exposed to agents.
- No exploit execution, credential collection, persistence, stealth, or C2 is included.
- Plugin code is not automatically imported or run.
- Reports distinguish observed facts from possible concerns.

Default workspace: ~/.nightfall/. Set NIGHTFALL_HOME to move it.
