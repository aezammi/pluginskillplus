# Lessons From ShopPlus, DuelsPlusBounty, And CorePlus

## ShopPlus Lessons

- Use separate directories for categories, market, player shop, orders, reports, webhooks/AI, and integrations.
- Write missing defaults but do not overwrite edits.
- Document dangerous generated config files in-place.
- Keep market runtime state in a file labelled managed by plugin.
- Keep Merra/external integration config separate from normal shop config.
- Hide Merra categories when link/integration is unavailable.
- Cache external link/points status briefly; do not call external APIs from placeholders every time.
- Validate command rewards before spending points.
- Use command root allowlists for Merra and vote reward commands.
- Add idempotency keys and operation metadata to external spends.
- Redact secrets before report/webhook/AI output.
- Clone listing items for display.
- Check inventory capacity before purchase.
- Verify economy withdrawal response and balance movement.
- Cancel and constrain every GUI holder.
- Reset trade ready state on item mutation.
- Cancel trades on reload/disable and return items.
- Provide release preflight checks for compromised classes, runtime exec, classloaders, webhooks, and secrets.

## DuelsPlusBounty Lessons

- Register commands defensively and warn if missing from plugin.yml.
- Hide tab completions from unauthorized users.
- Require player sender when player balance is charged.
- Resolve known players by online/offline name but store UUID.
- Reject self-bounties.
- Parse money with finite positive checks.
- Withdraw before adding bounty entry.
- Save immediately after bounty/token changes.
- Deposit reward on death, remove bounty only after successful deposit.
- Refund KOTH token if force-start dispatch fails.
- Use GUI holder for bounty list and cancel click/drag.
- Clamp token amounts and remove zero-balance accounts.

## CorePlus Lessons

- Optional PlaceholderAPI registration should not break startup.
- Delay some join operations until other plugins have applied state.
- Store active prefix and unlocked prefixes by UUID.
- Use LuckPerms API where possible; save users after node changes.
- Vote receiver must bound packet size and socket timeout.
- Votifier v2 HMAC signature validation is mandatory.
- Use constant-time signature comparison.
- Parse network packets off-thread but process rewards on the main thread.
- Sanitize vote service names before using them in YAML paths.
- Generate random default vote tokens locally.
- Keep vote points integer and non-negative.
- Validate safe player names before dispatching LuckPerms/reward commands.

## Combined Design Pattern

For MCNP-style plugins:

1. Load configs and defaults.
2. Build typed state from YAML.
3. Detect optional dependencies.
4. Register command/listener/placeholder surfaces.
5. Use explicit permissions.
6. Use holders for GUIs.
7. Validate all transaction inputs.
8. Charge/spend before reward.
9. Save immediately after authoritative state changes.
10. Redact and scan before release.
