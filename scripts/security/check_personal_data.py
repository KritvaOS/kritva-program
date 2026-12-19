#!/usr/bin/env python3
"""Fail when a text file holds a personal contact detail or a home-folder path.

Usage:
  check_personal_data.py [--allowlist FILE] FILE...   check the given files
  check_personal_data.py [--allowlist FILE] --all     check every file git tracks

What it reports, one line per hit, as "FILE:LINE: kind":
  email      an address outside reserved and role domains
  phone      an international number ("+" and a country code, 8 to 15 digits)
  ipv4       an address outside loopback, unspecified and documentation ranges
  home_path  /home/<name>/, /Users/<name>/ or C:\\Users\\<name>\\ for a non-generic name

It never prints the matched text. A known, accepted hit can be listed in the allow-list
(default scripts/security/personal_data_allowlist.json) by exact path, kind and the SHA-256
of the matched text, with a reason; the list holds no values.

Exit 0 when nothing unlisted is found, 1 when something is, 2 when the check cannot run
(bad allow-list, or --all outside a git work tree). Symlinks, binary files (NUL byte in the
first 8 KiB, unless a UTF-16 byte-order mark is present) and missing paths are skipped.
UTF-8 (with or without BOM) and UTF-16 with BOM are decoded; other bytes are read as
Latin-1, so ASCII patterns are still found.

This is a narrow guard for four patterns, not a general personal-data or secret scanner.
"""
import hashlib
import ipaddress
import json
import os
import re
import subprocess
import sys

DEFAULT_ALLOWLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "personal_data_allowlist.json")
KINDS = ("email", "phone", "ipv4", "home_path")

# Bounded quantifiers keep every match attempt short, so long lines scan in linear time.
EMAIL = re.compile(r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]{1,64})@((?:[A-Za-z0-9-]{1,63}\.){1,8}[A-Za-z]{2,24})(?![A-Za-z0-9-])")
PHONE = re.compile(r"(?<![\w+])\+[1-9][0-9 ().-]{6,22}[0-9](?![\w])")
IPV4 = re.compile(r"(?<![\w.])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?![\w.])")
HOME = re.compile(r"(?:/home/|/Users/)([A-Za-z][A-Za-z0-9._-]{0,31})/|[A-Za-z]:\\{1,2}Users\\{1,2}([A-Za-z][A-Za-z0-9._ -]{0,31})\\")

RESERVED_DOMAINS = ("example.com", "example.org", "example.net", "users.noreply.github.com", "noreply.github.com")
RESERVED_TLDS = ("example", "invalid", "test", "localhost")
ROLE_LOCAL_PARTS = ("noreply", "no-reply", "git")
GENERIC_HOME_NAMES = {"runner", "user", "ubuntu", "vscode", "node", "root", "dev", "shared", "username", "name"}
DOCUMENTATION_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]


def email_hit(match):
    local, domain = match.group(1).lower(), match.group(2).lower()
    if local in ROLE_LOCAL_PARTS:
        return False
    if domain in RESERVED_DOMAINS or any(domain.endswith("." + d) for d in RESERVED_DOMAINS):
        return False
    return domain.rsplit(".", 1)[-1] not in RESERVED_TLDS


def phone_hit(match):
    return 8 <= sum(c.isdigit() for c in match.group(0)) <= 15


def ipv4_hit(match):
    octets = [int(g) for g in match.groups()]
    if any(o > 255 for o in octets) or octets[0] == 0:
        return False
    address = ipaddress.ip_address(".".join(map(str, octets)))
    if address.is_loopback or address.is_unspecified or address.is_multicast or address == ipaddress.ip_address("255.255.255.255"):
        return False
    return not any(address in net for net in DOCUMENTATION_NETS)


def home_hit(match):
    name = (match.group(1) or match.group(2) or "").strip().lower()
    return name not in GENERIC_HOME_NAMES


PATTERNS = (("email", EMAIL, email_hit), ("phone", PHONE, phone_hit), ("ipv4", IPV4, ipv4_hit), ("home_path", HOME, home_hit))


