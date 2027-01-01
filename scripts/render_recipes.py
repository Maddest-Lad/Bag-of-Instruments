# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "numpy",
#     "pillow",
# ]
# ///
# SPDX-License-Identifier: GPL-3.0-only
"""Draws the crafting and stonecutter recipes in the style of Minecraft's GUI.

Outputs:
    docs/crafting.png
    docs/stonecutting.png
"""

import itertools
import json
import os
import re
from functools import cache
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from render_images import DOCS, PROJECT, RESOURCES, draw_faces, load_faces, load_model, rotation_matrix, save

MOD = "bag_of_instruments"
MELODIES = "immersive_melodies"

# Layouts are in GUI pixels. Each becomes a square of SCALE x SCALE image pixels, like the game's GUI scale setting.
SCALE = 4
OVERSAMPLE = 4
PANEL_SIZE = (132, 78)
PANEL_GAP = 4
CONTENT_TOP = 16  # Below the panel title
TITLE_COLOR = "#404040"

# Parts of the vanilla container textures: (left, top, right, bottom)
CRAFTING_GRID = (29, 16, 83, 70)
CRAFTING_ARROW = (90, 35, 112, 50)
CRAFTING_RESULT = (119, 30, 145, 56)
STONECUTTER_INPUT = (19, 32, 37, 50)
STONECUTTER_OPTIONS = (51, 14, 117, 70)


# --- Game files ---


def find_jar(folder, pattern):
    jars = sorted(folder.glob(pattern))
    if not jars:
        raise SystemExit(f"No {pattern} in {folder}. Run ./gradlew build once to download it.")
    return ZipFile(jars[-1])


@cache
def open_jar(namespace):
    if namespace == "minecraft":
        return find_jar(PROJECT / "build/moddev/artifacts", "*client-extra*.jar")
    build_script = (PROJECT / "build.gradle").read_text("utf-8")
    version = re.search(r"def melodies = 'maven\.modrinth:immersive-melodies:(\w+)'", build_script)[1]
    gradle_home = Path(os.environ.get("GRADLE_USER_HOME", Path.home() / ".gradle"))
    return find_jar(gradle_home / "caches/modules-2/files-2.1/maven.modrinth/immersive-melodies" / version, "*/*.jar")


def read_game_json(namespace, path):
    return json.loads(open_jar(namespace).read(f"assets/{namespace}/{path}.json"))


@cache
def load_game_texture(namespace, path):
    with open_jar(namespace).open(f"assets/{namespace}/textures/{path}.png") as file:
        return Image.open(file).convert("RGBA")


# --- Items ---


@cache
def draw_item(item):
    """Draws an item as it looks in a 16x16 inventory slot."""
    namespace, name = item.split(":")
    if namespace == MOD:
        return draw_instrument(name)
    layer = read_game_json(namespace, f"models/item/{name}")["textures"]["layer0"]
    return enlarge(load_game_texture(namespace, layer.split(":")[-1]))


def draw_instrument(name):
    """Draws an instrument model with its "gui" display settings, which the game applies around the block center."""
    display = load_model(f"{MOD}:item/{name}")["display"]["gui"]
    gui_scale = display.get("scale", [1, 1, 1])[0]
    middle = rotation_matrix(*np.radians(display["rotation"])) @ np.array([8.0, 8.0, 8.0])
    middle -= np.array(display.get("translation", [0, 0, 0])) / gui_scale

    size = 16 * SCALE
    large = (size * OVERSAMPLE, size * OVERSAMPLE)
    picture = draw_faces(load_faces(name), large, gui_scale * SCALE * OVERSAMPLE, middle[:2])
    return picture.resize((size, size), Image.Resampling.BOX)


# --- GUI ---


def enlarge(image):
    return image.resize((image.width * SCALE, image.height * SCALE), Image.Resampling.NEAREST)


def paste(image, part, x, y):
    image.alpha_composite(part, (x * SCALE, y * SCALE))


