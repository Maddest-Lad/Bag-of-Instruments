# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "numpy",
#     "pillow",
# ]
# ///
# SPDX-License-Identifier: GPL-3.0-only
"""Draws the mod icon and docs/ overview image from the item models.

Outputs:
    src/main/resources/icon.png
    docs/icon.png (a copy, for project pages)
    docs/instruments.png
"""

import json
import math
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parent.parent
RESOURCES = PROJECT / "src/main/resources"
ASSETS = RESOURCES / "assets/bag_of_instruments"
DOCS = PROJECT / "docs"

ICON_INSTRUMENT = "star_theme"
ICON_FILL = 0.84
BANNER_TEXT = "Bag of Instruments"
TEXT_OUTLINE = "#1b1a2b"


# --- Image layout ---


def save(image, path):
    image.save(path, optimize=True)
    print("Wrote", path.relative_to(PROJECT).as_posix())


def draw_icon():
    icon = Image.open(DOCS / "icon_bg.png").convert("RGBA")
    box = (round(icon.width * ICON_FILL), round(icon.height * ICON_FILL))
    instrument = draw_to_fit(load_faces(ICON_INSTRUMENT), box)
    paste_centered(icon, instrument, icon.width / 2, icon.height / 2)
    return icon.convert("RGB")


def draw_overview(instruments):
    """Draws docs/instruments.png: the banner text above a grid of every instrument."""
    banner_height = 190
    columns = 9
    cell_width, cell_height = 208, 225
    picture_box = (178, 138)
    picture_middle = 78
    text_top = 150
    line_height = 26
    font = load_font(24)

    rows = [instruments[i : i + columns] for i in range(0, len(instruments), columns)]
    sheet = Image.new("RGBA", (columns * cell_width, banner_height + len(rows) * cell_height))
    draw = ImageDraw.Draw(sheet)
    draw_banner(draw, sheet.width / 2, banner_height / 2)

    for row, members in enumerate(rows):
        left = (sheet.width - len(members) * cell_width) / 2
        top = banner_height + row * cell_height
        for column, instrument in enumerate(members):
            middle = left + (column + 0.5) * cell_width
            picture = draw_to_fit(load_faces(instrument["id"]), picture_box)
            paste_centered(sheet, picture, middle, top + picture_middle)
            for line_num, line in enumerate(split_name(instrument["name"], font)):
                position = (middle, top + text_top + line_num * line_height)
                draw.text(position, line, "white", font, anchor="ma", stroke_width=2, stroke_fill=TEXT_OUTLINE)
    return sheet


def draw_banner(draw, x, y):
    font = load_font(120)
    draw.text((x, y), BANNER_TEXT, "white", font, anchor="mm", stroke_width=8, stroke_fill=TEXT_OUTLINE)


def split_name(name, font, max_width=155):
    words = name.replace("Electric Piano", "Electric\N{NO-BREAK SPACE}Piano").split(" ")
    if font.getlength(name) <= max_width or len(words) == 1:
        return [name]
    splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return min(splits, key=lambda lines: max(map(font.getlength, lines)))


def load_font(size):
    try:
        return ImageFont.truetype("segoeuib.ttf", size)  # Segoe UI Bold
    except OSError:
        return ImageFont.load_default(size)


def paste_centered(sheet, picture, x, y):
    sheet.alpha_composite(picture, (round(x - picture.width / 2), round(y - picture.height / 2)))


# --- 3D Math & Minecraft Lighting ---


def rotation_matrix(x, y, z):
    """Rotates around Z, then Y, then X (matching Minecraft display rotations)."""
    cx, sx = math.cos(x), math.sin(x)
    cy, sy = math.cos(y), math.sin(y)
    cz, sz = math.cos(z), math.sin(z)
    rx = np.array([
        [1,  0,   0],
        [0, cx, -sx],
        [0, sx,  cx],
    ])
    ry = np.array([
        [ cy, 0, sy],
        [  0, 1,  0],
        [-sy, 0, cy],
    ])
    rz = np.array([
        [cz, -sz, 0],
        [sz,  cz, 0],
        [ 0,   0, 1],
    ])
    return rx @ ry @ rz


