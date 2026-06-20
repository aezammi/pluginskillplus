# Security And Anti-Dupe Rulebook

## Table Of Contents

- Threat model
- Value-transfer transaction rules
- Economy rules
- Item and inventory anti-dupe rules
- Command execution security
- Permission security
- External API and webhook security
- Vote receiver security
- Secret handling
- Storage security
- Async and threading security
- Logging and reporting security
- Release security
- Review checklist

## Threat Model

Assume attackers can:

- Click, shift-click, number-key, drop, collect-to-cursor, swap-hand, drag, double-click, and close inventories in unusual orders.
- Spam commands, aliases, namespaced commands, mixed casing, invalid numbers, huge numbers, `NaN`, `Infinity`, negative values, and formatted numbers.
- Disconnect, die, teleport, change worlds, or move away during a trade, shop, prompt, external API call, or delayed task.
- Edit any config they can access through compromised staff or bad file permissions.
- Abuse placeholders, item names, lore, NBT-like metadata, skull owners, shulker contents, books, potions, bundles, and renamed items.
- Trigger plugin reloads, server stops, or plugin disable during pending transactions.
- Send fake vote packets, malformed JSON, oversized packets, repeated packets, replayed signatures, or unknown service names.
- Intercept or leak webhooks/API keys if secrets are logged, pasted, committed, bundled, or shown in generated reports.

Build every feature so one failed assumption does not mint value.

Apply secure-code-review thinking to plugin code: look for missing server-side validation, unsafe query construction, unsafe file paths, user-controlled command execution, weak access checks, cryptographic misuse, sensitive logging, and insecure defaults. Minecraft plugins are not web apps, but the same trust-boundary mistakes become item dupes, arbitrary console commands, or leaked secrets.

## Value-Transfer Transaction Rules

Every transaction must have a written state machine. At minimum:

1. Validate actor: online status, UUID, permissions, world, distance, feature enabled, cooldown, and sender type.
2. Validate input: type, range, finite number, configured item, configured command, known player, safe name, safe material, safe path.
3. Validate balance/capacity: money, points, tokens, item amount, inventory space, listing existence, order amount, external authority response.
4. Reserve or charge value exactly once.
5. Mutate authoritative plugin state exactly once.
6. Deliver reward exactly once.
7. Persist state.
8. Notify player and log staff-relevant failures.
9. Compensate if delivery fails after charge.

Do not create flows where payment and reward are independent. If a player can repeat one side without the other, it is a dupe or theft bug.

Use idempotency keys for external purchases. A retry must return the original result or fail cleanly; it must not spend again and deliver again.

Store pending transactions with enough data to recover or inspect them: UUID, player name, item key, amount, price, timestamp, external request id, and state.

Use integer minor units for points, tokens, keys, claim blocks, and vote points. Use `double` for Vault only when the provider requires it, then reject non-finite and non-positive values.

Never trust client-side GUI state. Re-resolve listing, order, item config, price, owner, and balance at click time.

For every transaction, answer:

- What happens if the player double-clicks?
- What happens if the player shift-clicks?
- What happens if the player closes the inventory?
- What happens if the server stops between charge and save?
- What happens if external API succeeds but command reward fails?
- What happens if save fails?
- What happens if the player inventory is full?
- What happens if the target player is offline?

## Economy Rules

Reject amounts that are:

- Missing.
- Not parseable.
- `NaN`.
- Infinite.
- Negative.
- Zero where a positive amount is required.
- Greater than configured maximum.
- Smaller than configured minimum.
- More precise than the economy expects, unless rounding is explicit.

Before withdrawal:

- Confirm economy provider exists.
- Confirm player has enough balance using a small epsilon only for display/provider precision.
- Confirm feature is enabled.
- Confirm item/listing/order is still valid.

After withdrawal:

- Check provider response.
- When possible, re-check balance changed in the expected direction.
- Do not deliver reward if withdrawal failed.
- If post-withdraw verification fails, cancel and log severe.

Before deposit:

