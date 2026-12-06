"""Overpass API helper: local-first with public fallback.
Tries local Ontario extract first, falls back to public mirrors if needed.
Returns (data, endpoint_used) so callers can record the actual source."""
import json
import os
import socket
import time
import urllib.parse
import urllib.request
from typing import Optional, Tuple

# Local Ontario extract (may be partial for cross-border queries)
LOCAL_URL = os.environ.get("OVERPASS_LOCAL", "http://127.0.0.1:12346/api/interpreter")

# Public mirrors (fallback)
PUBLIC_MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# Allow override via environment (single endpoint)
if "OV" in os.environ:
    PUBLIC_MIRRORS = [os.environ["OV"]]

# Debug flags
LOCAL_ONLY = os.environ.get("OVERPASS_PUBLIC", "1") == "0" or "--local-only" in os.environ.get("OVERPASS_FLAGS", "")
PUBLIC_ONLY = "--public-only" in os.environ.get("OVERPASS_FLAGS", "")

USER_AGENT = "swo-pipelines/0.5 (personal research)"

def query_overpass(
    q: str,
    covered: Optional[callable] = None,
    timeout: int = 120,
    retries: int = 3,
) -> Tuple[Optional[dict], Optional[str]]:
    """
    Execute Overpass query with local-first fallback.

    Args:
        q: Overpass QL query string
        covered: Optional function(result) that returns True if result is complete
        timeout: Timeout in seconds
        retries: Retry count for public mirrors

    Returns:
        Tuple of (data_dict, endpoint_used) or (None, None) on complete failure
    """
    # Try local first (unless public-only)
    if not PUBLIC_ONLY:
        try:
            data, endpoint = _try_local(q, timeout)
            if data is not None:
                if covered is None or covered(data):
                    return data, endpoint
                # Local result exists but is incomplete, try public
        except Exception:
            pass  # Fall through to public

    # Try public mirrors
    if not LOCAL_ONLY:
        for mirror in PUBLIC_MIRRORS:
            try:
                data, endpoint = _try_public(mirror, q, timeout, retries)
                if data is not None:
                    if covered is None or covered(data):
                        return data, endpoint
            except Exception:
                continue

    return None, None

def _try_local(q: str, timeout: int) -> Tuple[Optional[dict], Optional[str]]:
    """Try local Ontario extract."""
    try:
        req = urllib.request.Request(
            LOCAL_URL,
            data=urllib.parse.urlencode({"data": q}).encode(),
            headers={"User-Agent": USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.getcode() != 200:
                return None, None
            data = json.load(resp)
            return data, LOCAL_URL
    except Exception:
        return None, None

def _try_public(mirror: str, q: str, timeout: int, retries: int) -> Tuple[Optional[dict], Optional[str]]:
    """Try a public mirror with retries."""
    for attempt in range(retries):
        try:
            # Force IPv4 to avoid IPv6 route hangs
            socket.setdefaulttimeout(timeout)
            orig_getaddrinfo = socket.getaddrinfo

            def ipv4_only(host, port, family=0, type=0, proto=0, flags=0):
                results = orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
                return [(socket.AF_INET,) + r[1:] for r in results if r[0] == socket.AF_INET]

            socket.getaddrinfo = ipv4_only

            req = urllib.request.Request(
                mirror,
                data=urllib.parse.urlencode({"data": q}).encode(),
                headers={"User-Agent": USER_AGENT},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.load(resp)
                socket.getaddrinfo = orig_getaddrinfo
                time.sleep(2)  # Be polite
                return data, mirror
        except Exception as e:
            socket.getaddrinfo = orig_getaddrinfo
            if attempt < retries - 1:
                time.sleep(5 * (attempt + 1))
            continue
    return None, None
