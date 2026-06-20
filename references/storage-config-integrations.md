# Storage, Config, Async, And Integration Rules

## YAML Storage

Use YAML for small/medium state and admin-editable configs.

Rules:

- Create missing parent folders.
- Create defaults only if missing.
- Load into typed structures.
- Save after meaningful state mutations.
- Keep runtime state separate from admin config.
- Add comments or companion docs in generated files for dangerous settings.

Do not use raw user input as YAML path. Sanitize service names and free text.

Paper's configuration docs note that YAML paths are dot-separated. That makes dots in user-provided service names, player labels, item keys, or external ids dangerous unless escaped or replaced before storage.

For frequent runtime state, use debounced saves:

1. Mutate authoritative state on the main thread.
2. Copy a plain immutable snapshot.
3. Save the snapshot asynchronously.
4. Log failures and keep dirty state for retry.

Do not asynchronously serialize live `Player`, `Inventory`, `World`, `Entity`, or mutable plugin model objects.

## SQLite Storage

Use SQLite when:

- State grows large.
- Queries are frequent.
- Multiple data types need indexing.
- YAML save frequency would become risky.

Rules:

- Use a single repository/service boundary for database access.
- Use prepared statements.
- Create schema on startup.
- Use transactions for multi-row updates.
- Do not concatenate user values into SQL.
- If choosing dynamic column names, choose from a hard-coded allowlist.
- Close `Connection`, `PreparedStatement`, and `ResultSet` with try-with-resources.
- Keep database calls off the main thread unless they are rare and proven cheap.

## Migration Rules

When changing storage:

- Keep old file readable.
- Migrate once.
- Preserve backup.
- Log what migrated.
- Do not delete old data automatically unless explicitly requested.
- Make migration idempotent.

## Config Defaults

Public defaults must be safe:

- Features that need secrets disabled.
- Secret fields blank.
- Command security enabled.
- Conservative prices and limits.
- Runtime managed files labelled.
- Webhooks disabled.
- AI/external analysis disabled unless configured.

## External Integrations

Vault:

- Detect provider.
- Fail purchases if unavailable.
- Reconnect lazily.

LuckPerms:

- Prefer API over commands when practical.
- If commands are used, validate player name/group/permission.
- Save users after mutations.

PlaceholderAPI:

- Optional dependency.
- Register only when enabled.
- Do not fail plugin if missing unless placeholders are core.

Votifier:

- Network listener must be lifecycle-managed.
- Packet parsing off-thread, Bukkit work on-thread.

HTTP APIs:

- Use connect/read timeouts.
- Use HTTPS.
- Bound response sizes where practical.
- Parse status fields explicitly.
- Redact secrets in logs.

Discord webhooks:

- Keep URLs out of jars and defaults.
- Trim payloads.
- Redact secrets.

AI APIs:

- Redact secrets before request.
- Avoid sending full configs if not needed.
- Use clear prompts that flag dupes/arbitrage/unsafe config.
- Fail gracefully if unavailable.

Plugin messaging:

- Register outgoing/incoming channels during enable.
- Treat incoming plugin messages as untrusted binary input.
- Bound message length before parsing.
- Validate subchannel names and argument counts.
- Remember proxy plugin messages require at least one connected player for many send paths.

## Async Rules

Use `Bukkit.getScheduler().runTask(plugin, ...)` to return to main thread.

Use `runTaskAsynchronously` only for IO/CPU work that does not touch Bukkit state.

If async task reads plugin mutable state, pass an immutable snapshot.

For Folia-compatible plugins, do not assume one global main thread. Use global, region, entity, or async scheduler based on the owner of the data being touched. Do not mark `folia-supported: true` until every scheduler, teleport, entity, block, and world access path has been audited.

On disable:

- Cancel Bukkit tasks.
- Stop executors.
- Close sockets.
- Stop report generation if possible.

## Files And Paths

Use safe file names for generated reports:

- Replace anything except letters, digits, `.`, `_`, and `-`.
- Do not allow path separators.
- Keep generated files under plugin data folder.

Do not let config choose arbitrary output paths unless heavily constrained.

## Report Generation

Reports should:

- Use snapshots.
- Redact secrets.
- Limit retained files.
- Limit dashboard/history size.
- Avoid blocking main thread with heavy generation.
- Keep local report and webhook report modes separate.

Report findings should be advisory unless they detect hard blockers like secrets or compromise markers.
