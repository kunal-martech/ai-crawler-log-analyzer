"""Known CDN address ranges, used only to warn that real visitor IPs may be hidden."""
from __future__ import annotations

import ipaddress

# Cloudflare's published ranges (https://www.cloudflare.com/ips/), read 2026-12-25.
CLOUDFLARE_RANGES = (
    "173.245.48.0/20", "103.21.244.0/22", "103.22.200.0/22", "103.31.4.0/22",
    "141.101.64.0/18", "108.162.192.0/18", "190.93.240.0/20", "188.114.96.0/20",
    "197.234.240.0/22", "198.41.128.0/17", "162.158.0.0/15", "104.16.0.0/13",
    "104.24.0.0/14", "172.64.0.0/13", "131.0.72.0/22",
    "2400:cb00::/32", "2606:4700::/32", "2803:f800::/32", "2405:b500::/32",
    "2405:8100::/32", "2a06:98c0::/29", "2c0f:f248::/32",
)
_NETS = [ipaddress.ip_network(c) for c in CLOUDFLARE_RANGES]


def is_cdn_ip(ip):
    try:
        ipobj = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(ipobj in n for n in _NETS if n.version == ipobj.version)


CDN_BANNER = ("You may be behind a CDN/proxy; configure real-IP logging. "
              "%s Verification results are unreliable until your server logs the real visitor IP "
              "(see the README section on CDNs).")
MIN_HITS = 20
SPOOF_SHARE = 0.9
SMALL_IP_SET = 5


def cdn_warning(spoofed_hits, verified_hits, spoofed_ip_hits):
    """spoofed_ip_hits: {ip: hits} for IPs marked spoofed (bots with a real verification method).

    Returns a banner string or None.
    """
    total = spoofed_hits + verified_hits
    if total < MIN_HITS or spoofed_hits == 0 or spoofed_hits < SPOOF_SHARE * total:
        return None
    cdn_hits = sum(h for ip, h in spoofed_ip_hits.items() if is_cdn_ip(ip))
    if cdn_hits * 2 >= spoofed_hits:
        return CDN_BANNER % ("%d of %d bot visits that failed verification came from known Cloudflare ranges."
                             % (cdn_hits, spoofed_hits))
    if len(spoofed_ip_hits) <= SMALL_IP_SET:
        return CDN_BANNER % ("%d of %d bot visits failed verification, all from only %d IP address(es), "
                             "which is typical of a proxy." % (spoofed_hits, total, len(spoofed_ip_hits)))
    return None
