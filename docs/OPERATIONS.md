# Operator Guide

## First run

    nightfall init
    nightfall agents
    nightfall doctor

## Create an engagement

    nightfall engage create --name "My authorized lab"

The command prints an engagement ID.

## Define scope

    nightfall scope add --engagement 1 --target lab.example
    nightfall scope add --engagement 1 --target 192.0.2.10

Only add systems you own or have written permission to assess. CIDR entries are accepted only when explicitly supplied.

## Run a non-invasive assessment

    nightfall assess --engagement 1 --target lab.example

This performs DNS, HTTPS response-header, and TLS certificate checks. It does not scan ports, exploit services, or attempt authentication.

## Review and export

    nightfall status --engagement 1
    nightfall report --engagement 1

Reports are written under ~/.nightfall/reports/.

## Troubleshooting

- DNS errors: check connectivity and hostname spelling.
- TLS errors: confirm the target has a reachable HTTPS service and valid certificate.
- Scope errors: add the exact target to the engagement.
- Command not found: run source ~/.bashrc or restart Termux.


## Local network and Bluetooth

Passive network metadata:

    nightfall network

This reads the Android routing table and existing neighbor cache. It does not probe devices.

Optional Bluetooth discovery:

1. Install the Termux:API Android companion app from a trusted source compatible with your Termux installation.
2. Run:

       pkg install termux-api

3. Grant Android nearby-device / Bluetooth permissions.
4. Run:

       nightfall bluetooth

Android version, hardware, and permission state can affect availability.
