# Testing, Verification, Deployment, And Release Gates

## Build Gate

Before claiming success:

1. Compile.
2. Confirm jar exists.
3. Run source audit script.
4. Run jar audit script.
5. Check `plugin.yml` commands exist for registered commands.
6. Check config defaults exist for loaded resources.

## Manual Gameplay Test Matrix

Economy:

- Buy with insufficient funds.
- Buy with exact funds.
- Buy with full inventory.
- Buy after economy provider missing/reconnect.
- Sell valid item.
- Sell denied item.
- Attempt negative/huge price.

GUI:

- Left click.
- Right click.
- Shift click.
- Number key.
- Drop key.
- Drag.
- Double click.
- Close inventory.
- Quit while GUI open.

Transactions:

- Spam purchase button.
- Spam confirmation.
- Reload during pending prompt.
- Disable during trade.
- API failure during spend.
- Command reward failure.

Permissions:

- No permission.
- User permission.
- Admin permission.
- Permission removed while GUI open.
- Tab complete as user and admin.

Voting:

- Valid vote.
- Bad token/signature.
- Oversized packet.
- Unknown service.
- Duplicate/replay if supported.

Release:

- Fresh server startup.
- Reload command.
- Stop/start with active data.
- Upgrade from old config.

## Security Audit Script Use

Run:

```bash
python3 scripts/plugin_security_audit.py /path/to/plugin/source
python3 scripts/plugin_security_audit.py /path/to/plugin.jar
```

Any high-severity finding blocks release unless a human explicitly documents why it is a false positive.

## Deployment Rules

- Stop the server before replacing jars for security or value-transfer changes.
- Remove old plugin jar versions.
- Clear remap/cache if Paper cached an old jar.
- Start server.
- Check enable logs.
- Test one user command and one admin command.
- Test one value transfer.

Do not hot-reload plugins that touch economy, inventories, commands, classloaders, external API, or permissions.

## Marketplace/Public Release Rules

Public jars must not contain:

- Hard-coded webhooks.
- API keys.
- Database passwords.
- Internal hostnames.
- Runtime exec.
- URLClassLoader.
- Remote jar downloaders.
- Known compromise package names.
- Real customer/server configs.

Public defaults must:

- Disable integrations needing secrets.
- Enable command security.
- Include placeholder secrets only.
- Explain how to configure local secrets.

## Review Output Format

When reviewing, report:

1. Critical exploit/dupe/security findings.
2. High-risk correctness bugs.
3. Missing tests or release blockers.
4. Low-risk maintainability notes only if relevant.

Use file and line references.
