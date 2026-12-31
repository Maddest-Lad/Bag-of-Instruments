# Bag of Instruments

<img align="right" src="docs/items.png" width="38%" alt="All item icons in the Bag of Instruments Creative tab">

An addon for [Immersive Melodies](https://github.com/Luke100000/ImmersiveMelodies) with 43 instruments, including electric pianos, synths, guitars, basses, chromatic percussion, and brass.

<br clear="right">

![All instrument models with their in-game names, in Creative tab order](docs/instruments.png)

## Requirements

| Mod | Version |
| --- | --- |
| Minecraft | 1.21.1 |
| NeoForge | 21.1.x, from 21.1.181 |
| Immersive Melodies | 0.8.x, from 0.8.2 |

## Building

Run `./gradlew build` with Java 21. The JAR is saved in `build/libs`.

Configure linting before each commit with `git config core.hooksPath .githooks` 

To manually trigger linting run `./gradlew spotlessApply`

## License

The code, models, textures and images are licensed under [GPL-3.0-only](LICENSE). The sounds have their own licenses, listed in the [credits](CREDITS.md).