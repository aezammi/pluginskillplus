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

    dispatches = [m.start() for m in re.finditer(r"Bukkit\.dispatchCommand", text)]
    if dispatches:
        print("  REVIEW command dispatch exists; verify allowlisted roots and safe placeholders")
    if "InventoryClickEvent" in text and "InventoryDragEvent" not in text:
        print("  REVIEW click GUI exists without drag handler; drag dupe risk")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
