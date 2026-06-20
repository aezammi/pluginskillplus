---
name: pluginskillplus
description: Build, extend, review, harden, debug, and release secure Minecraft Paper/Spigot plugins, especially MCNP-style in-house plugins with economy flows, GUI inventories, vote rewards, command rewards, PlaceholderAPI, LuckPerms, Vault, Merra-style external point systems, YAML/SQLite storage, anti-dupe protections, and marketplace release preflight checks. Use when Codex is asked to create or modify a Java Minecraft plugin, audit a plugin for exploits or dupes, design plugin architecture, add shop/trade/bounty/voting/reward features, prepare a plugin for deployment, or write plugin development guidelines.
---

# PluginSkillPlus

Use this skill as a practical engineering rulebook for secure Paper plugin development. It is based on lessons from three in-house plugins:

- ShopPlus: shop, auction/listing, orders, trades, Merra/vote shops, reports, release preflight.
- DuelsPlusBounty: bounty economy flow, KOTH/bounty token commands, PlaceholderAPI, GUI display.
- CorePlus: prefix unlocks, LuckPerms integration, vote receiver, vote points, PlaceholderAPI.

## Operating Workflow

1. Identify the plugin domain before editing: economy, inventory GUI, commands, permissions, rewards, external API, storage, placeholders, scheduled tasks, or release.
2. Read only the relevant reference chapters:
   - Security and anti-dupe: `references/security-rulebook.md`
   - Architecture and implementation standards: `references/implementation-rulebook.md`
   - Economy, rewards, shops, trades, and player markets: `references/economy-and-rewards.md`
   - Inventories, GUIs, item safety, and player interaction: `references/inventory-and-items.md`
   - Storage, config, migration, async, and external integrations: `references/storage-config-integrations.md`
   - Modern Paper API research and platform rules: `references/modern-paper-research.md`
   - Dependency and integration rules: `references/dependency-integrations.md`
   - Testing, deployment, and release gates: `references/testing-release.md`
   - Exhaustive engineering checklist: `references/exhaustive-checklists.md`
   - AI development workflow for ambiguous requests: `references/ai-development-workflow.md`
   - Lessons extracted from the three source repos: `references/source-lessons.md`
   - Primary research sources used to maintain this skill: `references/research-sources.md`
3. Inspect the current source before changing behavior. Prefer established package layout, command style, config layout, naming, and build script style.
4. Treat every player-controlled value as hostile: command text, item metadata, inventory clicks, chat/sign prompts, usernames, external packets, YAML paths, webhook payloads, and API responses.
5. Model every value-transfer feature as a transaction: validate, reserve/charge, mutate state, deliver, save, log, and compensate/refund when possible.
6. Never mark work complete until build and focused security checks pass. For Java plugins, compile the jar and run `scripts/plugin_security_audit.py` on the repo or jar.

## Non-Negotiable Development Rules

- Do not ship secrets, live webhooks, API keys, database passwords, tokens, or internal URLs in source, default configs, jars, examples, logs, or generated reports.
- Do not execute configurable reward commands unless the command root is allowlisted or an equivalent strict policy exists.
- Do not spend money, points, tokens, keys, items, or external balances without checking finite positive values, permissions, limits, current balance, and failure behavior.
- Do not give items before payment/state mutation is known to be valid. Do not delete player items before the new authoritative state is saved or compensatable.
- Do not rely on inventory titles to identify GUIs. Use explicit `InventoryHolder` objects or another unforgeable marker.
- Do not let players move items into GUI control slots. Cancel clicks/drags for all managed GUI areas and explicitly allow only intended player inventory movement.
- Do not use Bukkit API from arbitrary async threads. Move back to the main thread before touching players, inventories, worlds, plugins, commands, or Bukkit-owned state.
- Do not parse or store YAML keys from raw user input without sanitizing path separators and special characters.
- Do not use `Runtime.exec`, `ProcessBuilder`, runtime class loading, remote jar downloading, hidden network beacons, or updater code in normal gameplay plugins.
- Do not trust external vote packets, webhooks, or API callbacks without signature/token validation, replay protection when applicable, length limits, and bounded parsing.
- Do not release a jar copied from `plugins/` as source of truth. Build from clean source, scan the artifact, stop the server before replacing jars, and verify startup.

