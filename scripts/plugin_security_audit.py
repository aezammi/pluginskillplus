#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

TEXT_SUFFIXES = {".java", ".yml", ".yaml", ".json", ".properties", ".txt", ".xml", ".toml", ".cfg", ".conf"}
RESOURCE_SUFFIXES = {".yml", ".yaml", ".json", ".properties", ".toml", ".cfg", ".conf"}

BLOCKERS = [
    ("runtime-exec", re.compile(r"Runtime\s*\.\s*(getRuntime\s*\(\s*\)\s*\.\s*)?exec|ProcessBuilder", re.I), "OS command execution"),
    ("url-classloader", re.compile(r"URLClassLoader|java/net/URLClassLoader", re.I), "runtime class loading"),
    ("discord-webhook", re.compile(r"discord\.com/api/webhooks", re.I), "hard-coded Discord webhook"),
    ("remote-jar-endpoint", re.compile(r"panel\.bstats\.co/downloads|api\.ipify\.org", re.I), "known suspicious remote endpoint"),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"), "GitHub token-like secret"),
    ("openai-key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "OpenAI-compatible key-like secret"),
    ("google-key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "Google API key-like secret"),
]

SECRET_ASSIGNMENT = re.compile(
    r"""(?ix)
    ^\s*(?![#;])
    ["']?
    (?P<key>[A-Za-z0-9_.-]*(?:api[-_ ]?key|api[-_ ]?token|token|password|passwd|secret|bearer|webhook)[A-Za-z0-9_.-]*)
    ["']?\s*[:=]\s*["']?(?P<value>[^"'\s#,;]+)
    """
)

PLACEHOLDERS = {
    "", "null", "none", "false", "true", "changeme", "change_me", "change-me", "replace-me",
    "redacted", "[redacted]", "<redacted>", "example", "example-token", "your-token", "your-api-key",
    "your_api_key", "your-password", "password", "token", "apikey", "secret", "webhook-url"
}

@dataclass(frozen=True)
class Finding:
    path: str
    line: int | None
    rule: str
    detail: str
    severity: str = "blocker"

    def render(self) -> str:
        loc = self.path if self.line is None else f"{self.path}:{self.line}"
        return f"{loc} [{self.rule}] {self.detail}"

def iter_files(root: Path) -> Iterable[tuple[str, bytes, bool]]:
    if root.is_file() and root.suffix.lower() == ".jar":
        with zipfile.ZipFile(root) as jar:
            for name in jar.namelist():
                if name.endswith("/"):
                    continue
                try:
                    yield name, jar.read(name), True
                except Exception:
                    continue
        return
    if root.is_file():
        yield str(root), root.read_bytes(), False
        return
    for path in root.rglob("*"):
        if path.is_file() and ".git" not in path.parts and "build" not in path.parts:
            try:
                yield str(path), path.read_bytes(), False
            except Exception:
                continue

def looks_placeholder(value: str) -> bool:
    cleaned = value.strip().strip("'\"").lower()
    if cleaned in PLACEHOLDERS:
        return True
    if cleaned.startswith("your-") or cleaned.startswith("example-"):
        return True
    return False

def scan_text(name: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    suffix = Path(name).suffix.lower()
    for i, line in enumerate(text.splitlines(), 1):
        for rule, pattern, detail in BLOCKERS:
            if pattern.search(line):
                findings.append(Finding(name, i, rule, detail))
        match = SECRET_ASSIGNMENT.search(line) if suffix in RESOURCE_SUFFIXES else None
        if match and not looks_placeholder(match.group("value")) and len(match.group("value")) >= 8:
            findings.append(Finding(name, i, "secret-assignment", f"real-looking value assigned to {match.group('key')}"))
        if "Bukkit.dispatchCommand" in line and "isSafe" not in line and "valid" not in line:
            findings.append(Finding(name, i, "review-command-dispatch", "review command root allowlist and placeholder validation", "review"))
    return findings

def scan_binary_name(name: str) -> list[Finding]:
    findings: list[Finding] = []
    lowered = name.lower()
    for marker in ("com/thiccindustries/", "javassist/", "org/bukkit/plugin/plugin.class"):
        if marker in lowered:
            findings.append(Finding(name, None, "blocked-jar-marker", f"blocked packaged marker {marker}"))
    return findings

def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Minecraft plugin source or jar for common release blockers.")
    parser.add_argument("path")
    parser.add_argument("--max-findings", type=int, default=120)
    args = parser.parse_args()

    root = Path(args.path)
    if not root.exists():
        print(f"missing path: {root}", file=sys.stderr)
        return 2

    findings: list[Finding] = []
    for name, data, in_jar in iter_files(root):
        findings.extend(scan_binary_name(name))
        suffix = Path(name).suffix.lower()
        if suffix in TEXT_SUFFIXES or suffix == ".java":
            try:
                findings.extend(scan_text(name, data.decode("utf-8", errors="replace")))
            except Exception:
                pass
        elif in_jar:
            text = data.decode("latin1", errors="ignore")
            for rule, pattern, detail in BLOCKERS:
                if pattern.search(text):
                    findings.append(Finding(name, None, rule, detail))

    if findings:
        blockers = [finding for finding in findings if finding.severity == "blocker"]
        reviews = [finding for finding in findings if finding.severity != "blocker"]
        status = "failed" if blockers else "completed with review finding(s)"
        print(f"Plugin security audit {status}: {len(blockers)} blocker(s), {len(reviews)} review finding(s).")
        for finding in findings[: args.max_findings]:
            print("  - " + finding.render())
        if len(findings) > args.max_findings:
            print(f"  ... {len(findings) - args.max_findings} more")
        return 1 if blockers else 0
    print("Plugin security audit passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
