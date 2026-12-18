# Contributing

Thanks for taking a look at Shulker Feeder.

## Reporting issues

Open an issue at https://github.com/zunnDEV/Shulker-Feeder/issues and include:

- Minecraft version and loader version
- Which jar file you used
- What you did, what you expected, and what happened
- Any log lines or screenshots that help explain the problem

## Making changes

1. Open an issue or comment on an existing one before large changes.
2. Keep packing rules in `common/` when they do not need Minecraft classes.
3. Keep version-specific item data access and Mixin hooks in the matching `versions/<mc-version>/` module.
4. Do not add Minecraft versions that are not in the supported list without asking first. Each module pins its own toolchain and dependencies.
5. Do not add unrelated features such as new blocks, items, commands, sorting, or configuration screens.

## Building and testing

Use JDK 25 to run Gradle, with JDK 17, 21, and 25 available for toolchains.

```bash
./gradlew :common:test
cd versions/1.21.1
../../gradlew build
```

In-game tests live in `scripts/`. They expect a running Fabric dedicated server with RCON enabled. See `docs/TESTING.md` for the exact setup and current results.

Please mention which Minecraft versions you built and tested in your pull request.
