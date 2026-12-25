#!/usr/bin/env python3
"""Validate the Flyga plugin package: manifest, MCP config, skills, and content scans.

Environment:
  DENYLIST           Optional newline-separated list of case-insensitive regular
                     expressions. Tracked text files are checked against each one.
                     Supplied in CI from a repository Actions secret.
  DENYLIST_OPTIONAL  Set to "true" when the denylist cannot be provided (for
                     example, pull requests from forks, which do not receive
                     repository secrets). If DENYLIST is empty in that case, the
                     denylist check is skipped with a warning. Otherwise an empty
                     DENYLIST fails the run.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXPECTED_REPOSITORY = "https://github.com/FlygaLabs/flyga-grok-plugin"
REQUIRED_FIELDS = ["name", "displayName", "version", "description", "logo", "skills", "mcpServers"]
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
                    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")

# Generic patterns for credentials that must never be committed.
SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("assigned secret", re.compile(
        r"(?i)\b(?:api[_-]?key|client[_-]?secret|secret|password|token)\b\s*[:=]\s*[\"'`]?[A-Za-z0-9_\-]{20,}")),
]

errors = []
warnings = []


def fail(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load_denylist():
    """Return compiled denylist patterns, or None if the check should be skipped."""
    raw = os.environ.get("DENYLIST", "")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if not lines:
        optional = os.environ.get("DENYLIST_OPTIONAL", "").strip().lower() in ("1", "true", "yes")
        if optional:
            warn("DENYLIST is not available for this run (pull requests from forks do not "
                 "receive repository secrets); skipping the denylist check.")
            return None
        fail("DENYLIST is empty; the denylist check cannot run.")
        return None
    patterns = []
    for n, line in enumerate(lines, 1):
        try:
            patterns.append(re.compile(line, re.I))
        except re.error:
            # Do not echo the pattern itself.
            fail(f"DENYLIST entry {n} is not a valid regular expression.")
    return patterns


def load_json(rel):
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        fail(f"{rel}: file not found")
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        fail(f"{rel}: invalid JSON ({e})")
        return None


def resolve(base_dir, value):
    return os.path.normpath(os.path.join(ROOT, base_dir, value))


def check_manifest():
    rel = ".cursor-plugin/plugin.json"
    m = load_json(rel)
    if m is None:
        return None
    if not isinstance(m, dict):
        fail(f"{rel}: top level must be an object")
        return None
    for field in REQUIRED_FIELDS:
        v = m.get(field)
        if v is None or (isinstance(v, str) and not v.strip()):
            fail(f"{rel}: missing required field '{field}'")
    version = m.get("version")
    if isinstance(version, str) and not SEMVER.match(version):
        fail(f"{rel}: version '{version}' is not valid semver")
    if m.get("repository") != EXPECTED_REPOSITORY:
        fail(f"{rel}: repository must be {EXPECTED_REPOSITORY}")
    logo = m.get("logo")
    if isinstance(logo, str) and logo and not os.path.isfile(resolve("", logo)):
        fail(f"{rel}: logo file '{logo}' does not exist")
    skills = m.get("skills")
    if isinstance(skills, str) and skills and not os.path.isdir(resolve("", skills)):
        fail(f"{rel}: skills directory '{skills}' does not exist")
    return m


def parse_front_matter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    key = None
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            key = match.group(1)
            fields[key] = match.group(2).strip().strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return None  # no closing delimiter


def check_skills(manifest):
    skills_dir = os.path.join(ROOT, "skills")
    if manifest and isinstance(manifest.get("skills"), str) and manifest["skills"]:
        skills_dir = resolve("", manifest["skills"])
    if not os.path.isdir(skills_dir):
        fail("skills directory not found")
        return
    folders = sorted(d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)))
    if not folders:
        fail("no skill folders found")
    for folder in folders:
        path = os.path.join(skills_dir, folder, "SKILL.md")
        rel = os.path.relpath(path, ROOT)
        if not os.path.isfile(path):
            fail(f"{rel}: missing SKILL.md")
            continue
        with open(path, encoding="utf-8") as f:
            fm = parse_front_matter(f.read())
        if fm is None:
            fail(f"{rel}: missing YAML front matter")
            continue
        for field in ("name", "description"):
            if not fm.get(field):
                fail(f"{rel}: front matter missing '{field}'")
        if fm.get("name") and fm["name"] != folder:
            fail(f"{rel}: front matter name '{fm['name']}' does not match folder '{folder}'")


def check_mcp(manifest):
    rel = "mcp.json"
    if manifest and isinstance(manifest.get("mcpServers"), str):
        rel = os.path.relpath(resolve("", manifest["mcpServers"]), ROOT)
    cfg = load_json(rel)
    if cfg is None:
        return
    servers = cfg.get("mcpServers") if isinstance(cfg, dict) else None
    if not isinstance(servers, dict) or not servers:
        fail(f"{rel}: no mcpServers defined")
        return
    for name, server in servers.items():
        if not isinstance(server, dict):
            fail(f"{rel}: server '{name}' must be an object")
            continue
        url = server.get("url")
        if not isinstance(url, str) or not url.startswith("https://"):
            fail(f"{rel}: server '{name}' url must use https")


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return [p.decode("utf-8") for p in out.split(b"\0") if p]


def scan_content(denylist):
    for rel in tracked_files():
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                text = f.read()
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue  # binary or removed file
        for n, line in enumerate(text.splitlines(), 1):
            for i, pat in enumerate(denylist or [], 1):
                if pat.search(line):
                    # Report the entry number, not the pattern, so CI logs stay generic.
                    fail(f"{rel}:{n}: matches denylist entry {i}")
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    fail(f"{rel}:{n}: looks like a secret ({label})")


def main():
    denylist = load_denylist()
    manifest = check_manifest()
    check_skills(manifest)
    check_mcp(manifest)
    scan_content(denylist)
    for w in warnings:
        print(f"::warning::{w}")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        print(f"\n{len(errors)} problem(s) found.")
        return 1
    print("Plugin package checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