def _gui_light_directions():
    """Minecraft's two directional lights for "gui_light": "front", in our view space (+Y up)."""
    raw_lights = np.array([[0.2, 1.0, -0.7], [-0.2, 1.0, 0.7]])
    raw_lights /= np.linalg.norm(raw_lights, axis=1, keepdims=True)
    # Match Lighting.setupForFlatItems(), then flip Y from GUI (+Y down) to view (+Y up).
    gui_turn = rotation_matrix(0, -math.pi / 8, 0) @ rotation_matrix(3 * math.pi / 4, 0, 0)
    return (raw_lights @ gui_turn.T) * np.array([1.0, -1.0, 1.0])


GUI_LIGHTS = _gui_light_directions()


def item_brightness(normal):
    """Diffuse + ambient brightness for a face normal under Minecraft's flat GUI lighting."""
    diffuse = np.maximum(GUI_LIGHTS @ normal, 0.0).sum()
    return min(1.0, 0.4 + 0.6 * diffuse)


# --- Model & Texture Loading ---


# Corners of each box side in counter-clockwise order starting at texture top-left:
#   0: top-left, 1: bottom-left (+V), 2: bottom-right, 3: top-right (+U)
# Each triple indexes (from=0, to=1) along (X, Y, Z).
SIDE_CORNERS = {
    "down":  [(0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)],
    "up":    [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
    "north": [(1, 1, 0), (1, 0, 0), (0, 0, 0), (0, 1, 0)],
    "south": [(0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 1, 1)],
    "west":  [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)],
    "east":  [(1, 1, 1), (1, 0, 1), (1, 0, 0), (1, 1, 0)],
}


@dataclass
class Face:
    """One visible textured quad in view space (X right, Y up, Z toward viewer).

    `edges` has shape (2, 3): row 0 runs top-left -> bottom-left, row 1 runs top-left -> top-right.
    `uv_edges` has the matching two vectors in texture pixel coordinates.
    """

    origin: np.ndarray
    edges: np.ndarray
    uv_origin: np.ndarray
    uv_edges: np.ndarray
    texture: np.ndarray  # RGBA float array
    brightness: float

    def screen_corners(self):
        """The 2D (X, Y) positions of the four quad corners."""
        offsets = np.array([(0, 0), (1, 0), (0, 1), (1, 1)])
        return (self.origin + offsets @ self.edges)[:, :2]


def load_faces(instrument):
    """Returns the faces of an instrument that face the viewer in the GUI."""
    model = load_model(f"bag_of_instruments:item/{instrument}")
    rotation = rotation_matrix(*np.radians(model["display"]["gui"]["rotation"]))

    faces = []
    for element in model["elements"]:
        if "rotation" in element:
            raise ValueError(f"{instrument}: rotated model elements are not supported")
        xs, ys, zs = zip(element["from"], element["to"])
        for side, spec in element["faces"].items():
            corners = np.array([(xs[i], ys[j], zs[k]) for i, j, k in SIDE_CORNERS[side]], float)
            corners = corners @ rotation.T

            # Row 0 = down edge (+V), row 1 = right edge (+U); cross product points outward.
            edges = np.array([corners[1] - corners[0], corners[3] - corners[0]])
            normal = np.cross(edges[0], edges[1])
            normal /= np.linalg.norm(normal)
            if normal[2] < 1e-6:
                continue  # Back-facing

            texture = load_texture(resolve_texture(model["textures"], spec["texture"]))
            tex_size = np.array([texture.shape[1], texture.shape[0]], float)
            uv = uv_corners(spec) * (tex_size / 16.0)
            uv_edges = np.array([uv[1] - uv[0], uv[3] - uv[0]])
            faces.append(Face(corners[0], edges, uv[0], uv_edges, texture, item_brightness(normal)))
    return faces


@cache
def load_model(name):
    path = ASSETS / f"models/{name.removeprefix('bag_of_instruments:')}.json"
    model = json.loads(path.read_text("utf-8"))
    if "parent" not in model:
        return model
    parent = load_model(model["parent"])
    return {
        "textures": parent.get("textures", {}) | model.get("textures", {}),
        "display": parent.get("display", {}) | model.get("display", {}),
        "elements": model.get("elements") or parent.get("elements"),
    }


