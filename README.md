# NIGHTFALL

**Android security research. Directly from your terminal.**

NIGHTFALL is an original, lightweight security research toolkit by **OverStudio**, built for Android devices running Termux. No Docker, no root, no local AI model, and no mandatory API key.

> **Authorization first:** Use NIGHTFALL only on devices, networks, and domains you own or have explicit permission to assess.

![Platform](https://img.shields.io/badge/platform-Termux%20%7C%20Android-black)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-red)

## Features

| Module | What it does |
|---|---|
| Device | Displays Android / Termux environment details |
| Network | Reads local routes and the OS neighbor cache (passive) |
| Bluetooth | Uses Android's Termux:API discovery, when installed and permitted |
| DNS | Resolves hostnames and displays returned addresses |
| HTTP | Reviews common defensive HTTP response headers |
| TLS | Checks a site's TLS version and certificate |
| Reports | Exports results as timestamped JSON files |

## Install on Termux

Install [Termux](https://github.com/termux/termux-app) from a trusted source, open it, then run:

```bash
pkg update -y && pkg install -y git python iproute2
git clone https://github.com/zynoveros-web/NightFall.git
cd NightFall
chmod +x install.sh
./install.sh
source ~/.bashrc
nightfall
```

If you use Zsh, restart your shell or add `$HOME/.local/bin` to your PATH in `~/.zshrc`.

## Commands

```bash
nightfall                 # Interactive terminal menu
nightfall device          # Android / Termux information
nightfall network         # Passive local network information
nightfall bluetooth       # Bluetooth discovery (optional)
nightfall dns example.com
nightfall headers https://example.com
nightfall tls example.com
```

Reports are saved under `reports/` in the repository directory.

## Optional Bluetooth support

1. Install the **Termux:API** Android companion app from the same trusted distribution source as Termux.
2. In Termux, run:

```bash
pkg install termux-api
```

3. Grant nearby-device / Bluetooth permissions in Android settings.
4. Run `nightfall bluetooth`.

Android version, device hardware, companion-app compatibility, and permissions can affect scan availability. NIGHTFALL does not bypass Android permissions.

## Uninstall

```bash
rm -f "$HOME/.local/bin/nightfall"
``

Then remove the cloned `NightFall` directory if you no longer need it.

## Roadmap

- [x] Termux-native Python CLI
- [x] Device and environment inspection
- [x] Passive local network inspection
- [x] DNS, HTTP header, and TLS checks
- [x] JSON report export
- [ ] Richer report summaries
- [ ] Safer, scoped network inventory for explicitly authorized LANs
- [ ] Offline help and diagnostics
- [ ] Plugin interface for additional defensive checks

## Scope

NIGHTFALL v1.0 is a defensive, non-invasive toolkit. It does **not** include exploitation, credential attacks, stealth, persistence, unauthorized access, or command-and-control features.

## License

MIT — see [LICENSE](LICENSE).

**NIGHTFALL — See clearly. Secure responsibly.**
