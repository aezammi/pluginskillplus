<div align="center">

# PluginSkillPlus

### Secure Minecraft plugin development rulebook for AI agents

Build, review, harden, and release Paper/Spigot plugins with strict coverage for economy flows, inventory GUIs, reward commands, voting, storage, external APIs, anti-dupe behavior, and release security.

[![Validate](https://github.com/aezammi/pluginskillplus/actions/workflows/validate.yml/badge.svg)](https://github.com/aezammi/pluginskillplus/actions/workflows/validate.yml)
![Skill](https://img.shields.io/badge/Codex%20Skill-ready-2f855a)
![Minecraft](https://img.shields.io/badge/Minecraft-Paper%20%2F%20Spigot-3b82f6)
![Security](https://img.shields.io/badge/focus-anti--dupe%20%26%20secure%20rewards-b91c1c)

</div>

---

## What This Is

PluginSkillPlus is an installable Codex skill for building secure Minecraft server plugins. It turns hard-earned engineering lessons from ShopPlus, DuelsPlusBounty, and CorePlus into a reusable rulebook that future AI agents can follow when the prompt is incomplete or high risk.

It is not a vague checklist. It gives concrete rules for the exact places Minecraft plugins usually break: inventory movement, economy transactions, console reward commands, vote packets, external point systems, YAML/SQLite storage, PlaceholderAPI, LuckPerms, Vault, reload behavior, and release scanning.

## Built From Real Plugin Lessons

| Source plugin | What the skill learned |
| --- | --- |
| ShopPlus | Shop GUIs, player listings, orders, trades, Merra/vote shops, report generation, command allowlists, external spend validation, secret redaction, release preflight |
| DuelsPlusBounty | Bounty economy flow, KOTH token refunds, command parsing, PlaceholderAPI, permission-filtered tab completion, GUI read-only handling |
| CorePlus | Prefix unlocks, LuckPerms integration, vote receiver security, HMAC packet validation, vote points, safe reward processing |

## What It Helps Build

| Area | Coverage |
| --- | --- |
| Economy | Vault withdrawals/deposits, finite amount validation, refund paths, transaction ordering |
| GUIs | `InventoryHolder` identity, click/drag cancellation, shift-click/number-key/drop handling, close/quit cleanup |
| Rewards | Command root allowlists, safe placeholders, token spends, vote shops, external point purchases |
| Anti-dupe | Listings, trades, sell menus, orders, inventory capacity checks, reload/disable behavior |
| Integrations | PlaceholderAPI, LuckPerms, Vault, Votifier-style vote receivers, HTTP APIs, Discord webhooks |
| Storage | YAML path sanitization, SQLite prepared statements, migrations, runtime state separation |
| Release | Source and jar scanning, secret checks, suspicious loader checks, deployment rules |
| Modern Paper | Lifecycle rules, `plugin.yml`, PDC, custom holders, scheduler/Folia guidance, async chat, plugin messaging |

## Install

Clone the skill into your Codex skills directory:

```bash
git clone https://github.com/aezammi/pluginskillplus.git "${CODEX_HOME:-$HOME/.codex}/skills/pluginskillplus"
```

Then invoke it in a prompt:

```text
Use $pluginskillplus to build a secure Paper plugin with a shop GUI and Vault economy support.
```

## Repository Layout

```text
pluginskillplus/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── security-rulebook.md
│   ├── implementation-rulebook.md
│   ├── economy-and-rewards.md
│   ├── inventory-and-items.md
│   ├── storage-config-integrations.md
│   ├── modern-paper-research.md
│   ├── dependency-integrations.md
│   ├── testing-release.md
│   ├── exhaustive-checklists.md
│   ├── ai-development-workflow.md
│   ├── source-lessons.md
│   └── research-sources.md
└── scripts/
    ├── plugin_security_audit.py
    └── plugin_rulebook_check.py
```

## Included Scripts

Run a release-focused security scan:

```bash
python3 scripts/plugin_security_audit.py /path/to/plugin-or-jar
```

Run a structural rulebook check:

```bash
python3 scripts/plugin_rulebook_check.py /path/to/plugin-source
```

The scripts are gates, not replacements for engineering review. The skill tells the agent how to reason through the dangerous paths after the scripts point at them.

## Rulebook Highlights

- Treat every value-transfer feature as a transaction: validate, charge/reserve, mutate state, deliver, save, log, and compensate when possible.
- Never identify custom inventories by title alone; use explicit holders.
- Cancel both click and drag paths for managed GUI areas.
- Validate reward commands before spending money, points, or tokens.
- Keep command roots allowlisted when configs can dispatch console commands.
- Move back to the Bukkit main thread before touching players, inventories, worlds, plugins, commands, or Bukkit-owned state.
- Never ship live secrets, webhooks, API keys, database passwords, tokens, internal URLs, or copied production configs.
- Build from clean source, scan the artifact, stop the server before replacing jars, and verify startup.

## Example Prompts

```text
Use $pluginskillplus to review this bounty plugin for dupes and unsafe command execution.
```

```text
Use $pluginskillplus to add a vote shop category that spends points safely and blocks unsafe reward commands.
```

```text
Use $pluginskillplus to design a secure player auction house with Vault, YAML storage, and GUI pagination.
```

## Philosophy

Minecraft plugin bugs are usually not syntax bugs. They are transaction bugs, trust-boundary bugs, reload bugs, and weird-inventory-action bugs. PluginSkillPlus exists so an AI agent remembers those failure modes before writing code.
