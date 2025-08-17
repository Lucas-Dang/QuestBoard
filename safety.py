# safety.py — block outbound network, allow localhost only
import socket
import ipaddress

_ORIG_CONNECT = socket.socket.connect
_ORIG_CONNECT_EX = socket.socket.connect_ex

def _host_is_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        infos = socket.getaddrinfo(host, None)
        for family, _, _, _, sockaddr in infos:
            ip = sockaddr[0]
            try:
                if ipaddress.ip_address(ip).is_loopback:
                    return True
            except ValueError:
                # not an IP literal; keep checking other results
                pass
    except Exception:
        # On any resolution error, default to NOT loopback
        return False
    return False

def _guard_allow_localhost(address) -> bool:
    # address can be (host, port) or a string (rare on Windows)
    if isinstance(address, tuple) and address:
        host = address[0]
    elif isinstance(address, str):
        host = address
    else:
        return False
    return _host_is_loopback(host)

def _blocked(reason: str):
    raise RuntimeError(f"Outbound network blocked: {reason}")

def _connect_guard(self, address):
    if _guard_allow_localhost(address):
        return _ORIG_CONNECT(self, address)
    _blocked(f"connect to {address}")

def _connect_ex_guard(self, address):
    if _guard_allow_localhost(address):
        return _ORIG_CONNECT_EX(self, address)
    _blocked(f"connect_ex to {address}")
    return 1  # Return a non-zero int to indicate error, matching connect_ex signature

# Monkey-patch
socket.socket.connect = _connect_guard
socket.socket.connect_ex = _connect_ex_guard