- Confirm target is non-null and has UUID.
- Confirm amount is finite positive.
- Confirm reason is logged.
- Deposit to `OfflinePlayer` only when intended.

For bounties:

- Withdraw bounty money before recording the bounty.
- Store each bounty entry with unique id, setter UUID, setter name, reward, and timestamp.
- Do not allow self-bounties unless explicitly intended and abuse-reviewed.
- Remove paid bounties after successful payout, not before.
- If payout fails, keep bounty state and notify staff/player.

For market shops:

- Do not let generated markets include unsafe items by default.
- Maintain explicit deny filters for exact names, prefixes, suffixes, and contains.
- Maintain buy-disabled filters separately from sell-disabled filters.
- Clamp dynamic prices to sane min/max multipliers.
- Add bulk impact and per-player sell windows to reduce wash-trading and automated dumps.
- Log unusual volume, arbitrage margin, and price extremes.

For player listings:

- Store authoritative item clone at listing time.
- Remove item from seller inventory before listing becomes visible.
- Save listing immediately after creation.
- On purchase, re-check listing exists, buyer is not seller if self-buy is disallowed, buyer has money, and buyer has space.
- Charge buyer before giving item.
- Remove listing before or atomically with delivery so repeated clicks cannot buy the same listing.
- Credit seller after successful buyer charge and listing removal.
- If seller credit fails, log prominently and preserve audit data.

For orders:

- Buyers must prepay or otherwise reserve funds; orders that rely on future balance are race-prone.
- Sellers fulfilling orders must lose items only if payment/order state is valid.
- Cancellation tax must be finite, clamped, visible, and saved.
- Cancel paths must refund the correct remaining balance and remove the order once.

## Item And Inventory Anti-Dupe Rules

Use explicit `InventoryHolder` classes/records for every custom GUI. Do not identify a GUI by title only.

Cancel `InventoryClickEvent` for all managed GUI slots before handling custom actions. Use raw slots to distinguish top inventory from player inventory.

Cancel `InventoryDragEvent` if any dragged raw slot touches a managed GUI/control slot.

Handle or block:

- Shift-click.
- Number-key swap.
- Offhand swap.
- Drop key.
- Double-click collect-to-cursor.
- Hotbar move and readd.
- Cursor item placement.
- Drag splitting.
- Creative middle-click where relevant.
- Clicks outside inventory.
- Inventory close with pending items.

For read-only GUIs:

- Cancel all top-inventory clicks.
- Cancel all top-inventory drags.
- Do not leave valuable item stacks in the GUI unless they are display-only clones.

For sell GUIs:

- Only accept items in intended input slots.
- Block moving items into buttons/control slots.
- On sell, snapshot contents, validate sellability, compute payout, remove accepted items, then credit.
- If credit fails, restore items or drop them safely and log.
- Do not sell display/button items.

For trade GUIs:

- Each player can place items only in their own slots.
- Any inventory mutation resets both ready flags.
- Require both players online, same world, and within max distance before final accept.
- On cancel, close, quit, reload, death, or distance failure, return each side's items to the correct owner.
- On complete, move each side's items once, then close and remove session.
- Never duplicate by cloning offered items for both return and delivery.

For display items:

- Clone the authoritative item before adding lore, display names, price text, or click hints.
- Do not mutate stored listing/order/reward items for GUI rendering.
- Strip or escape untrusted text in generated JSON/HTML/webhooks.

For item safety:

- Block or heavily review shulker boxes, bundles, written books, suspicious NBT-heavy items, overstacked items, damaged/enchanted custom gear, command blocks, structure blocks, barriers, spawn eggs, bedrock, debug sticks, and any server-special item.
- Never allow players to buy/sell items whose metadata can store other items unless that is a deliberate feature with explicit tests.
- Reject AIR and null item stacks.
- Clamp amounts to material max stack size unless feature-specific packs are intended.
- Copy item amounts deliberately; do not trust the amount on a clicked display stack.

## Command Execution Security

Configurable reward commands are high risk. Treat them like code execution.

