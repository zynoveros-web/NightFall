"""Explicit allow-list scope checks."""
import ipaddress,socket
from urllib.parse import urlparse
def normalize_target(value):
 value=value.strip()
 if not value: raise ValueError("Target cannot be empty.")
 p=urlparse(value if "://" in value else "https://"+value)
 if not p.hostname or p.username or p.password: raise ValueError("Enter a hostname, IP, or URL without credentials.")
 host=p.hostname.lower().rstrip(".")
 if any(c.isspace() for c in host): raise ValueError("Invalid hostname.")
 try: return str(ipaddress.ip_address(host))
 except ValueError: return host.encode("idna").decode("ascii")
def target_in_scope(target,allowed):
 host=normalize_target(target)
 for item in allowed:
  entry=normalize_target(item)
  if host==entry: return True
  try:
   if ipaddress.ip_address(host) in ipaddress.ip_network(entry,strict=False): return True
  except ValueError:
   try:
    resolved=socket.gethostbyname(host)
    if ipaddress.ip_address(resolved) in ipaddress.ip_network(entry,strict=False): return True
   except (OSError,ValueError): pass
 return False
def require_scope(target,allowed):
 host=normalize_target(target)
 if not target_in_scope(host,allowed): raise PermissionError(f"{host} is not in approved scope. Add the exact host/IP or an explicitly authorized CIDR first.")
 return host