def resolve_texture(textures, name):
    while name.startswith("#"):
        name = textures[name[1:]]
    return name


@cache
def load_texture(name):
    path = ASSETS / f"textures/{name.removeprefix('bag_of_instruments:')}.png"
    return np.array(Image.open(path).convert("RGBA"), float)


def uv_corners(spec):
    u1, v1, u2, v2 = spec["uv"]
    corners = [(u1, v1), (u1, v2), (u2, v2), (u2, v1)]
    turns = spec.get("rotation", 0) // 90
    return np.array(corners[turns:] + corners[:turns], float)


# --- Software Rasterizer ---


def draw_to_fit(faces, box):
    """Draws faces as large as fits in `box` with 4x supersampled anti-aliasing."""
    oversample = 4
    all_corners = np.concatenate([face.screen_corners() for face in faces])
    low, high = all_corners.min(axis=0), all_corners.max(axis=0)
    scale = min(box / (high - low))
    center = (low + high) / 2

    hi_res_size = (box[0] * oversample, box[1] * oversample)
    large = draw_faces(faces, hi_res_size, scale * oversample, center)
    return large.resize(box, Image.Resampling.BOX)


def draw_faces(faces, size, scale, center):
    """Orthographically rasterizes `faces` at `scale` pixels per model unit."""
    width, height = size
    xs = (np.arange(width) + 0.5 - width / 2) / scale + center[0]
    ys = (height / 2 - np.arange(height) - 0.5) / scale + center[1]
    pixels = np.stack(np.meshgrid(xs, ys), axis=-1)

    image = np.zeros((height, width, 4))
    depth_buffer = np.full((height, width), -np.inf)
    for face in faces:
        rasterize_face(face, pixels, size, scale, center, image, depth_buffer)
    return Image.fromarray(image.round().astype(np.uint8))


def pixel_bounds(face, size, scale, center):
    """Returns (row_slice, col_slice) covering a face's 2D bounding box."""
    width, height = size
    corners = face.screen_corners()
    (left, bottom), (right, top) = corners.min(axis=0), corners.max(axis=0)

    col_start = max(0, math.floor((left - center[0]) * scale + width / 2))
    col_end = min(width, math.ceil((right - center[0]) * scale + width / 2))
    row_start = max(0, math.floor(height / 2 - (top - center[1]) * scale))
    row_end = min(height, math.ceil(height / 2 - (bottom - center[1]) * scale))
    return slice(row_start, row_end), slice(col_start, col_end)


def rasterize_face(face, pixels, size, scale, center, image, depth_buffer):
    rows, cols = pixel_bounds(face, size, scale, center)
    if rows.start >= rows.stop or cols.start >= cols.stop:
        return

    # Express each pixel in the bounding box as (s, t) along the face's two edges.
    to_face_coords = np.linalg.inv(face.edges[:, :2])
    st = (pixels[rows, cols] - face.origin[:2]) @ to_face_coords
    depth = face.origin[2] + st @ face.edges[:, 2]

    in_quad = (st[..., 0] >= 0) & (st[..., 0] < 1) & (st[..., 1] >= 0) & (st[..., 1] < 1)
    depth_patch = depth_buffer[rows, cols]
    visible = in_quad & (depth > depth_patch)
    if not visible.any():
        return

    u, v = (face.uv_origin + st[visible] @ face.uv_edges).T
    tex_h, tex_w = face.texture.shape[:2]
    colors = face.texture[v.astype(int).clip(0, tex_h - 1), u.astype(int).clip(0, tex_w - 1)]

    shade = np.array([face.brightness, face.brightness, face.brightness, 1.0])
    image_patch = image[rows, cols]
    image_patch[visible] = colors * shade
    depth_patch[visible] = depth[visible]


if __name__ == "__main__":
    instruments = json.loads((PROJECT / "instruments.json").read_text("utf-8"))
    icon = draw_icon()
    save(icon, RESOURCES / "icon.png")
    save(icon, DOCS / "icon.png")
    save(draw_overview(instruments), DOCS / "instruments.png")