Default policy:

- Command execution disabled unless the feature needs it.
- Security enabled by default.
- Command roots are allowlisted.
- Unknown placeholders make command invalid.
- Player names must match `^[A-Za-z0-9_]{1,16}$`.
- Numeric placeholders are generated by plugin code, not copied from raw input.
- Commands are dispatched from console only after validation.
- Unsafe commands are logged and skipped.

Allowlist roots per feature. Example safe roots may include `lp`, `eco`, `crates`, `adjustbonusclaimblocks`, or known internal token commands, but only if arguments are generated safely.

Never allow generic roots such as:

- `op`
- `deop`
- `stop`
- `restart`
- `reload`
- `plugman`
- `lp` wildcard permission grants unless exact subcommand is constrained
- `minecraft:give` with raw material from user input
- `execute`
- `sudo`
- `pex`
- `perm`
- `lp user {player} permission set *`

Handle namespaced commands. If blocking `koth`, also reason about `plugin:koth`. If allowing roots, normalize by removing leading slash and splitting on whitespace, then compare root case-insensitively.

Do not concatenate raw chat/sign input into commands. Convert user choices into internal enum keys, then render commands from trusted templates.

For KOTH/token wrappers:

- Cancel the original player command.
- Check token balance.
- Spend one token.
- Dispatch trusted console command.
- Refund token if dispatch fails.
- Save before and after refund/spend.

## Permission Security

Every command path needs permission checks, including aliases and admin subcommands.

Every tab completion path should hide unauthorized subcommands and player names where appropriate.

Every GUI click handler should re-check permission, because permissions can change after opening the GUI.

Do not rely only on command registration permission in `plugin.yml`; check permissions in code.

Use separate permissions for:

- Basic user command.
- Admin reload.
- Admin give.
- Admin list/debug.
- Economy bypass if any.
- Report generation.
- Dangerous migration/reset commands.

Console must be explicitly allowed or denied per command. Do not cast sender to `Player` until checked.

## External API And Webhook Security

Do not let Minecraft be authoritative for external point balances. Minecraft should request a spend/grant from the external service, and that service should validate license, player link, item/action, amount, reason, idempotency, and signature.

Use:

- HTTPS endpoints.
- Timeouts.
- Request size limits.
- Response size limits where practical.
- Auth headers that do not appear in logs.
- HMAC signatures or equivalent for public/server-client integrations.
- Unique nonce per signed request.
- Timestamp validation server-side.
- Idempotency keys for spend/grant.
- Explicit server id and license key per deployment.

Do not:

- Log bearer tokens.
- Embed secrets in default configs.
- Send raw player inventories or private server data to AI APIs.
- Trust API success without checking status fields.
- Retry spend blindly without idempotency.
- Expose internal URLs in public builds.

For webhooks:

- Store URLs in local config only.
- Redact webhook URLs in reports.
- Trim messages to provider limits.
- Escape markdown/JSON/HTML where relevant.
- Avoid sending secrets, player IPs, or internal paths unless explicitly needed for staff.

Log repeated validation failures at a controlled rate. Bursts of invalid signatures, oversized packets, or malformed commands are security signals, but unbounded logging can become a lag or disk-fill issue.

## Vote Receiver Security

For Votifier-style receivers:

- Disable legacy protocols unless required.
- Use random per-service tokens.
- Enforce packet magic, max packet size, and socket timeout.
- Challenge-response must match.
- Verify HMAC with constant-time comparison.
- Reject unknown or unconfigured service names.
- Bound username length and validate username format before reward commands.
- Validate UUID format if present.
- Parse network packets off-thread, then schedule reward processing on the Bukkit main thread.
- Never run Bukkit commands or touch players directly from the socket thread.

For vote rewards:

- Use command blocklists or allowlists. Allowlists are safer.
- Store vote count and points by UUID.
- Sanitize vote site names before using as YAML path keys.
- Save after points mutation.
- Avoid duplicate rewards by using service-provided timestamps or ids if available.

## Secret Handling

