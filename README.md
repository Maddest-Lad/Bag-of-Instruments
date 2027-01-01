![All instrument models with their in-game names, in Creative tab order](docs/instruments.png)

Bag of Instruments is an addon for [Immersive Melodies](https://github.com/Luke100000/ImmersiveMelodies) with 43 instruments, including electric pianos, synths, guitars, basses, chromatic percussion, and brass.

## Crafting

Craft a Square Lead from a piano, redstone, and either quartz or an amethyst shard. Any instrument cut from a piano also works.

![Crafting recipes for the Square Lead: a piano, redstone, and either quartz or an amethyst shard](docs/crafting.png)

Put an Immersive Melodies instrument into a stonecutter to turn it into a new instrument. Instruments can be freely swapped to any other instrument within their own category.

![Stonecutter recipes: each starting instrument and the instruments it can be cut into, as listed in the table below](docs/stonecutting.png)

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

It checks Java formatting with Spotless (`./gradlew spotlessApply`), redraws the mod icon and docs images whenever instrument assets or recipes change (`uv run scripts/render_images.py` and `uv run scripts/render_recipes.py`), and rewrites the CurseForge and Modrinth [description](docs/description.md) whenever this README or the credits change (`uv run scripts/write_description.py`). The scripts require Python & [uv](https://docs.astral.sh/uv/), and the recipe images use game files that `./gradlew build` downloads.

## Releasing

Versions follow [Semantic Versioning](https://semver.org) and come from [Conventional Commits](https://www.conventionalcommits.org) on `main`:

| Commit | Use for | Before 1.0.0 | From 1.0.0 |
| --- | --- | --- | --- |
| `fix:` | Bug fixes, corrected sounds or models | Patch | Patch |
| `feat:` | New instruments or features | Minor | Minor |
| `feat!:` or `fix!:` | Anything that breaks existing worlds or modpacks, such as removing or renaming an instrument ID or dropping a supported version | Minor | Major |

Other types, such as `docs:`, `chore:` and `refactor:`, do not cause a release.

[release-please](https://github.com/googleapis/release-please) collects these commits in a release pull request. Merge it to update the version and changelog, create the GitHub release, and upload the JAR to CurseForge.

## License

The code, models, textures and images are licensed under [GPL-3.0-only](LICENSE). The recipe images include item icons from [Immersive Melodies](https://github.com/Luke100000/ImmersiveMelodies) by Luke100000, also licensed under GPL-3.0, and Minecraft textures, which belong to Mojang and are not covered by the GPL. The sounds have their own licenses, listed in the [credits](CREDITS.md).