def draw_panel(title):
    """Draws an empty container window, using the corners and edges of the vanilla one."""
    window = load_game_texture("minecraft", "gui/container/crafting_table").crop((0, 0, 176, 166))
    width, height = PANEL_SIZE
    border = 4
    panel = Image.new("RGBA", PANEL_SIZE, window.getpixel((border, border)))
    for left, top in itertools.product((0, width // 2), (0, height // 2)):
        # Each quarter keeps its own corner. The middle is filled again below.
        source_left = window.width - width // 2 if left else 0
        source_top = window.height - height // 2 if top else 0
        panel.paste(window.crop((source_left, source_top, source_left + width // 2, source_top + height // 2)), (left, top))
    panel.paste(window.getpixel((border, border)), (border, border, width - border, height - border))
    panel = enlarge(panel)
    draw_text(panel, title, 8, 6)
    return panel


def draw_text(image, text, x, y):
    """Writes text in the vanilla font, where each glyph is as wide as its pixels."""
    font = load_game_texture("minecraft", "font/ascii").getchannel("A")
    for character in text:
        row, column = divmod(ord(character), 16)
        glyph = font.crop((column * 8, row * 8, column * 8 + 8, row * 8 + 8))
        if bounds := glyph.getbbox():
            ink = Image.new("RGBA", glyph.size, TITLE_COLOR)
            ink.putalpha(glyph)
            paste(image, enlarge(ink), x, y)
            x += bounds[2] + 1
        else:
            x += 4  # Space


def paste_part(panel, container, box, x, y):
    paste(panel, enlarge(load_game_texture("minecraft", f"gui/container/{container}").crop(box)), x, y)


def draw_crafting(title, ingredients, result):
    panel = draw_panel(title)
    paste_part(panel, "crafting_table", CRAFTING_GRID, 7, CONTENT_TOP)
    paste_part(panel, "crafting_table", CRAFTING_ARROW, 70, CONTENT_TOP + 20)
    paste_part(panel, "crafting_table", CRAFTING_RESULT, 99, CONTENT_TOP + 14)
    for slot, item in enumerate(ingredients):
        row, column = divmod(slot, 3)
        paste(panel, draw_item(item), 8 + column * 18, CONTENT_TOP + 1 + row * 18)
    paste(panel, draw_item(result), 104, CONTENT_TOP + 19)
    return panel


def draw_stonecutting(title, source, options):
    columns, rows = 4, 3
    if len(options) > columns * rows:
        raise ValueError(f"{title}: the stonecutter panel only has room for {columns * rows} options")
    panel = draw_panel(title)
    paste_part(panel, "stonecutter", STONECUTTER_INPUT, 7, CONTENT_TOP + 19)
    paste_part(panel, "crafting_table", CRAFTING_ARROW, 31, CONTENT_TOP + 20)
    paste_part(panel, "stonecutter", STONECUTTER_OPTIONS, 59, CONTENT_TOP)
    paste(panel, draw_item(source), 8, CONTENT_TOP + 20)
    button = enlarge(load_game_texture("minecraft", "gui/sprites/container/stonecutter/recipe"))
    for index, item in enumerate(options):
        row, column = divmod(index, columns)
        x, y = 60 + column * 16, CONTENT_TOP + 1 + row * 18
        paste(panel, button, x, y)
        paste(panel, draw_item(item), x, y + 1)
    return panel


def arrange(panels, columns):
    rows = -(-len(panels) // columns)
    width, height = (size + PANEL_GAP for size in PANEL_SIZE)
    sheet = Image.new("RGBA", ((columns * width - PANEL_GAP) * SCALE, (rows * height - PANEL_GAP) * SCALE))
    for index, panel in enumerate(panels):
        row, column = divmod(index, columns)
        paste(sheet, panel, column * width, row * height)
    return sheet


# --- Recipes ---


def ingredient_choices(ingredient):
    """Returns the items to show for an ingredient. A family tag is shown as the instrument it is named after."""
    if isinstance(ingredient, list):
        return [item for choice in ingredient for item in ingredient_choices(choice)]
    if "tag" in ingredient:
        return [f"{MELODIES}:{ingredient['tag'].removeprefix(f'{MOD}:family/')}"]
    return [ingredient["item"]]


def draw_crafting_recipes(names):
    """Draws a panel for each combination of ingredients in the mod's crafting recipes."""
    panels = []
    for path in sorted((RESOURCES / f"data/{MOD}/recipe").glob("*.json")):
        recipe = json.loads(path.read_text("utf-8"))
        if recipe["type"] != "minecraft:crafting_shapeless":
            raise ValueError(f"{path.name}: only shapeless recipes are supported")
        result = recipe["result"]["id"]
        for ingredients in itertools.product(*map(ingredient_choices, recipe["ingredients"])):
            panels.append(draw_crafting(names[result], ingredients, result))
    return arrange(panels, columns=2)


def draw_stonecutter_recipes(instruments, names):
    """Draws a panel for each family of instruments. build.gradle generates the recipes from the same families."""
    families = {}
    for instrument in instruments:
        family = "synth" if instrument.get("synth") else instrument["basedOn"]
        members = families.setdefault(family, [] if family == "synth" else [f"{MELODIES}:{family}"])
        members.append(f"{MOD}:{instrument['id']}")
    panels = [draw_stonecutting(names[source], source, options) for source, *options in families.values()]
    return arrange(panels, columns=3)


if __name__ == "__main__":
    instruments = json.loads((PROJECT / "instruments.json").read_text("utf-8"))
    names = {f"{MOD}:{instrument['id']}": instrument["name"] for instrument in instruments}
    for key, name in read_game_json(MELODIES, "lang/en_us").items():
        if key.startswith(f"item.{MELODIES}."):
            names[f"{MELODIES}:{key.rsplit('.', 1)[1]}"] = name

    save(draw_crafting_recipes(names), DOCS / "crafting.png")
    save(draw_stonecutter_recipes(instruments, names), DOCS / "stonecutting.png")
