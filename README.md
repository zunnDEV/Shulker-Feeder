<div align="center">
  <img src="modrinth/icon.png" alt="Shulker Feeder icon" width="140">
  <h1>Shulker Feeder</h1>
  <p>A Fabric mod for Minecraft Java Edition that lets hoppers pack items into Shulker Boxes stored inside chests.</p>

  <a href="https://modrinth.com/mod/shulker-feeder"><img alt="Modrinth" src="https://img.shields.io/badge/Modrinth-Shulker%20Feeder-00AF5C?logo=modrinth&logoColor=white"></a>
  <img alt="Fabric" src="https://img.shields.io/badge/Loader-Fabric-DBD0B4">
  <img alt="Minecraft" src="https://img.shields.io/badge/Minecraft-1.20.1%20--%2026.4-62B47A">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-blue">
</div>

## Overview

Shulker Feeder changes how hoppers interact with chests containing Shulker Boxes. Instead of putting items directly into the chest slots, hoppers send them into the Shulker Boxes stored inside.

The Shulker Boxes stay as normal items in the chest. They are never placed, opened, or removed.

## How to use

1. Place a chest.
2. Put a hopper above it, pointing down.
3. Place one or more Shulker Boxes inside the chest.
4. Send items through the hopper.

No redstone or extra setup is required.

## Features

- Supports multiple Shulker Boxes in the same chest.
- Fills boxes in chest slot order, moving to the next one when needed.
- Merges items with existing stacks whenever possible.
- Preserves existing Shulker Box contents, names, and other item data.
- Sends leftover items to normal chest slots when a Shulker Box cannot hold the full stack.
- Works even when all normal chest slots are full, as long as a Shulker Box has space.
- Supports both single and double chests.
- No Fabric API dependency.

## Supported versions

Each jar targets one exact Minecraft version. All listed versions were built, loaded, tested in game, and checked with a save and reload.

| Minecraft | Java |
| --- | --- |
| 1.20.1, 1.20.3 | 17 |
| 1.20.5, 1.21.1, 1.21.4, 1.21.6, 1.21.9, 1.21.10, 1.21.11 | 21 |
| 26.1, 26.2, 26.3, 26.4 | 25 |

Requires Fabric Loader 0.20.1. Download the matching jar from [Modrinth](https://modrinth.com/mod/shulker-feeder) or the [releases page](https://github.com/zunnDEV/Shulker-Feeder/releases).

## Installation

1. Install Fabric Loader for your Minecraft version.
2. Put the Shulker Feeder jar for that exact Minecraft version into the `mods` folder.
3. Start the game or server.

In singleplayer the mod runs on the integrated server. For multiplayer, install it on the server. Players do not need it on their clients.

## Building from source

You need JDK 17, JDK 21, and JDK 25 installed and discoverable by Gradle toolchains. Gradle itself must run with JDK 25 because of Fabric Loom 1.19.7; older targets still compile with their assigned toolchain.

```bash
# Build every supported version
./gradlew build

# Run the shared unit tests
./gradlew :common:test

# Build one version independently
cd versions/1.21.1
../../gradlew build
```

Module jars are written to `versions/<minecraft-version>/build/libs/`.

## Project layout

```text
common/                  Shared pure Java packing rules and JUnit tests
versions/<mc-version>/   One independently buildable Fabric module per target
scripts/                 Headless RCON in-game test scripts
docs/                    Architecture notes and per-version test results
modrinth/                Modrinth project metadata, gallery, and publisher
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the hook design and [docs/TESTING.md](docs/TESTING.md) for the full test record.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) before starting.

## License

MIT. See [LICENSE](LICENSE).
