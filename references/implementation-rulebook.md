# Architecture And Implementation Rulebook

## Table Of Contents

- Project shape
- Main class lifecycle
- Commands
- Listeners
- Configuration
- Data model
- Placeholders
- Permissions
- Reload behavior
- Error handling
- Code style

## Project Shape

Prefer the existing repo's build style. These source repos use simple Java layouts and build scripts, but Gradle or Maven is acceptable when already present.

Minimum plugin structure:

- Main Java class extending `JavaPlugin`.
- `plugin.yml` or `paper-plugin.yml`.
- Reproducible build script.
- Resource defaults for user-editable config.
- No generated jars committed unless the repo already intentionally stores release artifacts.

Keep the main class small when adding new complex features. Extract services for:

- Economy bridge.
- Vote receiver.
- External API client.
- Storage repository.
- GUI builder/controller.
- Transaction service.
- Report generator.

Small one-file plugins can stay one-file only when behavior is simple and low-risk.

## Main Class Lifecycle

Do not put plugin logic in the main class constructor. Paper's lifecycle docs warn that normal API availability is not guaranteed there. Use `onLoad` only for early non-Bukkit initialization and `onEnable` for registration/startup.

`onEnable` should:

1. Load or create config defaults.
2. Load settings and runtime state.
3. Detect dependencies.
4. Register commands and tab completers.
5. Register listeners.
6. Register PlaceholderAPI expansions only if PlaceholderAPI is enabled.
7. Start scheduled tasks and external listeners.
8. Log enabled status and degraded dependencies.

Avoid heavy world/player/entity interaction during early enable. If a feature needs online player state after other plugins have settled, schedule a delayed task and re-check that the plugin is still enabled.

`onDisable` should:

1. Stop network receivers/executors.
2. Cancel scheduled tasks.
3. Cancel or settle active trades/prompts/transactions.
4. Save state.
5. Avoid starting new async work.

Do not silently continue when a hard dependency is missing for core behavior. Disable the plugin or disable only that feature with clear logs.

## Descriptor And Loading Rules

`plugin.yml` or `paper-plugin.yml` is part of the runtime contract, not documentation.

Descriptor must include:

- `name`.
- `version`.
- `main`.
- `api-version`.
- `commands` for every legacy Bukkit command registered through `getCommand`.
- `permissions` for every permission checked in code where practical.
- `depend` for hard dependencies needed at enable time.
- `softdepend` for optional integrations that change behavior if present.

If `api-version` is missing, modern Paper loads the plugin as legacy and prints warnings. Treat that as a release defect unless maintaining a deliberately legacy plugin.

Only set `folia-supported: true` when the plugin is actually built around Folia-safe schedulers and region/entity ownership rules. The flag alone is not support.

## Commands

Every command handler should follow:

1. Normalize command name with `Locale.ROOT`.
2. Check permission before exposing help for protected subcommands.
3. Check sender type before casting.
4. Validate exact argument count for each subcommand.
5. Parse numbers with helper functions.
6. Reject invalid player names.
7. Resolve targets by UUID when possible.
8. Return `true` after handling errors to avoid Bukkit usage spam.
9. Keep messages consistent with prefix helper.

Do not let command aliases bypass permissions. Route all aliases into the same handler.

For modern Paper command work, prefer Brigadier-style command trees only when the project already targets Paper-specific APIs. For cross-Spigot compatibility, keep Bukkit command registration, but still model commands as a tree internally: root, subcommand, arguments, requirements, executor, suggestions.

Tab completion should:

- Return empty lists for unauthorized users.
- Suggest only relevant subcommands.
- Limit result count.
- Sort case-insensitively.
- Avoid exposing offline/private targets unless intended.

## Listeners

Use event priorities intentionally:

- `LOWEST`: pre-validation or early blocking.
- `NORMAL`: ordinary plugin behavior.
- `HIGH/HIGHEST`: final enforcement after other plugins.
- `MONITOR`: logging only; do not mutate.

