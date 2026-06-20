# Inventory, GUI, Item, Prompt, And Interaction Rules

## GUI Identification

Use a dedicated holder per GUI:

```java
private record ExampleHolder(long id, int page) implements InventoryHolder {
    @Override public Inventory getInventory() { return null; }
}
```

Then check:

```java
InventoryHolder holder = event.getView().getTopInventory().getHolder();
if (!(holder instanceof ExampleHolder example)) return;
```

Do not depend on inventory titles. Titles can collide and are not authoritative.

Paper's current custom holder guidance explicitly recommends holder checks for plugin-created inventories. Store page, category, transaction id, or immutable context on the holder instead of reverse-parsing UI text.

## Click Handling

For managed GUI:

1. Confirm clicker is player.
2. Confirm holder type.
3. Cancel event before custom behavior.
4. Use raw slot.
5. Ignore out-of-range slots.
6. Re-check permission.
7. Re-resolve server-side model by id/page/index.
8. Handle only intended click types.

Block unsupported actions. Never assume a normal left-click.

If a handler needs to close/open another inventory from a click path, cancel first and schedule that UI change for the next tick. Inventory click/drag events are fired during inventory mutation; immediate UI changes can be overwritten or corrupt assumptions.

High-risk `InventoryAction` values:

- `MOVE_TO_OTHER_INVENTORY`
- `HOTBAR_SWAP`
- `HOTBAR_MOVE_AND_READD`
- `COLLECT_TO_CURSOR`
- `DROP_ALL_CURSOR`
- `DROP_ONE_CURSOR`
- `DROP_ALL_SLOT`
- `DROP_ONE_SLOT`
- `SWAP_WITH_CURSOR`
- `PLACE_ALL`
- `PLACE_SOME`
- `PLACE_ONE`
- `PICKUP_ALL`
- `PICKUP_HALF`
- `PICKUP_SOME`
- `PICKUP_ONE`

## Drag Handling

If any raw dragged slot touches the top GUI and the GUI is read-only, cancel.

If a GUI accepts input slots, allow only those slots and cancel if any dragged slot touches controls or display slots.

Canceling the drag prevents the drag result map from applying. If you need to modify slots touched by the drag, cancel and apply your own change after the event or on the next tick.

For trades, if drag changes own slots, reset ready state and sync displays.

## Close/Quit Handling

Implement cleanup for:

- `InventoryCloseEvent`
- `PlayerQuitEvent`
- Plugin disable
- Reload command
- Timeout tasks

Return pending items to owner. Drop leftovers safely only after trying inventory.

## Chat And Sign Prompts

Prompt flows are dangerous because chat/sign text is raw user input.

Rules:

- Store prompt state by UUID.
- Add timeout.
- Cancel prompt on quit/reload/disable.
- Parse on async chat only for text; schedule Bukkit mutations to main thread.
- Validate type/range/enum.
- Do not concatenate raw prompt text into commands.
- For sign prompts, restore original sign state on cancel/timeout/reload.

Prefer menus, item pickers, and controlled enum choices over free text.

On modern Paper, use `AsyncChatEvent` for chat prompts and remember it is asynchronous. Parse text there, then schedule Bukkit state changes back onto the correct server thread. Avoid the deprecated Bukkit conversation API for new prompt systems.

## Item Rendering

When showing a listing/reward/order item:

- Clone first.
- Apply display name/lore to clone.
- Never mutate stored item.
- Add clear lore for price, seller, age, click behavior.
- Do not store business logic in lore.

Use Persistent Data Container for plugin-owned tags when you must mark items, entities, worlds, or tile states. Do not use lore/display names as authority; they are user-visible and collision-prone. Reuse `NamespacedKey` objects and remember PDC movement between holder types is not always automatic.

## Item Validation

Reject:

- Null item.
- AIR.
- Amount <= 0.
- Overstacked amounts unless server intentionally supports them.
- Materials denied by exact/prefix/suffix/contains filter.
- Legacy materials when not allowed.
- Known unsafe by name.

Review carefully:

- Shulker boxes.
- Bundles.
- Written books.
- Writable books.
- Enchanted books.
- Player heads.
- Potions.
- Suspicious stew.
- Fireworks.
- Spawn eggs.
- Armor/tools/weapons with custom meta.
- Items with persistent data container values.

For container items, inspect `BlockStateMeta` and hidden contents before allowing market/listing features.

## Capacity Checks

Before giving an item:

- Clone player inventory or simulate add.
- Use `Inventory#addItem` on clone to test leftovers.
- Do not rely only on first empty slot because stacks can merge.

Delivery:

- Add clone.
- Drop leftovers naturally at player location.
- Log only if leftovers imply unexpected state.

## Material Names

Use `Material.matchMaterial` carefully. Normalize with `Locale.ROOT`.

If supporting legacy names, make it an explicit config option and log warnings.

For generated markets, block `LEGACY_` names and dangerous materials.

## GUI Pagination

Rules:

- Page size must match content slots.
- Clamp page to valid range.
- Recompute item list on click.
- Validate index after recompute.
- Navigation slots must be controls and cancelled.

Do not store raw item objects only in GUI; store ids/page/category and resolve server-side.

## Player Identity

Use UUID for state. Use exact online player names for commands only after safe-name validation.

For cracked/mixed servers, be explicit about identity mode. Do not mix premium UUID assumptions with offline UUID behavior.
