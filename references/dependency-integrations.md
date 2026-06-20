# Dependency And Integration Rulebook

## Dependency Classification

Classify every integration:

- Hard dependency: plugin cannot perform its primary job without it.
- Soft dependency: optional feature appears only when present.
- Runtime external service: HTTP/socket/database service can go down while plugin remains enabled.
- Build dependency: library needed to compile or run internal code.

Reflect this classification in descriptor, startup checks, feature visibility, and error messages.

## Vault Economy

Rules:

- `depend` or `softdepend` depends on whether the plugin can run without economy.
- Detect provider through services manager.
- Reconnect lazily if provider appears after startup.
- Hide or disable economy features when unavailable.
- Validate finite positive amounts before calling provider.
- Check provider transaction response.
- Log failed transaction reason.

## LuckPerms

Prefer the LuckPerms API for persistent permission/prefix changes.

Rules:

- `softdepend: [LuckPerms]` when optional.
- Get API only after plugin availability is confirmed.
- Save user after node mutation.
- If using console commands for compatibility, validate player name, group, permission, and duration from allowlisted config.
- Never grant wildcard permissions from player-controlled input.

## PlaceholderAPI

Rules:

- `softdepend: [PlaceholderAPI]` when placeholders are optional.
- Register expansions only when PlaceholderAPI is enabled.
- Keep placeholder methods fast and side-effect free.
- Return empty or safe fallback on null player/offline states.
- Use caches for external data.
- Do not perform HTTP, database scans, or file saves during placeholder resolution.

## Votifier And Voting

Rules:

- Prefer modern token/HMAC protocols over legacy RSA-only flows when available.
- Generate random default local tokens.
- Store one token per service where possible.
- Enforce packet size and timeouts.
- Verify challenge and signature.
- Use constant-time signature comparison.
- Run rewards on the Bukkit/Paper scheduler, not the socket thread.
- Store pending rewards if votes can arrive while the player is offline.

## Discord Webhooks

Rules:

- Webhook URLs are secrets.
- Keep disabled by default.
- Store only in local secret config.
- Redact from reports/logs.
- Trim content to platform limits.
- Rate-limit repeated alerts.

## HTTP APIs

Rules:

- Require HTTPS unless local/private deployment is explicitly documented.
- Set connect and read timeouts.
- Bound request and response sizes.
- Use explicit status parsing.
- Include idempotency keys for spends/grants.
- Use HMAC or equivalent signing for server-to-service trust.
- Do not log headers or bodies containing secrets.

## Database Drivers And Pools

Rules:

- SQLite is acceptable for small local plugin state.
- Use pooled connections for remote databases.
- Keep credentials outside public defaults.
- Close pools on disable.
- Test reconnect behavior.

## bStats, Updaters, And Downloaders

Metrics or update checks must be transparent and disableable.

Do not:

- Download and load jars at runtime.
- Use hidden remote classloading.
- Replace plugin files while server is running.
- Treat external update metadata as trusted code.

If an updater exists, it should notify admins, not self-install executable code.
