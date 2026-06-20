# AI Development Workflow For Ambiguous Plugin Requests

## Default Assumptions

When the user is vague, build the secure minimal version:

- Permissions required.
- Config defaults safe.
- Command security enabled.
- No real secrets.
- No unsafe items.
- No broad command execution.
- No async Bukkit access.
- No unrecoverable value transfer.

Prefer a smaller complete feature over a large partially secured feature.

## Before Editing

Inspect:

- Main class.
- `plugin.yml`.
- Config defaults.
- Existing command handlers.
- Existing listeners.
- Existing storage.
- Build script.

Search:

```bash
rg -n "dispatchCommand|withdraw|deposit|addItem|InventoryClick|InventoryDrag|Async|runTask|YamlConfiguration|PreparedStatement|HttpURLConnection|Socket|hasPermission" .
```

## Implementation Checklist

For a new feature, create:

- Permission.
- Command/tab completion if command-facing.
- Listener if event-facing.
- Config defaults.
- State model.
- Save/load.
- Reload behavior.
- Disable cleanup.
- Tests or manual test instructions.
- Audit run.

For every user input, define:

- Source.
- Parser.
- Validation.
- Range.
- Error message.
- Storage form.
- Whether it can reach a command, SQL, YAML path, file path, JSON, HTML, webhook, or API request.

## Patch Discipline

Keep edits close to the feature.

Do not refactor unrelated old code during security fixes unless necessary.

When adding command rewards or external spends, add validation before adding UI.

When adding a GUI, add click and drag cancellation in the same patch.

When adding storage, add save on disable and reload handling in the same patch.

## Completion Definition

A plugin task is not complete until:

- It compiles or the compile blocker is explained.
- Security audit script has run or the blocker is explained.
- Risky paths have been reasoned through.
- Config defaults match code.
- Commands in code match plugin.yml.
- No real secrets were introduced.

## Common AI Mistakes To Avoid

- Trusting inventory title instead of holder.
- Forgetting drag event.
- Handling left-click but allowing shift-click.
- Giving item before charging.
- Spending token then failing command without refund.
- Using raw player name in command without validation.
- Running Bukkit calls from async HTTP callback.
- Saving YAML paths with raw service names containing dots.
- Adding command to code but not plugin.yml.
- Adding permission to plugin.yml but not checking in code.
- Shipping example webhook or token.
- Calling a feature done without building.
