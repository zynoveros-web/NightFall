# Optional AI Model Providers

NIGHTFALL works without AI. Core scope management, checks, evidence storage, and reporting are local.

For optional defensive report explanations, NIGHTFALL supports OpenAI-compatible chat-completions endpoints. This includes compatible hosted providers and local endpoints that implement the same API.

## Configure

Set environment variables in your Termux shell:

    export NIGHTFALL_LLM_BASE_URL="https://api.openai.com/v1"
    export NIGHTFALL_LLM_MODEL="your-model-name"
    export NIGHTFALL_LLM_API_KEY="your-api-key"

For a local OpenAI-compatible endpoint, set the base URL to that service and omit the key only if the local service accepts unauthenticated requests.

Do not commit keys to GitHub or place them in issue reports. Prefer a private environment setup.

## Inspect configuration

    nightfall models

## Explain a report

    nightfall explain --engagement 1

This previews the data that would be sent and does not make a network request.

To explicitly send the finding titles and descriptions to the configured model:

    nightfall explain --engagement 1 --send

Only the selected engagement's finding metadata is sent. Evidence blobs and credentials are not included. The provider processes the data under its own privacy and retention terms. Never send confidential client data unless your authorization and provider terms allow it.

The model can explain and prioritize defensive remediation. It cannot launch tools or execute commands.
