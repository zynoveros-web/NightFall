#!/usr/bin/env python3
"""NIGHTFALL — Termux-native defensive security research toolkit."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import shutil
import socket
import ssl
import subprocess
import sys
from urllib.parse import urlparse

VERSION = "1.0.1"
ROOT = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(ROOT, "reports")
RED = "\033[91m"
WHITE = "\033[97m"
GRAY = "\033[90m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"


def run_command(args: list[str], timeout: int = 8) -> str:
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return (result.stdout or result.stderr).strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, PermissionError, OSError):
        return ""


def banner() -> None:
    print(f"""{RED}{BOLD}
 _   _ ___ ____ _   _ _____ _____ ____  _    _     _
| \\ | |_ _/ ___| | | |_   _|  ___/ ___|| |  | |   | |
|  \\| || | |  _| |_| | | | | |_  \\___ \\| |  | |   | |
| |\\  || | |_| |  _  | | | |  _|  ___) | |__| |___| |
|_| \\_|___\\____|_| |_| |_| |_|   |____/|____|_____/_|
{RESET}{WHITE}       TERMUX SECURITY RESEARCH TOOLKIT{RESET}
{GRAY}                 v{VERSION} • OverStudio{RESET}
""")


def section(title: str) -> None:
    print(f"\n{RED}{BOLD}── {title} {'─' * max(2, 38-len(title))}{RESET}")


def ask(prompt: str) -> str:
    try:
        return input(f"{RED}nightfall{RESET} {WHITE}>{RESET} {prompt} ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


def save_report(name: str, data: dict) -> str:
    os.makedirs(REPORT_DIR, exist_ok=True)
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "_", name)[:40] or "report"
    stamp = dt.datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(REPORT_DIR, f"{safe}_{stamp}.json")
    payload = {
        "tool": "NIGHTFALL",
        "version": VERSION,
        "created": dt.datetime.now().astimezone().isoformat(),
        "result": data,
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, default=str)
    print(f"{GREEN}Report saved:{RESET} {path}")
    return path


def finish_report(name: str, result: dict) -> None:
    if ask("Save JSON report? [y/N]").lower() == "y":
        save_report(name, result)


def device_info() -> dict:
    section("ANDROID DEVICE")
    info = {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "termux_version": os.environ.get("TERMUX_VERSION", "not detected"),
    }
    for key, value in info.items():
        print(f"{WHITE}{key:18}{RESET} {value}")
    battery = run_command(["termux-battery-status"])
    if battery:
        print(f"\n{GREEN}Battery:{RESET}\n{battery}")
        try:
            info["battery"] = json.loads(battery)
        except json.JSONDecodeError:
            info["battery"] = battery
    wifi = run_command(["termux-wifi-connectioninfo"])
    if wifi:
        try:
            wifi_data = json.loads(wifi)
            print(f"\n{GREEN}Wi-Fi connection:{RESET}")
            for key in ("ssid", "bssid", "ip", "link_speed_mbps", "frequency_mhz"):
                if key in wifi_data:
                    print(f"  {key:18} {wifi_data[key]}")
            info["wifi"] = wifi_data
        except json.JSONDecodeError:
            print(wifi)
    return info


def local_network() -> dict:
    section("LOCAL NETWORK — PASSIVE")
    routes = run_command(["ip", "route"])
    neighbors = run_command(["ip", "neigh"])
    if routes:
        print(f"{GREEN}Routes:{RESET}\n{routes}")
    else:
        print(f"{YELLOW}No route information. Check that iproute2 is installed.{RESET}")
    if neighbors:
        print(f"\n{GREEN}Neighbor cache:{RESET}\n{neighbors}")
        print(f"{GRAY}These are entries already known to Android; no devices are probed.{RESET}")
    else:
        print(f"{YELLOW}No neighbor entries are currently available.{RESET}")
    return {"routes": routes, "neighbors": neighbors, "mode": "passive"}


def bluetooth_scan() -> dict:
    section("BLUETOOTH DISCOVERY")
    if not shutil.which("termux-bluetooth-scan"):
        print(f"{YELLOW}Bluetooth support is not installed.{RESET}")
        print("Install the Termux:API Android companion app, then run:")
        print("  pkg install termux-api")
        return {"available": False, "reason": "termux-bluetooth-scan not found"}
    print("Android may display a permission request. Approve it if you want to scan.")
    output = run_command(["termux-bluetooth-scan"], timeout=35)
    if output:
        print(output)
    else:
        print(f"{YELLOW}No scan output. Check Android Bluetooth and nearby-device permissions.{RESET}")
    return {"available": True, "output": output}


def validate_host(host: str) -> str:
    host = host.strip()
    if not host or any(char in host for char in ("/", " ", "\\", "@")):
        raise ValueError("Enter a hostname only, for example example.com")
    return host


def dns_lookup(host: str) -> dict:
    host = validate_host(host)
    section(f"DNS LOOKUP — {host}")
    try:
        records = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
        addresses = sorted({item[4][0] for item in records})
        for address in addresses:
            print(f"{GREEN}●{RESET} {address}")
        return {"host": host, "addresses": addresses}
    except socket.gaierror as error:
        print(f"{RED}DNS lookup failed: {error}{RESET}")
        return {"host": host, "error": str(error)}


def parse_target(value: str):
    value = value.strip()
    if not value:
        raise ValueError("A domain is required.")
    if "://" not in value:
        value = "https://" + value
    parsed = urlparse(value)
    if not parsed.hostname:
        raise ValueError("Invalid URL or hostname.")
    return value, parsed


def web_headers(target: str) -> dict:
    import urllib.request

    url, parsed = parse_target(target)
    section(f"HTTP SECURITY HEADERS — {parsed.hostname}")
    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": f"NIGHTFALL/{VERSION}"}, method="GET"
        )
        try:
            response = urllib.request.urlopen(request, timeout=10)
        except Exception as error:
            # urllib raises HTTPError for non-2xx statuses; it still contains headers.
            if hasattr(error, "headers") and hasattr(error, "code"):
                response = error
            else:
                raise
        with response:
            headers = dict(response.headers.items())
            status = response.status if hasattr(response, "status") else response.code
            print(f"{GREEN}HTTP {status}{RESET}  {response.url}")
        checks = {
            "Strict-Transport-Security": "HSTS",
            "Content-Security-Policy": "CSP",
            "X-Content-Type-Options": "MIME protection",
            "X-Frame-Options": "Clickjacking protection",
            "Referrer-Policy": "Referrer policy",
            "Permissions-Policy": "Browser permissions",
        }
        normalized = {key.lower(): value for key, value in headers.items()}
        for header, label in checks.items():
            value = normalized.get(header.lower())
            if value:
                print(f"{GREEN}✓{RESET} {label}: {value}")
            else:
                print(f"{YELLOW}!{RESET} {label}: not observed")
        return {"url": url, "status": status, "headers": headers}
    except Exception as error:
        print(f"{RED}HTTP request failed: {error}{RESET}")
        return {"url": url, "error": str(error)}


def tls_check(target: str) -> dict:
    _, parsed = parse_target(target)
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == "https" else 443)
    section(f"TLS CERTIFICATE — {host}:{port}")
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=8) as raw:
            with context.wrap_socket(raw, server_hostname=host) as connection:
                certificate = connection.getpeercert()
                protocol = connection.version()
                cipher = connection.cipher()
        print(f"{GREEN}TLS version:{RESET} {protocol}")
        print(f"{GREEN}Cipher:{RESET} {cipher[0] if cipher else 'unknown'}")
        print(f"{GREEN}Certificate expires:{RESET} {certificate.get('notAfter', 'unknown')}")
        print(f"{GREEN}Subject:{RESET} {certificate.get('subject', [])}")
        return {
            "host": host, "port": port, "tls": protocol,
            "cipher": cipher, "certificate": certificate,
        }
    except Exception as error:
        print(f"{RED}TLS check failed: {error}{RESET}")
        return {"host": host, "port": port, "error": str(error)}


def interactive_menu() -> None:
    while True:
        banner()
        print(f"""{WHITE}{BOLD}[1]{RESET} Android device information
{WHITE}{BOLD}[2]{RESET} Local network inspection (passive)
{WHITE}{BOLD}[3]{RESET} Bluetooth discovery
{WHITE}{BOLD}[4]{RESET} DNS lookup
{WHITE}{BOLD}[5]{RESET} Website security headers
{WHITE}{BOLD}[6]{RESET} TLS certificate check
{WHITE}{BOLD}[0]{RESET} Exit
""")
        choice = ask("Select")
        if choice == "0":
            print(f"{RED}NIGHTFALL signing off.{RESET}")
            return
        actions = {
            "1": ("device", device_info),
            "2": ("network", local_network),
            "3": ("bluetooth", bluetooth_scan),
            "4": ("dns", lambda: dns_lookup(ask("Hostname:"))),
            "5": ("headers", lambda: web_headers(ask("Website/domain:"))),
            "6": ("tls", lambda: tls_check(ask("Website/domain:"))),
        }
        action = actions.get(choice)
        if not action:
            print(f"{YELLOW}Unknown option.{RESET}")
            ask("Press Enter to continue...")
            continue
        name, function = action
        try:
            result = function()
            finish_report(name, result)
        except (ValueError, OSError) as error:
            print(f"{RED}{error}{RESET}")
        ask("Press Enter to return to menu...")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="nightfall",
        description="NIGHTFALL — Termux defensive security research toolkit",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("device", help="show Android / Termux information")
    sub.add_parser("network", help="inspect local routes and neighbor cache")
    sub.add_parser("bluetooth", help="discover nearby Bluetooth devices")
    for command in ("dns", "headers", "tls"):
        child = sub.add_parser(command)
        child.add_argument("target")
    args = parser.parse_args()

    if not args.command:
        interactive_menu()
        return

    actions = {
        "device": ("device", device_info),
        "network": ("network", local_network),
        "bluetooth": ("bluetooth", bluetooth_scan),
        "dns": ("dns", lambda: dns_lookup(args.target)),
        "headers": ("headers", lambda: web_headers(args.target)),
        "tls": ("tls", lambda: tls_check(args.target)),
    }
    name, function = actions[args.command]
    try:
        result = function()
        finish_report(name, result)
    except (ValueError, OSError) as error:
        print(f"{RED}{error}{RESET}")
        sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{RED}Cancelled.{RESET}")
        sys.exit(130)
