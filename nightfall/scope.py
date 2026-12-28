"""Explicit allow-list scope checks. CIDR rules apply to literal IP targets only."""
import ipaddress
from urllib.parse import urlparse

def normalize_target(value):
    value=value.strip()
    if not value: raise ValueError("Target cannot be empty.")
    parsed=urlparse(value if "://" in value else "https://"+value)
    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Enter a hostname, IP, or URL without credentials.")
    host=parsed.hostname.lower().rstrip(".")
    if any(c.isspace() for c in host): raise ValueError("Invalid hostname.")
    try: return str(ipaddress.ip_address(host))
    except ValueError: return host.encode("idna").decode("ascii")

def normalize_scope_entry(value):
    raw=value.strip()
    try: return str(ipaddress.ip_network(raw,strict=False))
    except ValueError: return normalize_target(raw)

def target_in_scope(target,allowed):
    host=normalize_target(target)
    for item in allowed:
        raw=item.strip()
        try:
            network=ipaddress.ip_network(raw,strict=False)
            try:
                if ipaddress.ip_address(host) in network: return True
            except ValueError:
                pass
            continue
        except ValueError:
            pass
        if host==normalize_target(raw): return True
    return False

def require_scope(target,allowed):
    host=normalize_target(target)
    if not target_in_scope(host,allowed):
        raise PermissionError(f"{host} is not in approved scope. Add the exact hostname/IP or an explicitly authorized CIDR first.")
    return host
