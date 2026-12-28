# NIGHTFALL Agent Runtime

NIGHTFALL 3.1 includes a built-in deterministic specialist-agent team that runs without an API key, hosted model, or local language model. It uses fixed defensive workflows and local evidence; it is not a generative AI brain.

## Local agents

- **Coordinator:** routes a task to the relevant specialist workflows.
- **Blue Cell:** inspects local Android/Termux posture.
- **Network:** reads local routes and neighbor-cache information.
- **Bluetooth:** optionally discovers nearby devices through Termux:API.
- **Recon / Web / TLS:** run existing non-invasive DNS, HTTPS-header, and TLS checks on explicitly approved engagement targets.
- **Finding Verifier:** displays stored evidence and its completeness status.
- **Report Agent:** generates a Markdown report from the local engagement database.

## Run it without an API key

    nightfall agents
    nightfall engage create --name "My authorized lab"
    nightfall agent --engagement 1 --task "Review device posture, network, and existing findings."

To run target-facing checks, add the exact authorized target to the engagement and explicitly approve the run:

    nightfall scope add --engagement 1 --target lab.example
    nightfall agent --engagement 1 --task "Run a full review of approved targets." --approve

The target checks remain limited to the allow-list. Approval does not add scope.

## Optional model adapter

An OpenAI-compatible model adapter remains available only as an explicit opt-in. It is disabled by default even if provider settings exist; set NIGHTFALL_ENABLE_REMOTE_AI=1 to opt in. Without that explicit flag, NIGHTFALL always uses local deterministic agents.

## Safety and limits

- No arbitrary shell tool, exploit workflow, credential attack, phishing, stealth, persistence, lateral movement, or command-and-control.
- Target checks require explicit per-run approval and an exact engagement scope match.
- Local workflows are bounded and run in the foreground.
- Findings and reports are stored locally in SQLite and Markdown.
- Deterministic agents cannot invent new knowledge or reason like a large language model. Review all evidence and recommendations.
