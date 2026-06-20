# Exhaustive Plugin Development Checklists

This chapter is intentionally repetitive and checklist-like. Use it when the user asks for maximum detail, when building a new plugin from vague instructions, or when reviewing a feature that can mint, move, hide, or delete player value.

## New Repository Checklist

- Pick one Java package root and keep it stable.
- Keep source, resources, scripts, and build outputs separated.
- Make the build reproducible from command line.
- Include plugin descriptor in resources.
- Include no real server configs.
- Include no production database paths.
- Include no generated logs.
- Include no copied live plugin jars as source of truth.
- Add `.gitignore` for build outputs, IDE files, secrets, local configs, logs, and cache folders.
- Keep release jars under a deliberate release directory only if the repo policy allows committed jars.
- Prefer clean source rebuilds over editing decompiled jars.

## Descriptor Checklist

- Main class path matches actual package/class.
- Plugin name is stable and contains no spaces unless intentional.
- Version comes from one authoritative place where possible.
- API version matches minimum supported server.
- Hard dependencies are listed as `depend`.
- Optional integrations are listed as `softdepend`.
- Commands registered in code exist in descriptor.
- Descriptor permissions match code permissions.
- Aliases route to same permission checks.
- Usage text does not expose admin-only commands to normal users.

## Startup Checklist

- Create data folder if needed.
- Save default config if needed.
- Create missing secondary configs.
- Load settings.
- Clamp numbers.
- Normalize strings/enums.
- Load runtime state.
- Migrate old files safely.
- Detect dependencies.
- Register commands.
- Register tab completers.
- Register listeners.
- Register placeholders conditionally.
- Start tasks.
- Start sockets only after config is valid.
- Log degraded optional features.
- Disable plugin when hard dependency is absent.

## Shutdown Checklist

- Stop accepting network requests.
- Close sockets.
- Shut down executors.
- Cancel tasks.
- Cancel pending prompts.
- Cancel or settle trades.
- Save market/listing/order/token/vote/player state.
- Flush report history if changed.
- Do not schedule new Bukkit tasks after disable starts.
- Do not dispatch commands during shutdown unless explicitly safe.

## Command Checklist

- Use `Locale.ROOT` for labels and subcommands.
- Check permission before action.
- Check sender type.
- Reject wrong argument count.
- Parse with helper functions.
- Reject bad numbers.
- Reject unknown player when online/known player is required.
- Store UUID, not name.
- Validate safe names before command rendering.
- Return `true` for handled errors.
- Keep help concise.
- Ensure tab completion mirrors permission logic.
- Limit tab completion size.
- Avoid tab-completing secret/internal identifiers.

## Permission Checklist

- User command has user permission.
- Admin command has admin permission.
- Reload command has reload/admin permission.
- Give/grant command has give/admin permission.
- Debug/report command has debug/admin permission.
- GUI click rechecks permission.
- Prompt completion rechecks permission.
- Async callback rechecks player online/permission before applying result.
- Console access is explicit.
- Operator status is not the only permission model.

## Config Checklist

- Default secret fields blank.
- Dangerous features disabled by default.
- Command security enabled by default.
- Allowed command roots explicit.
- Numeric limits present for quantity, price, points, tokens, cache duration, timeout, retention.
- Material names validated.
- Invalid entries skipped with warnings.
- Runtime files labelled not to edit during operation.
- Admin-facing comments explain game effect.
- Reload reads all changed configs needed by feature.
- Config migrations do not overwrite admin edits.

## Economy Checklist

- Economy provider detected.
- Missing provider logged.
- Missing provider blocks purchases.
- Amount finite.
- Amount positive.
- Amount within min/max.
- Balance checked before withdrawal.
- Withdrawal response checked.
- Optional post-withdraw balance sanity checked.
- Deposit response checked.
- Failed deposit logged with player UUID/name and reason.
- Formatting fallback exists.
- Offline deposits intentional.

## Point/Token Checklist

- Stored as integer.
- Never negative.
- Add clamps at zero minimum.
- Spend checks current balance.
- Spend saves immediately.
- Spend returns boolean.
- Grant command is permission-gated.
- Token-consuming wrapper refunds on downstream failure.
- Token display cannot be used as authority.
- Token account with zero balance removed or ignored.

## Item Checklist

- Null item rejected.
- AIR rejected.
- Amount positive.
- Amount no more than allowed max.
- Material allowed.
- Item metadata reviewed.
- Containers blocked or inspected.
- Stored items cloned.
- Display items cloned.
- Lore mutation does not affect authoritative item.
- Delivery uses clone.
- Leftovers dropped only after inventory add.

## GUI Checklist

