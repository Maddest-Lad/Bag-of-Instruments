# /// script
# requires-python = ">=3.11"
# ///
# SPDX-License-Identifier: GPL-3.0-only
"""Writes docs/description.md, the project page text for CurseForge and Modrinth"""

import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT / "docs/description.md"

SECTIONS = ["Crafting", "Requirements", "License"]  # The sound credits follow the last one

REPOSITORY = "Maddest-Lad/Bag-of-Instruments"
PAGE_URL = f"https://github.com/{REPOSITORY}/blob/main/"
IMAGE_URL = f"https://raw.githubusercontent.com/{REPOSITORY}/main/"


def split_sections(readme):
    """Returns the text below the title, and each "## " section by its heading."""
    intro, *sections = re.split(r"^## ", readme, flags=re.MULTILINE)
    intro = re.sub(r"\A# .*\n", "", intro)  # Project pages already show the title
    return intro.strip(), {text.partition("\n")[0].strip(): f"## {text.strip()}" for text in sections}


def credits_table(credits):
    """Returns the table, with links such as [CC0 1.0][cc0] written out because their targets are below it."""
    targets = dict(re.findall(r"^\[(\w+)\]: (\S+)$", credits, flags=re.MULTILINE))
    table = "\n".join(line for line in credits.splitlines() if line.startswith("|"))
    return re.sub(r"\]\[(\w+)\]", lambda match: f"]({targets[match[1]]})", table)


def use_full_links(markdown):
    def replace(match):
        bang, label, target = match.groups()
        if re.match(r"[a-z]+:|#", target):
            return match[0]
        if not (PROJECT / target).is_file():
            raise FileNotFoundError(f"Link to a missing file: {target}")
        return f"{bang}[{label}]({IMAGE_URL if bang else PAGE_URL}{target})"

    return re.sub(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)", replace, markdown)


if __name__ == "__main__":
    intro, sections = split_sections((PROJECT / "README.md").read_text("utf-8"))
    credits = credits_table((PROJECT / "CREDITS.md").read_text("utf-8"))
    description = "\n\n".join([intro, *(sections[name] for name in SECTIONS), credits])
    OUTPUT.write_text(use_full_links(description) + "\n", "utf-8", newline="\n")
    print("Wrote", OUTPUT.relative_to(PROJECT).as_posix())