Use `ignoreCancelled = true` when a feature should not revive cancelled actions.

Listeners should early-return on:

- Wrong actor type.
- Feature disabled.
- Missing permission.
- Unknown holder/session.
- Invalid world/state.

Do not call unsafe inventory-open/close methods from inside inventory modification events. If a click/drag handler needs to open, close, or re-render an inventory after the event, cancel the event and schedule the UI operation for the next tick.

## Configuration

Create missing defaults without overwriting admin edits.

Use comments/documentation in config files for dangerous settings:

- Reward command templates.
- Webhooks.
- API keys.
- Dynamic market multipliers.
- Runtime state files.
- Generated reports.

Keep secret configs separate from public defaults. Example: `integrations/merra.yml`, `webhooksandai/aiapiinfo.yml`.

Use `saveResource(name, false)` or `saveDefaultConfig()` for first-run defaults. Never pass replace/overwrite behavior during normal startup unless running an explicit migration with backup.

When loading configs:

- Clamp numeric values.
- Normalize enum/string values.
- Convert material names with clear fallback behavior.
- Validate command allowlists.
- Skip invalid entries and log warnings.

Do not crash the whole plugin for one bad optional config item unless it would create an unsafe state.

File load/save can block the tick thread. For large files or frequent saves, write snapshots asynchronously and return to the main thread only for Bukkit state updates. Do not read mutable Bukkit objects from the async save task.

## Data Model

Use UUIDs as stable identities. Names are cached display fields.

Use explicit model classes/records for:

- Listings.
- Orders.
- Bounties.
- Tokens.
- Vote sites.
- Reward items.
- Trade sessions.
- External API states.

Avoid raw maps of maps in gameplay code. Convert YAML to typed objects at load time.

Use immutable snapshots for report generation and async analysis.

## Placeholders

PlaceholderAPI expansions must:

- Register only if PlaceholderAPI is enabled.
- Return empty strings for missing players.
- Avoid expensive work on placeholder calls.
- Use cached values for external points/status.
- Never mutate state as a side effect of a placeholder request.

Do not let placeholder text include secrets or raw unescaped external data.

Placeholder calls can be frequent. Keep them side-effect free, bounded, and cache-backed. Never perform HTTP, SQL scans, or file saves directly inside a placeholder method.

## Permissions

Define permissions in `plugin.yml` where supported. Check them in code regardless.

Permission naming pattern:

- `<plugin>.use` for basic use.
- `<plugin>.admin` for all admin operations.
- `<plugin>.reload` for reload.
- `<plugin>.give` for grant commands.
- `<plugin>.<feature>` for separate user surfaces.

Prefer specific permissions over broad admin checks for routine user features.

## Reload Behavior

Reload should:

- Reload config.
- Rebuild cached config-derived objects.
- Reconnect integrations if config changed.
- Restart network listeners only if needed.
- Preserve active player value safely or cancel/refund sessions.
- Re-register command suggestions if dynamic.

Do not reload while a transaction is half-complete. Block, defer, or cancel safely.

## Error Handling

For player errors, send concise messages.

For staff/debug errors, log enough context:

- Player name/UUID.
- Feature.
- Item/listing/order id.
- Amount.
- Reason.
- External status.

Do not swallow exceptions silently in value-transfer paths.

For optional integrations, fail closed and hide dependent shop categories/items if unavailable.

## Code Style

Use `Locale.ROOT` for programmatic lower/upper case.

Use helper functions for repeated parsing, colorizing, prefixing, money formatting, safe filenames, JSON escaping, HTML escaping, and secret redaction.

Use constants for GUI sizes, slots, cache durations, distance limits, and permissions.

Do not duplicate command aliases with separate logic.

Avoid global mutable state for pending player prompts unless cleanup exists on quit, close, timeout, reload, and disable.
