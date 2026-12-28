# NIGHTFALL Plugin Contract (Preview)

Plugins are an extension point, not an execution permission.

Create ~/.nightfall/plugins/<plugin-id>/plugin.json:

    {
      "name": "Example plugin",
      "version": "0.1.0",
      "description": "A sample defensive integration",
      "api_version": 1
    }

Run nightfall plugins to list discovered manifests.

NIGHTFALL currently inventories manifests only; it does not import or execute plugin code. Future executable plugin support must use explicit approval, a narrow capability interface, timeouts, and auditable outputs. Plugins must never broaden engagement scope.
