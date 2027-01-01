# Bag of Instruments

An addon for [Immersive Melodies](https://github.com/Luke100000/ImmersiveMelodies) with 43 instruments, including electric pianos, synths, guitars, basses, chromatic percussion, and brass.

![All instrument models with their in-game names, in Creative tab order](docs/instruments.png)

## Crafting

Put an Immersive Melodies instrument in a stonecutter to turn it into a related one. Once cut, instruments can be freely swapped to another instrument within their own category.

| Initial Instrument | Options |
| --- | --- |
| Piano | Pianos, clavinet, organs, harpsichord, celesta, music box |
| Square Lead | Synths, choir, fretless synth bass |
| Handpan | Marimba, xylophone, glockenspiel, steel drums, kalimba, musical glass |
| Triangle | Hand chime, Tinker Bell, village bell |
| Lute | Banjo, guitars |
| Ender Bass | Upright bass, electric basses |
| Vielle | Cellos |
| Flute | Recorder, ocarina, Solo Vox |
| Trumpet | Saxophones, ZUNpet |

## Requirements

| Mod | Version |
| --- | --- |
| Minecraft | 1.21.1 |
| NeoForge | 21.1.x, from 21.1.181 |
| Immersive Melodies | 0.8.x, from 0.8.2 |

## Building

Run `./gradlew build` with Java 21

Enable the pre-commit hook with `git config core.hooksPath .githooks`.

It checks Java formatting with Spotless (`./gradlew spotlessApply`), and redraws the mod icon and docs image whenever instrument assets change (`uv run scripts/render_images.py` requires Python & [uv](https://docs.astral.sh/uv/)).


## License

The code, models, textures and images are licensed under [GPL-3.0-only](LICENSE). The sounds have their own licenses, listed in the [credits](CREDITS.md).