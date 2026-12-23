"""Access-log line parsers (Apache/Nginx combined+common, JSON lines) and log opening."""
from __future__ import annotations

import gzip
import io
import ipaddress
import json
import re
import sys
from collections import namedtuple
from datetime import datetime, timedelta, timezone

Record = namedtuple("Record", "ip ts method path status bytes ua host")

MAX_PATH = 2048
MAX_UA = 2048

# One regex for combined and common formats, optional leading vhost field.
_COMBINED = re.compile(
    r'^(?:(?P<vhost>[^\s"\[\]]+)\s+)?'
    r"(?P<ip>[0-9A-Fa-f:.]+)\s+\S+\s+\S+\s+"
    r"\[(?P<time>[^\]]+)\]\s+"
    r'"(?P<req>(?:[^"\\]|\\.)*)"\s+'
    r"(?P<status>\d{3}|-)\s+(?P<bytes>\d+|-)"
    r'(?:\s+"(?P<ref>(?:[^"\\]|\\.)*)"\s+"(?P<ua>(?:[^"\\]|\\.)*)")?'
)

_MON = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}
_TZ = {"+0000": timezone.utc, "-0000": timezone.utc, "Z": timezone.utc}
_RFC3339 = re.compile(
    r"^(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d):(\d\d)(?:[.,](\d+))?\s*(Z|z|[+-]\d\d:?\d\d)?$"
)
_IP_OK = re.compile(r"^[0-9A-Fa-f:.]{2,45}$")


MAX_LINE = 64 * 1024


def norm_ip(ip):
    """Turn IPv4-mapped IPv6 (::ffff:a.b.c.d) into plain IPv4; leave everything else alone."""
    if ":" in ip and ip[:7].lower() == "::ffff:":
        try:
            v = ipaddress.ip_address(ip)
            if v.version == 6 and v.ipv4_mapped is not None:
                return str(v.ipv4_mapped)
        except ValueError:
            pass
    return ip


def _tz(s):
    tz = _TZ.get(s)
    if tz is not None:
        return tz
    sign = 1 if s[0] == "+" else -1
    digits = s[1:].replace(":", "")
    hh, mm = int(digits[0:2]), int(digits[2:4])
    if hh > 23 or mm > 59:
        raise ValueError("bad tz")
    tz = timezone(sign * timedelta(hours=hh, minutes=mm))
    if len(_TZ) < 256:
        _TZ[s] = tz
    return tz


def parse_clf_time(t):
    """'10/Oct/2000:13:55:36 -0700' -> aware datetime, or None."""
    try:
        tzs = t[21:26] if len(t) >= 26 else "+0000"
        return datetime(
            int(t[7:11]), _MON[t[3:6]], int(t[0:2]),
            int(t[12:14]), int(t[15:17]), int(t[18:20]), tzinfo=_tz(tzs),
        )
    except (ValueError, KeyError, IndexError):
        return None


