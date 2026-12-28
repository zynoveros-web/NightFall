# Changelog

All notable NIGHTFALL changes are documented here.

## 2.0.0 — Platform rebuild

- Rebuilt the repository around a modular Python package for Termux.
- Added SQLite-backed engagements, explicit scope, and finding persistence.
- Added coordinator, recon, web audit, TLS audit, Blue Cell, evidence verifier, and reporter roles.
- Added non-invasive DNS, HTTPS header, and TLS certificate assessment checks.
- Added assessment planning, Markdown reports, and local device posture inspection.
- Added optional OpenAI-compatible report explanations with explicit send confirmation.
- Added plugin manifest discovery without automatic code execution.
- Added architecture, operations, model, and plugin documentation.
- Added unit tests, Python CI matrix, and CodeQL workflow.
- Hardened scope handling: CIDR entries apply to literal IP targets; HTTP redirects are not followed.

## 1.0.0

- Initial Termux CLI prototype with device, passive network, Bluetooth, DNS, HTTP header, and TLS utilities.
