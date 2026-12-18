# Test Results

## Test method

All tests were run on the final source tree on 2026-12-17. Each target was launched as a headless Fabric dedicated server from its own module (`runServer`) with the target Java toolchain. Test setup used an empty superflat world. Chunks (0,0) and (1,0) were force-loaded. Commands were sent over RCON.

For each behavior check, the test placed a chest at 0 100 0 and a downward-facing hopper at 0 101 0, filled the relevant slots with `/item replace`, put items in the hopper, then polled until the hopper moved the expected items (or a 15 second timeout expired). The resulting chest block data was read with `/data get block` and parsed before assertions were made.

The scripts used for the in-game checks are included in `scripts/run_game_tests.py`, `scripts/rcon_client.py`, and `scripts/snbt.py`. The server-side test files are not part of the published mod.

Save and reload checks placed a Shulker Box in a chest, let a hopper pack items into it, ran `/save-all flush`, stopped the server, started the same world again, and read the chest data to confirm the packed items were still inside the Shulker Box item.

Shared unit tests (`./gradlew :common:test`) compile with Java 17 and test the pure Java packing rules with a fake stack model. All 12 tests pass.

## Summary

| Minecraft | Java | Compiled | Mixin verified | Tested | Supported | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 1.20.1 | 17 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.20.3 | 17 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.20.5 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.21.1 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.21.4 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.21.6 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.21.9 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.21.10 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 1.21.11 | 21 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 26.1 | 25 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 26.2 | 25 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 26.3 | 25 | Yes | Yes | Yes | Yes | 12/12 + save/reload |
| 26.4 | 25 | Yes | Yes | Yes | Yes | 12/12 + save/reload |

Status terms: **Compiled** means the module build produced its jar. **Mixin verified** means the server loaded the mod with the required mixin configuration and the hopper hooks were exercised. **Tested** means all 12 in-game checks below passed on that exact version. **Supported** means the module compiled, the mixin was verified, and both the in-game checks and the save/reload check passed.

## Checks

- **setup: prefilled shulker command works**: Test setup: creating a prefilled Shulker Box with commands works.
- **A: empty Shulker Box receives hopper items**: One empty Shulker Box in the chest receives all hopper items (5 stone).
- **B: matches existing internal stack**: An incoming item merges into a matching internal stack (60 stone becomes 61).
- **C: continues to next Shulker Box; chest with no free normal slots**: First Shulker Box has 1 free slot, second is empty, all normal chest slots are full: 1 item fills the first box, 2 items go to the second box.
- **D: skips full box and uses boxes with different free space**: A full box is skipped; a box with 2 free slots takes 2, the next box takes 3.
- **E: incoming item needing a new internal slot**: A new item type uses the next internal slot of the Shulker Box.
- **F: partial fit leaves remainder in hopper, chest full**: Shulker Box has 1 free slot and chest is full: 1 stone is stored, 1 stone remains in the hopper.
- **G: no Shulker Box -> normal chest insertion**: With no Shulker Box in the chest, a hopper inserts into a normal chest slot.
- **H: all Shulker Boxes full -> normal chest insertion**: With the only Shulker Box full, a hopper uses a free normal chest slot.
- **I: custom name and existing contents preserved**: Shulker Box custom name and existing contents survive packing a new item.
- **J: Shulker Box item not stored inside Shulker Box**: A hopper carrying a Shulker Box item inserts it into a normal chest slot, not inside another Shulker Box.
- **K: double chest stores items in Shulker Box**: A hopper feeding a double chest packs items into a Shulker Box item.

## Results by Minecraft version

### Minecraft 1.20.1

- Jar: `versions/1.20.1/build/libs/shulkerfeeder-1.20.1-1.0.0+1.20.1.jar`
- Java toolchain: 17
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.20.3

- Jar: `versions/1.20.3/build/libs/shulkerfeeder-1.20.3-1.0.0+1.20.3.jar`
- Java toolchain: 17
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.20.5

- Jar: `versions/1.20.5/build/libs/shulkerfeeder-1.20.5-1.0.0+1.20.5.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.21.1

- Jar: `versions/1.21.1/build/libs/shulkerfeeder-1.21.1-1.0.0+1.21.1.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.21.4

- Jar: `versions/1.21.4/build/libs/shulkerfeeder-1.21.4-1.0.0+1.21.4.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.21.6

- Jar: `versions/1.21.6/build/libs/shulkerfeeder-1.21.6-1.0.0+1.21.6.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.21.9

- Jar: `versions/1.21.9/build/libs/shulkerfeeder-1.21.9-1.0.0+1.21.9.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.21.10

- Jar: `versions/1.21.10/build/libs/shulkerfeeder-1.21.10-1.0.0+1.21.10.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 1.21.11

- Jar: `versions/1.21.11/build/libs/shulkerfeeder-1.21.11-1.0.0+1.21.11.jar`
- Java toolchain: 21
- Mappings/loader: official Mojang mappings, Loom remap; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 26.1

- Jar: `versions/26.1/build/libs/shulkerfeeder-26.1-1.0.0+26.1.jar`
- Java toolchain: 25
- Mappings/loader: unobfuscated game jar, no mappings step; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 26.2

- Jar: `versions/26.2/build/libs/shulkerfeeder-26.2-1.0.0+26.2.jar`
- Java toolchain: 25
- Mappings/loader: unobfuscated game jar, no mappings step; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 26.3

- Jar: `versions/26.3/build/libs/shulkerfeeder-26.3-1.0.0+26.3.jar`
- Java toolchain: 25
- Mappings/loader: unobfuscated game jar, no mappings step; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass

### Minecraft 26.4

- Jar: `versions/26.4/build/libs/shulkerfeeder-26.4-1.0.0+26.4.jar`
- Java toolchain: 25
- Mappings/loader: unobfuscated game jar, no mappings step; Fabric Loader 0.20.1
- In-game checks: 12/12 passed

| Check | Result |
| --- | --- |
| setup: prefilled shulker command works | Pass |
| A: empty Shulker Box receives hopper items | Pass |
| B: matches existing internal stack | Pass |
| C: continues to next Shulker Box; chest with no free normal slots | Pass |
| D: skips full box and uses boxes with different free space | Pass |
| E: incoming item needing a new internal slot | Pass |
| F: partial fit leaves remainder in hopper, chest full | Pass |
| G: no Shulker Box -> normal chest insertion | Pass |
| H: all Shulker Boxes full -> normal chest insertion | Pass |
| I: custom name and existing contents preserved | Pass |
| J: Shulker Box item not stored inside Shulker Box | Pass |
| K: double chest stores items in Shulker Box | Pass |

- Save and reload: Pass


## Rename verification (2026-12-18)

The project was renamed from Shulker Loader to Shulker Feeder. The mod ID is now `shulkerfeeder`, the Java package is `com.shulkerfeeder`, and the jar names start with `shulkerfeeder-`. The new project icon was supplied by the project owner and the old name was replaced everywhere because the Modrinth slug `shulker-loader` was already in use by an unrelated project.

All 13 module jars were rebuilt after the rename. The full 12-check in-game suite was rerun on 1.20.1 (legacy NBT path), 1.21.1 (component path with remapped official mappings), and 26.4 (unobfuscated game jar path). All three passed 12/12 after the rename.
