# Changelog

## 1.0.0

First release.

- When a hopper sends items into a chest, items are packed into Shulker Box items stored in that chest.
- Existing Shulker Box contents and item data are kept. Matching stacks are merged up to their normal stack size.
- Shulker Boxes are never stored inside other Shulker Boxes.
- If no Shulker Box can take an item, the hopper uses normal chest insertion.
- Chests whose normal slots are full still work when a Shulker Box has room.
- Single chests and double chests are supported. Trapped chests and other containers are not handled.
- Works without redstone. No Fabric API dependency.
- Tested on every listed Minecraft version, including save and reload.
