# Modern Paper API Research Rules

This chapter captures current Paper/Javadocs guidance that should change how future AI agents build plugins.

## Lifecycle

- Do not write plugin logic in the main class constructor.
- Use `onLoad` only for early initialization that does not require normal Bukkit runtime APIs.
- Use `onEnable` for commands, listeners, placeholders, dependency setup, config load, task start, and socket start.
- Use `onDisable` for saving data, closing database connections, closing sockets, stopping executors, and canceling transactions.
- If startup needs online player state or other plugin state, delay it and re-check conditions.

## plugin.yml And paper-plugin.yml

Descriptor fields are runtime behavior:

- `name`, `version`, and `main` are required.
- `api-version` should be present for modern servers.
- Missing `api-version` means legacy loading behavior.
- `depend` blocks plugin load when dependency is absent.
- `softdepend` orders optional integrations without making them mandatory.
- `libraries` can load Maven Central libraries, but security-sensitive or shaded libraries still require review.
- `commands` and `permissions` must match code.

Do not set `folia-supported: true` unless the scheduler and world/entity access model is actually Folia-safe.

## Scheduling

Paper's normal scheduler is for non-Folia Bukkit servers.

Rules:

- Sync scheduler: Bukkit/world/player/inventory work.
- Async scheduler: HTTP, socket, database, file IO, report generation, CPU work on plain snapshots.
- Async tasks must not access Bukkit APIs.
- Long tick work should be split or moved to async snapshots.
- Repeating tasks must store `BukkitTask` and cancel on disable when they own resources.
- One second is 20 ticks on normal Paper, but never assume wall-clock precision during lag.

## Folia

Folia splits world work by region. A plugin cannot become Folia-safe by adding only a descriptor flag.

Folia-safe design requires:

- Entity-owned work through entity scheduler.
- Location/block work through region scheduler.
- Global non-world work through global scheduler.
- IO through async scheduler.
- No cross-region shared mutation without explicit design.
- No assumption that all gameplay code runs on one main thread.

If the target server is normal Paper, keep BukkitScheduler. If the target may be Folia, introduce a scheduler abstraction before feature code spreads.

## InventoryHolders

Use custom `InventoryHolder` classes/records for all plugin GUIs.

Holder should store:

- GUI kind.
- Page.
- Category key.
- Transaction/listing/order/session id.
- Immutable open-time context when needed.

Do not identify GUI by title, because other plugins or players can create matching names.

## Inventory Events

Inventory click and drag events occur while inventory mutation is in progress.

Rules:

- Cancel first for managed top slots.
- Do not immediately open/close inventories inside the event when avoidable.
- Schedule open/close/re-render for next tick.
- Drag cancellation prevents the drag result from applying.
- If changing dragged slots, cancel and apply controlled changes later.

## Persistent Data Container

Use PDC for plugin-owned tags on supported holders such as item meta, item stacks, entities, worlds, chunks, tile states, and offline players.

Rules:

- Use stable `NamespacedKey` constants.
- Do not use lore as an authority marker.
- Store only compact data.
- Treat PDC as an identifier or metadata pointer, not a replacement for full transaction storage.
- Be careful when moving data between holder types; copying is not always automatic.
- Keep compatibility code for older API versions that require item meta access instead of newer item stack PDC helpers.

## Configuration

YAML configs use dot-separated paths.

Rules:

- Save default resources only if missing.
- Do not overwrite admin config on normal startup.
- Call save after setting config data.
- Split large configs by ownership and edit frequency.
- Avoid frequent synchronous saves of large files on the tick thread.
- Sanitize path segments from service names, item keys, and user input.

## Databases

Use databases for larger or more concurrent plugin data.

Rules:

- SQLite/H2 fit smaller file-based local data.
- MySQL/MariaDB/PostgreSQL fit larger networked data with pooling.
- Paper bundles SQLite's JDBC driver, but external pools/libraries may need shading or library loading.
- Always use prepared statements for user values.
- Use transactions for multi-row value transfers.
- Close resources with try-with-resources.

## Chat And Prompts

Modern Paper uses `AsyncChatEvent` for chat handling.

Rules:

- Treat chat prompt events as asynchronous.
- Parse text only in the async context.
- Schedule Bukkit mutations back to the correct scheduler.
- Prefer menus or dialogs for controlled input when available.
- Avoid new usage of deprecated Bukkit conversation APIs.

## Plugin Messaging

Plugin messaging communicates with clients or proxies and uses byte arrays.

Rules:

- Register channels in enable.
- Treat incoming messages as untrusted binary data.
- Validate channel, subchannel, length, and argument count.
- Sending many proxy messages requires a connected player path.
- Do not use plugin messages as an authentication boundary without a separate secret/signature.