- Holder class/record exists.
- Click handler identifies holder.
- Drag handler identifies holder.
- Top raw slots cancelled.
- Control slots cancelled.
- Unsupported actions blocked.
- Shift-click considered.
- Number-key considered.
- Offhand swap considered.
- Drop key considered.
- Double-click considered.
- Cursor placement considered.
- Close event cleanup exists where needed.
- Quit cleanup exists where needed.
- Page index clamped.
- Item index revalidated after recomputing list.

## Trade Checklist

- Request expires.
- Request target online.
- Self-trade blocked.
- Distance/world checked.
- Session id stored in holder.
- Own slots and other slots separate.
- Divider/control slots protected.
- Ready resets on mutation.
- Completion rechecks both players.
- Completion rechecks distance/world.
- Completion rechecks inventory space.
- Cancel returns own items.
- Disable returns own items.
- Quit returns own items.
- Close behavior cannot duplicate.

## Shop Checklist

- Category visibility checked.
- Permission checked on open and click.
- Item resolved server-side.
- Quantity normalized.
- Price recomputed server-side.
- Inventory space checked.
- Payment charged before delivery.
- Market impact applied once.
- State saved.
- UI refreshed after failure/success.
- Unsafe materials excluded.

## Listing Checklist

- Seller owns item.
- Item removed before listing visible.
- Listing id unique.
- Listing saved.
- Buyer charge before delivery.
- Listing removed once.
- Seller credited.
- Cancel only by seller/admin.
- Cancel returns item once.
- Full inventory handled.
- Self-buy policy explicit.

## Order Checklist

- Buyer prepay/reserve exists.
- Item chosen from controlled picker.
- Amount finite positive.
- Unit price finite positive.
- Total checked for overflow.
- Order saved.
- Fulfillment removes seller items once.
- Seller payment checked.
- Partial fulfill updates remaining.
- Cancellation refunds remaining less explicit tax.
- Order id never reused after delete.

## Reward Command Checklist

- Command security enabled.
- Allowed roots configured.
- Root normalized.
- Namespaced root considered.
- Placeholders allowlisted.
- Unknown placeholders rejected.
- Player placeholder safe-name checked.
- Numeric placeholders generated by code.
- Command rendered before payment where possible.
- Command dispatch result checked.
- Failure logged.
- Secrets not present in command text.

## External API Checklist

- HTTPS base URL.
- Timeout set.
- Auth header set.
- Secret not logged.
- Request body escaped.
- Response parsed with status.
- Error body bounded/redacted.
- Idempotency key for spend/grant.
- Nonce/timestamp for signed requests.
- HMAC or equivalent validated by server.
- Retry behavior does not double-spend.
- Offline/unlinked player handled.
- Cache expiration defined.

## Vote Receiver Checklist

- Socket bind host configurable.
- Port configurable.
- Protocol v1 disabled unless needed.
- Token generated on first start.
- Packet max size enforced.
- Socket timeout set.
- Challenge generated with secure random.
- Signature uses HMAC.
- Signature compare constant-time.
- Username length checked.
- UUID format checked.
- Unknown service rejected or handled safely.
- Rewards run on main thread.
- Commands filtered.

## Storage Checklist

- Parent dirs created.
- Save exceptions logged.
- Load skips malformed entries.
- UUID parse failures skipped.
- YAML path sanitized.
- SQL prepared statements used.
- Multi-row SQL uses transactions.
- Runtime state separated from config.
- Generated reports retained by policy.
- Backups made for destructive migrations.

## Async Checklist

- Bukkit access stays on main thread.
- HTTP/socket/file heavy work off main thread.
- Async task has timeout or cancellation behavior.
- Shared maps synchronized for multi-step operations.
- Plugin disable stops executor.
- Callback checks plugin still enabled.
- Callback checks player still online.
- Callback checks state still pending.

## Logging Checklist

- Logs identify feature.
- Logs include UUID for player-specific serious failures.
- Logs include transaction id/listing id/order id when present.
- Logs redact secrets.
- Logs do not spam on expected user errors.
- Severe logs used for value loss or possible exploit.
- Debug logs configurable.

## Release Checklist

- Clean source.
- Build passes.
- Jar scanned.
- Source scanned.
- Descriptor checked.
- Config defaults checked.
- No secrets.
- No webhooks.
- No runtime exec.
- No classloader/updater.
- No suspicious endpoints.
- No copied compromised packages.
- Server stopped before replacement.
- Old jar removed.
- Startup verified.
- One transaction smoke-tested.

## AI Final Review Questions

- What player-controlled data reaches commands?
- What player-controlled data reaches files?
- What player-controlled data reaches SQL?
- What player-controlled data reaches HTTP?
- What player-controlled data reaches JSON/HTML/webhooks?
- What transaction can be clicked twice?
- What transaction can be interrupted?
- What transaction can fail after charging?
- What transaction can fail after delivery?
- What state is saved too late?
- What state is never cleaned up?
- What async callback can race with disable?
- What admin config can accidentally create an exploit?
- What default would be unsafe for a public release?
