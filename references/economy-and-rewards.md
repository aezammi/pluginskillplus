# Economy, Rewards, Shops, Trades, And Markets

## Table Of Contents

- Economy bridge
- Server shop purchases
- Player listings
- Orders
- Sell menu
- Trades
- Bounties
- Vote points
- Merra/external points
- Reward commands
- Market abuse controls

## Economy Bridge

Use Vault when available. If using reflection fallback, isolate it behind an interface:

- `available()`
- `name()`
- `balance(OfflinePlayer)`
- `withdraw(OfflinePlayer, double)`
- `deposit(OfflinePlayer, double)`
- `format(double)`

Reconnect lazily if economy starts after plugin enable.

Warn once when economy is missing, but notify users when they attempt a purchase.

Never perform economy operations with invalid amounts.

## Server Shop Purchases

Purchase flow:

1. Resolve clicked item from server-side category and index.
2. Normalize quantity based on material max stack size and feature-specific limits.
3. Recompute price server-side.
4. Check permission and category visibility.
5. Check inventory capacity.
6. Charge player.
7. Deliver cloned item or run reward flow.
8. Update market state if dynamic pricing.
9. Save state.

Do not trust display item amount/lore/name.

If delivery is command-based, validate commands before spending.

If delivery is external-point based, spend external points before running local reward commands.

## Player Listings

Listing creation:

- Validate item is not AIR.
- Validate item is allowed for player listing.
- Validate price finite positive and within configured max.
- Remove exact item amount from player inventory.
- Store clone with seller UUID, name, price, id, timestamp.
- Save.

Listing purchase:

- Resolve by listing id.
- Ensure listing still exists.
- Ensure buyer has permission.
- Decide whether seller can buy own listing; block unless explicitly intended.
- Ensure buyer has inventory room.
- Charge buyer.
- Remove listing from map.
- Save listing state.
- Deliver item.
- Credit seller.
- Log failed seller credit.

Cancellation:

- Only seller or admin can cancel.
- Remove listing once.
- Save.
- Return item or drop if inventory full.

## Orders

Orders are inverse listings. They are easy to exploit if buyer funds are not reserved.

Creation:

- Validate item material from controlled picker, not raw chat only.
- Validate amount and unit price.
- Compute total.
- Charge total plus any fees upfront.
- Store order id, buyer UUID/name, material, amount remaining, unit price, created timestamp.
- Save.

Fulfillment:

- Seller must have item amount.
- Order must still exist and have amount remaining.
- Remove seller items.
- Reduce order amount.
- Pay seller for fulfilled amount.
- Save.
- If payment fails after item removal, restore or log severe and preserve audit state.

Cancellation:

- Buyer or admin only.
- Refund remaining value minus configured tax.
- Remove order.
- Save.

## Sell Menu

Sell menus must:

- Separate input slots from control slots.
- Cancel movement into controls.
- Validate each item against market allow/deny rules.
- Compute payout from server-side price table.
- Remove accepted items.
- Credit player.
- Leave unsellable items in place.

Do not sell containers with hidden contents unless explicitly supported.

## Trades

Trade request:

- Validate target online.
- Validate not self.
- Validate distance/world.
- Store request with expiry.

Trade session:

- Create holder with session id.
- Define own slots and other slots.
- Allow item placement only in own slots.
- Show mirrored display to other side using clones.
- Reset ready flags on any item mutation.
- Require both ready flags to complete.
- Re-check players online, same world, distance, and inventory capacity at completion.
- Transfer exactly once.

Cancellation:

- On quit.
- On close.
- On reload.
- On disable.
- On distance/world violation.
- On permission loss.

Return items to owners. Drop only when inventory full.

## Bounties

Use entry-based bounties, not a single mutable total, so audit is possible.

Rules:

- Player placing bounty must have permission and token if token-gated.
- Target must be known.
- Self-bounty blocked.
- Amount finite and above minimum.
- Withdraw money before adding entry.
- Save after adding.
- On death, pay killer total.
- Remove bounty only if payout succeeds.

Do not let fake kills, self-kills, or environmental deaths claim bounties.

## Vote Points

Vote points should be integer and non-negative.

When spending:

- Check current points.
- Refuse if insufficient.
- Subtract.
- Save.
- Return boolean.

When adding:

- Clamp at zero minimum.
- Save.
- Store name cache.

If another plugin provides points, isolate integration behind a provider method and fail closed if unavailable.

## Merra And External Points

External point systems should be authoritative outside Minecraft.

Minecraft plugin should:

- Check linked status.
- Cache status briefly for UI.
- Request spend with amount, item key, quantity, reason, validation reason, and idempotency key.
- Wait for success before local delivery.
- Cache remaining points after success.

External service should:

- Validate server identity.
- Validate license/key.
- Validate HMAC or token.
- Validate player link.
- Validate item/action/price.
- Reject replayed idempotency keys.

If external spend succeeds but local command delivery fails, log severe and tell player to contact staff. Prefer command validation before spend to reduce this path.

## Reward Commands

Reward item config should include:

- Display name.
- Icon material.
- Description/lore.
- Price per unit.
- Min/max/default quantity.
- Unit label.
- Reason/action key.
- Command list.
- Button deltas.

Before purchase:

- Validate all commands render safely.
- Validate command roots.
- Validate placeholders.
- Validate quantity and cost.

After spend:

- Dispatch commands from console.
- Log failed dispatch.
- Do not expose raw command text with secrets to players.

## Market Abuse Controls

For dynamic markets:

- Keep base opening prices in editable config.
- Keep runtime state separate and labelled managed-by-plugin.
- Exclude unsafe materials.
- Separate buy-disabled and sell-disabled filters.
- Clamp price movement.
- Limit per-player repeated sales.
- Detect extreme volume and arbitrage margins.
- Generate reports for staff with redacted secrets.

Never automatically include every new Minecraft material without unsafe-name filters and review.