## Standard Task Flow

### New Plugin

1. Create a minimal plugin with one main class, `plugin.yml` or `paper-plugin.yml`, config defaults, and a reproducible build script.
2. Define permissions first. Every command and GUI entry point must state who can use it.
3. Define storage ownership. Decide which files are user-editable config, runtime state, generated reports, migration outputs, and secret-only local config.
4. Implement command parsing with strict argument count, type parsing helpers, permission checks, sender checks, and tab completion that respects permissions.
5. Implement listeners with early returns, `ignoreCancelled` when appropriate, and exact event priorities for the intended behavior.
6. Add focused tests or dry-run checks for the risky paths: economy transactions, reward commands, GUI movement, config loading, and disable/reload.
7. Build, scan, and write deployment notes only if the user asks for docs outside the skill.

### Existing Plugin Change

1. Read the relevant command/listener/storage path and the matching config defaults.
2. Identify invariants that must remain true after the change.
3. Patch the smallest area that preserves existing behavior.
4. Update defaults, migrations, reload behavior, tab completion, permissions, and messages when a feature surface changes.
5. Build and run the audit script. If build cannot run, explain exactly why.

### Security Review

1. Search for transfer points: `withdraw`, `deposit`, `addItem`, `removeItem`, `dispatchCommand`, `setCancelled`, `Async`, `HttpURLConnection`, `Socket`, `PreparedStatement`, `YamlConfiguration`, `save`, `load`, `PlaceholderAPI`, `LuckPerms`.
2. Check each transfer against the security rulebook.
3. Produce findings first with file and line references. Prioritize exploitable dupes, arbitrary command execution, permission bypasses, secret exposure, async Bukkit access, and broken refunds.
4. Patch only when the user asked for a fix, then verify.

## Scripts

- `scripts/plugin_security_audit.py <path>` scans source trees or jars for common plugin release blockers: hard-coded secrets, webhook URLs, dangerous runtime execution, URLClassLoader, suspicious remote jar endpoints, unsafe command dispatch patterns, and missing GUI cancellation hints.
- `scripts/plugin_rulebook_check.py <path>` runs lightweight source-structure checks and prints implementation reminders for plugin.yml fields, command registration, permissions, event listeners, GUI drag coverage, storage files, scheduler/Folia risks, and build artifacts.

Scripts are not a substitute for reasoning. Use them as a deterministic gate after reading the relevant source.

## Source Memory

Carry these design lessons forward:

- ShopPlus uses command security allowlists for Merra/vote reward commands. Reuse that pattern whenever config can run console commands.
- ShopPlus validates Merra spend requests through an external authority and includes idempotency data. For external balances, the Minecraft server should request a spend, not become the source of truth.
- ShopPlus clones display/listing items before mutating lore. Never mutate authoritative item stacks just to render UI.
- ShopPlus checks inventory capacity before purchase and drops leftovers only after controlled delivery. Preserve value delivery semantics.
- DuelsPlus withdraws bounty funds before recording the bounty and saves immediately. For player-funded bounties, the reward pool must be backed by an actual withdrawal.
- DuelsPlus refunds KOTH tokens if the forced start command cannot dispatch. Any token-consuming command wrapper needs a refund path.
- CorePlus moves network vote packets to the Bukkit main thread before processing rewards. Async IO can parse packets, but gameplay mutations must be synchronous.
- CorePlus verifies Votifier v2 HMAC signatures and packet sizes. External packets need signature checks and bounds.
- All three plugins use explicit permissions and tab completion filtering. Do not leak admin-only operations through suggestions.
