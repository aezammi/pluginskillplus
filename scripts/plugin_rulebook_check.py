#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")

def main() -> int:
    parser = argparse.ArgumentParser(description="Print lightweight Minecraft plugin implementation checks.")
    parser.add_argument("path")
    args = parser.parse_args()
    root = Path(args.path)
    java_files = list(root.rglob("*.java")) if root.is_dir() else [root]
    plugin_yml = list(root.rglob("plugin.yml")) + list(root.rglob("paper-plugin.yml")) if root.is_dir() else []
    text = "\n".join(read(p) for p in java_files if p.is_file())
    descriptor_text = "\n".join(read(p) for p in plugin_yml if p.is_file())

    checks = [
        ("commands", "onCommand" in text or "CommandExecutor" in text),
        ("tab-completion", "onTabComplete" in text or "TabCompleter" in text),
        ("permissions", "hasPermission" in text),
        ("inventory-click", "InventoryClickEvent" in text),
        ("inventory-drag", "InventoryDragEvent" in text),
        ("holders", "InventoryHolder" in text),
        ("disable-save-cleanup", "onDisable" in text and ("save" in text or "cancel" in text or "stop" in text)),
        ("async-main-thread-return", "runTask(" in text or "runTaskLater" in text or "runTaskTimer" in text),
        ("config-load", "YamlConfiguration" in text or "getConfig()" in text),
        ("sql-prepared-statements", ("DriverManager" not in text) or "PreparedStatement" in text),
    ]

    print(f"PluginSkillPlus rulebook check for {root}")
    for name, ok in checks:
        print(f"  {'OK ' if ok else 'TODO'} {name}")
    if not plugin_yml:
        print("  TODO plugin.yml or paper-plugin.yml not found")
    else:
        print("  OK  plugin descriptor found: " + ", ".join(str(p) for p in plugin_yml[:3]))
        for field in ("name:", "version:", "main:", "api-version:"):
            if field not in descriptor_text:
                print(f"  TODO descriptor missing {field}")

    command_names = set(re.findall(r'getCommand\("([^"]+)"\)', text))
    descriptor_commands = set()
    in_commands = False
    for line in descriptor_text.splitlines():
        if re.match(r"^commands:\s*$", line):
            in_commands = True
            continue
        if in_commands and line and not line.startswith((" ", "\t")):
            in_commands = False
        if in_commands:
            match = re.match(r"^\s{2,}([A-Za-z0-9_.:-]+):\s*$", line)
            if match:
                descriptor_commands.add(match.group(1))
    for command in sorted(command_names - descriptor_commands):
        print(f"  TODO getCommand(\"{command}\") not found under descriptor commands")

    dispatches = [m.start() for m in re.finditer(r"Bukkit\.dispatchCommand", text)]
    if dispatches:
        print("  REVIEW command dispatch exists; verify allowlisted roots and safe placeholders")
    if "InventoryClickEvent" in text and "InventoryDragEvent" not in text:
        print("  REVIEW click GUI exists without drag handler; drag dupe risk")
    if "folia-supported: true" in descriptor_text and ("Bukkit.getScheduler()" in text or "BukkitScheduler" in text):
        print("  REVIEW folia-supported true with BukkitScheduler references; audit scheduler ownership")
    if "runTaskAsynchronously" in text or "runTaskTimerAsynchronously" in text:
        print("  REVIEW async scheduler used; verify no Bukkit API access inside async task")
    if "AsyncPlayerChatEvent" in text:
        print("  REVIEW AsyncPlayerChatEvent used; prefer modern AsyncChatEvent on current Paper")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