Secrets include:

- Discord webhooks.
- Bot tokens.
- API keys.
- API tokens.
- Bearer tokens.
- HMAC signing secrets.
- Database passwords.
- License keys.
- GitHub tokens.
- Private panel URLs.

Rules:

- Never commit real secrets.
- Never package real secrets into jars.
- Never paste real secrets into issue reports or generated docs.
- Never print real secrets in startup logs.
- Redact secrets from reports before sending to webhooks or AI.
- Generate random defaults for local tokens when a plugin first starts.
- Use placeholder defaults like `''`, `changeme`, or `your-token`, but fail closed until configured.
- Rotate secrets after any paste, log exposure, staff handoff, server transfer, or public build mistake.

Release scanners must block hard-coded `discord.com/api/webhooks`, common API key patterns, password/token assignments with real-looking values, remote jar endpoints, and known compromise markers.

## Storage Security

Use UUIDs as primary keys. Store player names as display/cache only.

Sanitize YAML path segments from external/user/service input:

- Replace `.`, `/`, and `\`.
- Consider replacing spaces and control characters.
- Keep original display name separately.

Use prepared statements for SQL values. Never concatenate user input into SQL. If a column name is chosen dynamically, choose it from a hard-coded enum.

On save failure:

- Log clearly.
- Avoid telling players the transaction fully succeeded if state did not persist.
- Prefer fail closed for purchases.

Separate:

- Defaults/resources.
- User-editable config.
- Runtime state.
- Generated reports.
- Secret integration config.
- Migration backups.

Runtime state files should warn admins not to edit during operation.

## Async And Threading Security

Only perform these off-thread:

- Socket accept/read.
- HTTP requests.
- SQL queries if the connection/driver and plugin state are handled safely.
- File scans/reports if not touching Bukkit objects.

Return to main thread before:

- Dispatching commands.
- Sending messages.
- Opening/closing inventories.
- Reading or mutating player inventory.
- Teleporting or changing worlds.
- Reading live world/block/entity state.
- Calling most Bukkit plugin APIs.

Use concurrent collections only when the data truly crosses threads. Synchronize multi-step mutations; `ConcurrentHashMap` alone does not make a transaction atomic.

Cancel tasks on disable. Close sockets and shut down executors.

## Logging And Reporting Security

Log:

- Transaction failures.
- Blocked unsafe command configs.
- Economy provider missing.
- External API unavailable.
- Save failures.
- Suspicious arbitrage/volume.
- Signature validation failures without dumping full payload secrets.

Do not log:

- Full auth headers.
- API keys/tokens.
- Webhook URLs.
- Database passwords.
- Private player IPs unless required for moderation and protected.

Player-facing messages should be clear but not reveal internals.

## Release Security

Before release:

- Build from clean source.
- Run compiler.
- Run plugin security audit.
- Scan jar contents.
- Confirm no bundled compromised packages or suspicious loaders.
- Confirm default configs have no live secrets.
- Confirm command allowlists are enabled.
- Confirm plugin.yml commands and permissions match code.
- Confirm reload and disable paths save/cancel pending state.
- Stop server before replacing jars.
- Clear remap/cache for replaced plugins when needed.
- Start server and verify enable logs.

Never hot-reload a plugin during security upgrade or value-transfer bug fix.

## Review Checklist

Mark a plugin unsafe until every item is answered:

- Can any player run a console command indirectly?
- Can any player move GUI display items into their inventory?
- Can any player duplicate by double-clicking, shift-clicking, dragging, closing, quitting, or reloading?
- Can any external packet mint rewards without signature validation?
- Can any negative or infinite number become money, points, quantity, or price?
- Can any failed save still leave the player rewarded?
- Can any failed command spend tokens without refund?
- Can any full inventory eat purchases?
- Can any config path be escaped with dots or slashes?
- Can any secret appear in source, jar, logs, reports, webhooks, or AI requests?
- Can any async thread touch Bukkit state?
- Can any admin-only command be tab-completed or reached without permission?