def parse_timestamp(v):
    """RFC3339 / CLF string, or unix seconds/ms/us/ns number -> aware datetime or None."""
    try:
        if isinstance(v, bool):
            return None
        if isinstance(v, str):
            s = v.strip()
            if not s:
                return None
            m = _RFC3339.match(s)
            if m:
                y, mo, d, h, mi, se, frac, tzs = m.groups()
                us = int((frac + "000000")[:6]) if frac else 0
                tz = _tz("Z" if tzs is None or tzs in ("z", "Z") else tzs)
                return datetime(int(y), int(mo), int(d), int(h), int(mi), int(se), us, tzinfo=tz)
            if len(s) >= 20 and s[2] == "/":
                return parse_clf_time(s)
            try:
                v = float(s)
            except ValueError:
                return None
        if isinstance(v, (int, float)):
            a = abs(v)
            if a >= 1e17:
                v = v / 1e9
            elif a >= 1e14:
                v = v / 1e6
            elif a >= 1e11:
                v = v / 1e3
            return datetime.fromtimestamp(v, tz=timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None
    return None


def _unescape(s):
    if "\\" in s:
        s = s.replace('\\"', '"').replace("\\x22", '"').replace("\\\\", "\\")
    return s


def _norm_path(p, keep_query):
    if not keep_query:
        i = p.find("?")
        if i >= 0:
            p = p[:i]
    return p[:MAX_PATH]


def parse_combined(line, keep_query=False):
    m = _COMBINED.match(line)
    if m is None:
        return None
    ts = parse_clf_time(m.group("time"))
    if ts is None:
        return None
    req = _unescape(m.group("req"))
    parts = req.split(" ")
    if len(parts) >= 2:
        method, path = parts[0][:16], parts[1]
    else:
        method, path = "", ("" if req == "-" else req)
    st = m.group("status")
    if st == "-" or not 100 <= int(st) <= 599:
        return None
    by = m.group("bytes")
    ua = m.group("ua")
    ua = _unescape(ua)[:MAX_UA] if ua and ua != "-" else ""
    vhost = m.group("vhost") or ""
    return Record(
        norm_ip(m.group("ip")), ts, method, _norm_path(path, keep_query),
        int(st), 0 if by == "-" else int(by), ua, vhost,
    )


_IP_KEYS = ("ClientIP", "remote_addr", "ip", "client_ip", "clientip", "RemoteAddr")
_PATH_KEYS = ("ClientRequestURI", "ClientRequestPath", "request_uri", "uri", "path", "request")
_UA_KEYS = ("ClientRequestUserAgent", "http_user_agent", "user_agent", "ua", "UserAgent")
_STATUS_KEYS = ("EdgeResponseStatus", "status", "response_status")
_BYTES_KEYS = ("EdgeResponseBytes", "body_bytes_sent", "bytes", "bytes_sent", "size")
_TIME_KEYS = (
    "EdgeStartTimestamp", "time_iso8601", "time_local", "timestamp", "@timestamp", "time",
    "ClientRequestTimestamp",
)
_METHOD_KEYS = ("ClientRequestMethod", "request_method", "method")
_HOST_KEYS = ("ClientRequestHost", "host", "http_host", "server_name")


def _first(obj, keys):
    for k in keys:
        v = obj.get(k)
        if v is not None:
            return v
    return None


def _to_int(v):
    if v is None or v == "-" or v == "":
        return 0
    try:
        return int(v)
    except (ValueError, TypeError):
        try:
            return int(float(v))
        except (ValueError, TypeError, OverflowError):
            return 0


def parse_json(line, keep_query=False):
    try:
        obj = json.loads(line)
    except (ValueError, RecursionError):
        return None
    if not isinstance(obj, dict):
        return None
    ip = _first(obj, _IP_KEYS)
    if not isinstance(ip, str):
        return None
    ip = ip.split(",")[0].strip()
    if "%" in ip:
        ip = ip.split("%")[0]
    if not _IP_OK.match(ip):
        return None
    ts = parse_timestamp(_first(obj, _TIME_KEYS))
    if ts is None:
        return None
    method = _first(obj, _METHOD_KEYS)
    method = method[:16] if isinstance(method, str) else ""
    raw = _first(obj, _PATH_KEYS)
    path = ""
    if isinstance(raw, str):
        path = raw
        if " " in raw and raw.split(" ", 1)[0].isalpha() and raw.split(" ", 1)[0].isupper():
            first, rest = raw.split(" ", 1)
            if not method:
                method = first[:16]
            path = rest.split(" ")[0]
    ua = _first(obj, _UA_KEYS)
    ua = ua[:MAX_UA] if isinstance(ua, str) and ua != "-" else ""
    host = _first(obj, _HOST_KEYS)
    host = host if isinstance(host, str) else ""
    status = _to_int(_first(obj, _STATUS_KEYS))
    if not 100 <= status <= 599:
        return None
    return Record(
        norm_ip(ip), ts, method, _norm_path(path, keep_query),
        status, _to_int(_first(obj, _BYTES_KEYS)), ua, host,
    )


def parse_line(line, fmt="auto", keep_query=False):
    """Parse one log line. Returns Record or None. Never raises on bad input."""
    try:
        if fmt == "combined":
            return parse_combined(line, keep_query)
        if fmt == "json":
            return parse_json(line, keep_query)
        if line[:1] == "{" or line.lstrip()[:1] == "{":
            return parse_json(line.lstrip(), keep_query)
        return parse_combined(line, keep_query)
    except (ValueError, TypeError, IndexError, OverflowError):
        return None


def open_binary(path):
    """Open a log (file path or '-') as a binary stream; gzip detected by magic bytes."""
    if path == "-":
        buf = sys.stdin.buffer
        if not hasattr(buf, "peek"):
            buf = io.BufferedReader(buf)
    else:
        buf = open(path, "rb", buffering=1 << 20)
    try:
        if buf.peek(2)[:2] == b"\x1f\x8b":
            buf = gzip.GzipFile(fileobj=buf, mode="rb")
        return buf
    except Exception:
        if path != "-":
            buf.close()
        raise


def open_log(path):
    """Text view of open_binary (used by tests and small tools; the CLI uses iter_lines)."""
    return io.TextIOWrapper(open_binary(path), encoding="utf-8", errors="replace")


def iter_lines(buf, max_line=MAX_LINE):
    """Yield decoded lines from a binary stream, never holding more than max_line bytes of one line.

    Over-long lines are discarded and yielded as None (the caller counts them as unparsed).
    A UTF-8 BOM at the start of the stream is removed.
    """
    readline = buf.readline
    first = True
    while True:
        raw = readline(max_line)
        if not raw:
            return
        if first:
            first = False
            if raw[:3] == b"\xef\xbb\xbf":
                raw = raw[3:]
        if len(raw) >= max_line and raw[-1:] != b"\n":
            while True:  # discard the rest of the over-long line
                rest = readline(max_line)
                if not rest or rest[-1:] == b"\n":
                    break
            yield None
            continue
        yield raw.decode("utf-8", "replace")
