# Architecture

Shulker Feeder is split into one shared pure Java module and one Fabric module for each supported Minecraft version.

## Shared code

`common/src/main/java/com/shulkerfeeder/common/` has no Minecraft dependency:

- `ShulkerOps<S>` is the adapter contract for reading and writing Shulker Box contents on a version's item stack type.
- `ShulkerPacker` implements the packing rules once: scan chest slots in order, skip full or incompatible boxes, merge matching stacks, fill empty internal slots, continue to the next box, and return how many items were inserted. It never mutates the incoming stack.

The shared sources are compiled into every version module jar, so each jar is self-contained. Unit tests in `common/src/test/java/` exercise the packer with a fake stack model.

## Version modules

Each `versions/<minecraft-version>/` module has its own Gradle build, pinned Fabric Loader, Minecraft version, Java toolchain, and Mixin configuration. The feature logic stays shared; only the small adapter and hook layer is repeated per module.

### Hooks

Every module uses the same two hooks in `net.minecraft.world.level.block.entity.HopperBlockEntity`:

1. `addItem(Container, Container, ItemStack, Direction)` at HEAD. When the source is a hopper block entity and the destination is an ordinary chest, the helper packs the incoming stack into Shulker Box items in that chest. If everything was inserted, the method returns `ItemStack.EMPTY`; otherwise the incoming stack is shrunk by the inserted amount and vanilla handles the remainder.
2. `isFullContainer(Container, Direction)` at HEAD. If the destination chest still contains a Shulker Box with free space, it returns `false` so vanilla does not skip ejection when normal chest slots are full.

A `CompoundContainer` accessor Mixin recognizes double chests and rejects trapped chests and unrelated compound containers.

### Item data adapters

| Versions | Mappings | Shulker Box storage |
| --- | --- | --- |
| 1.20.1, 1.20.3 | Official Mojang mappings via Loom | `BlockEntityTag` NBT using `BlockItem.getBlockEntityData` and `ContainerHelper` |
| 1.20.5 through 1.21.11 | Official Mojang mappings via Loom | `DataComponents.CONTAINER` with `ItemContainerContents` |
| 26.1 through 26.4 | None (game jar is not obfuscated) | `DataComponents.CONTAINER` with `ItemContainerContents` |

The adapter preserves all other item data by only replacing the container contents component or the `Items` list inside the existing block entity tag.

## Build setup

- Gradle wrapper: 9.8.2
- Fabric Loom: 1.19.7
- Fabric Loader: 0.20.1
- Java toolchain: 17 for 1.20.1/1.20.3, 21 for 1.20.5 through 1.21.11, 25 for 26.1 through 26.4
- Fabric API is not required