def find_hits(text):
    """Return (line_number, kind, matched_text) for every hit in text."""
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        for kind, pattern, accept in PATTERNS:
            for match in pattern.finditer(line):
                if accept(match):
                    hits.append((number, kind, match.group(0)))
    return hits


def decode(data):
    """Return (text, note) or (None, reason) when the file is skipped."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            return data.decode("utf-16"), None
        except UnicodeDecodeError:
            return None, "undecodable UTF-16"
    if b"\0" in data[:8192]:
        return None, "binary"
    try:
        return data.decode("utf-8-sig"), None
    except UnicodeDecodeError:
        return data.decode("latin-1"), "read as Latin-1"


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normal(path):
    return os.path.normpath(path).replace(os.sep, "/")


def load_allowlist(path):
    """Return a set of (path, kind, sha256). Raise ValueError on any defect."""
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as handle:
        try:
            data = json.load(handle)
        except json.JSONDecodeError as error:
            raise ValueError(f"not valid JSON ({error.msg}, line {error.lineno})") from None
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        raise ValueError('expected an object with an "entries" list')
    allowed = set()
    for index, entry in enumerate(data["entries"]):
        where = f"entry {index}"
        if not isinstance(entry, dict) or set(entry) != {"path", "kind", "sha256", "reason"}:
            raise ValueError(f"{where}: needs exactly path, kind, sha256 and reason")
        entry_path, kind, sha, reason = entry["path"], entry["kind"], entry["sha256"], entry["reason"]
        if not isinstance(entry_path, str) or not entry_path or os.path.isabs(entry_path) or entry_path.startswith(("/", "\\")):
            raise ValueError(f"{where}: path must be relative to the repository root")
        if ".." in entry_path.replace("\\", "/").split("/"):
            raise ValueError(f"{where}: path must stay inside the repository")
        if kind not in KINDS:
            raise ValueError(f"{where}: kind must be one of {', '.join(KINDS)}")
        if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise ValueError(f"{where}: sha256 must be 64 lowercase hex characters")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{where}: reason must not be empty")
        allowed.add((normal(entry_path), kind, sha))
    return allowed


def tracked_files():
    result = subprocess.run(["git", "ls-files", "-z"], capture_output=True)
    if result.returncode != 0:
        raise RuntimeError("--all needs a git work tree")
    return [p for p in result.stdout.decode("utf-8", "surrogateescape").split("\0") if p]


def check(paths, allowed):
    """Print hits and a summary; return the number of unlisted hits."""
    problems = checked = skipped = 0
    for path in paths:
        if os.path.islink(path) or not os.path.isfile(path):
            skipped += 1
            continue
        try:
            with open(path, "rb") as handle:
                data = handle.read()
        except OSError:
            skipped += 1
            continue
        text, note = decode(data)
        if text is None:
            skipped += 1
            continue
        checked += 1
        for number, kind, value in find_hits(text):
            if (normal(path), kind, digest(value)) in allowed:
                continue
            print(f"{path}:{number}: {kind}")
            problems += 1
    print(f"personal-data: {checked} file(s) checked, {skipped} skipped, {problems} unlisted hit(s)")
    return problems


def main(argv):
    allowlist = DEFAULT_ALLOWLIST
    paths = []
    use_all = False
    args = list(argv)
    while args:
        arg = args.pop(0)
        if arg == "--allowlist":
            if not args:
                print("personal-data: --allowlist needs a file", file=sys.stderr)
                return 2
            allowlist = args.pop(0)
        elif arg == "--all":
            use_all = True
        else:
            paths.append(arg)
    try:
        allowed = load_allowlist(allowlist)
    except (ValueError, OSError) as error:
        print(f"personal-data: cannot use the allow-list {allowlist}: {error}", file=sys.stderr)
        return 2
    if use_all:
        try:
            paths = tracked_files()
        except (RuntimeError, OSError) as error:
            print(f"personal-data: {error}", file=sys.stderr)
            return 2
    return 1 if check(paths, allowed) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
