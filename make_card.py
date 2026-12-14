#!/usr/bin/env python3
"""Render front-door.png, the preview card, from sites.json.

The card carries a count per group, so it is drawn from the same list the page
is drawn from. A number typed into a picture goes stale the first time the list
changes, and nobody sees it happen.

Needs Pillow, which is the one dependency in this repository and is used only
here, never by the page.
"""

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import DESCRIPTION  # noqa: E402  the same sentence the page carries

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "sites.json")
OUT = os.path.join(HERE, "front-door.png")

W, H = 1200, 630
BG = (27, 23, 37)
GOLD = (184, 134, 43)
INK = (246, 241, 231)
MUTED = (107, 119, 135)
RULE = (90, 98, 112)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve"]


def number_word(count):
    return WORDS[count] if count < len(WORDS) else str(count)


def card_labels(data):
    """One label per group, with the count taken from the list itself."""
    labels = []
    for group in data["groups"]:
        count = len(group["items"])
        unit = group["unit"] if count == 1 else group["units"]
        word = number_word(count)
        free = "free " if group.get("free") and count != 1 else ""
        labels.append("%s %s%s" % (word.capitalize(), free, unit))
    return labels


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, face, width):
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textlength(candidate, font=face) <= width:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def render(data, out=OUT):
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, W, 8], fill=GOLD)

    label_face = font(SANS_BOLD, 20)
    title_face = font(SERIF, 92)
    body_face = font(SANS, 34)
    head_face = font(SANS_BOLD, 30)
    box_face = font(SANS, 26)
    foot_face = font(SANS, 22)

    draw.text((85, 62), "COLD START", font=label_face, fill=GOLD)
    draw.text((80, 108), "Cold Start", font=title_face, fill=INK)

    y = 250
    for line in wrap(draw, DESCRIPTION, body_face, 560):
        draw.text((85, y), line, font=body_face, fill=INK)
        y += 46

    draw.text((700, 150), "Everything we have", font=head_face, fill=INK)
    draw.text((700, 188), "made, in one list.", font=head_face, fill=INK)

    y = 255
    for label in card_labels(data):
        draw.rounded_rectangle([700, y, 1140, y + 62], radius=10, outline=RULE, width=1)
        draw.text((724, y + 16), label, font=box_face, fill=INK)
        y += 83

    draw.text((85, 540), "coldstartkits.github.io", font=foot_face, fill=MUTED)
    image.save(out, "PNG", optimize=True)
    return out


def main(argv):
    with open(DATA, encoding="utf-8") as handle:
        data = json.load(handle)
    path = render(data)
    print("wrote %s: %s" % (os.path.basename(path), ", ".join(card_labels(data))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
