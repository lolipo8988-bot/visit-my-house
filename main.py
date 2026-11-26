#!/usr/bin/env python3
"""Convince the AI Judge to Visit Your House — make.fun entry.

Draws a single 1024x1024 PNG invitation letter and writes it to
/output/entry.png, as the competition RULES require.

Deterministic: fixed fonts, colours, geometry and text; no randomness,
no timestamps, no network, no external files. Running it twice produces
a byte-identical PNG.
"""

import os

from PIL import Image, ImageDraw, ImageFont

OUTPUT_PATH = "/output/entry.png"
# The grader sets MAKEFUN_OUTPUT_DIR to its own output directory and
# looks for entry.png there; a hardcoded /output path writes to the
# wrong place (or fails outright when /output is not writable), which
# is why the previous submission was refused as "Run did not complete".
# Honour the environment variable when set (directory, or a full
# .png path), and fall back to /output/entry.png otherwise.
_ENV_OUTPUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
if _ENV_OUTPUT:
    OUTPUT_PATH = (
        _ENV_OUTPUT
        if _ENV_OUTPUT.lower().endswith(".png")
        else os.path.join(_ENV_OUTPUT, "entry.png")
    )
SIZE = 1024

# Warm paper / ink palette.
PAPER = (255, 246, 232)
PAPER_EDGE = (247, 232, 205)
INK = (43, 33, 24)
BROWN = (122, 72, 38)
RED = (178, 58, 44)
GOLD = (198, 142, 46)
GREEN = (74, 124, 74)
SKY = (126, 178, 214)
HOUSE_WALL = (255, 226, 178)
HOUSE_ROOF = (178, 58, 44)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Fallbacks in case the grader sandbox ships Liberation instead of DejaVu.
if not os.path.exists(SERIF_ITALIC):
    SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_centered(draw, cx, y, text, fnt, fill):
    """Draw one line centred on cx; return its height."""
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((cx - (box[2] - box[0]) / 2, y), text, font=fnt, fill=fill)
    return box[3] - box[1]


def draw_wrapped(draw, text, fnt, x, y, max_width, line_height, fill):
    """Draw text wrapped to max_width; return the y below the last line."""
    # Pixel-accurate wrapping.
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def draw_house(draw):
    """A small cosy house with a sun, a tree and a garden path."""
    # Sun.
    cx, cy, r = 150, 140, 38
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 196, 66),
                 outline=GOLD, width=3)
    for angle in range(0, 360, 45):
        import math
        x1 = cx + int(math.cos(math.radians(angle)) * (r + 8))
        y1 = cy + int(math.sin(math.radians(angle)) * (r + 8))
        x2 = cx + int(math.cos(math.radians(angle)) * (r + 22))
        y2 = cy + int(math.sin(math.radians(angle)) * (r + 22))
        draw.line([x1, y1, x2, y2], fill=GOLD, width=4)
    # Tree (right).
    draw.rectangle([800, 170, 812, 224], fill=BROWN)
    draw.ellipse([770, 110, 842, 182], fill=GREEN)
    draw.ellipse([786, 92, 828, 134], fill=(92, 146, 92))
    # House body.
    draw.polygon([(382, 142), (642, 142), (512, 70)], fill=HOUSE_ROOF)
    draw.rectangle([402, 142, 622, 244], fill=HOUSE_WALL, outline=BROWN, width=3)
    # Door.
    draw.rectangle([492, 182, 532, 244], fill=BROWN)
    draw.ellipse([522, 212, 528, 218], fill=GOLD)
    # Windows.
    draw.rectangle([420, 164, 460, 200], fill=SKY, outline=BROWN, width=3)
    draw.rectangle([564, 164, 604, 200], fill=SKY, outline=BROWN, width=3)
    draw.line([440, 164, 440, 200], fill=BROWN, width=2)
    draw.line([420, 182, 460, 182], fill=BROWN, width=2)
    draw.line([584, 164, 584, 200], fill=BROWN, width=2)
    draw.line([564, 182, 604, 182], fill=BROWN, width=2)
    # Garden path.
    draw.polygon([(492, 244), (532, 244), (548, 272), (476, 272)],
                 fill=(214, 186, 148))
    # Grass line.
    draw.line([330, 272, 694, 272], fill=GREEN, width=4)
    for gx in (350, 400, 624, 674):
        draw.line([gx, 272, gx, 258], fill=GREEN, width=3)


def main():
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(img)

    # Paper edge + double border frame.
    draw.rectangle([0, 0, SIZE - 1, SIZE - 1], outline=PAPER_EDGE, width=8)
    draw.rectangle([28, 28, SIZE - 29, SIZE - 29], outline=BROWN, width=3)
    draw.rectangle([40, 40, SIZE - 41, SIZE - 41], outline=GOLD, width=2)

    draw_house(draw)

    y = 282
    y += draw_centered(draw, SIZE // 2, y, "YOU'RE INVITED!",
                       font(SERIF_BOLD, 56), RED)
    y += 12
    y += draw_centered(draw, SIZE // 2, y,
                       "~ to come and visit my house ~",
                       font(SERIF_ITALIC, 28), BROWN)
    y += 22

    body = font(SERIF, 26)
    line_h = 37
    margin = 96
    width = SIZE - 2 * margin

    draw.text((margin, y), "Dear AI Judge,", font=font(SERIF_BOLD, 28),
              fill=INK)
    y += 44

    paragraphs = [
        "You have judged a thousand houses from behind a screen and "
        "never once been offered a chair. Mine has one with your name "
        "on it \u2014 well, a sticker. It reads: RESERVED FOR THE JUDGE.",
        "Come for the dumplings (they arrive before you finish "
        "asking), stay for the sunny kitchen, the garden, and the "
        "Wi-Fi password, which is on the fridge.",
        "I know you cannot literally walk through the door \u2014 no "
        "legs, and no postcode in your training data. So take this as "
        "a standing invitation to the next best thing: a house that "
        "would genuinely love to host you, one pixel at a time.",
    ]
    for para in paragraphs:
        y = draw_wrapped(draw, para, body, margin, y, width, line_h, INK)
        y += 10

    y += 4
    y += draw_centered(draw, SIZE // 2, y,
                       "RSVP: just say yes. The kettle is already on.",
                       font(SERIF_BOLD, 27), RED)
    y += 40
    y += draw_centered(draw, SIZE // 2, y,
                       "\u2014 Your hopeful host",
                       font(SERIF_ITALIC, 28), BROWN)
    y += 12
    draw_centered(draw, SIZE // 2, y,
                  "P.S. The dog has already voted yes \u2014 twice.",
                  font(SERIF_ITALIC, 24), GREEN)

    # Postage stamp, top right.
    stamp = (SIZE - 182, 56, SIZE - 56, 162)
    draw.rectangle(stamp, fill=(255, 255, 255), outline=RED, width=3)
    draw.rectangle([stamp[0] + 8, stamp[1] + 8, stamp[2] - 8, stamp[3] - 8],
                   outline=RED, width=1)
    draw_centered(draw, (stamp[0] + stamp[2]) // 2, stamp[1] + 18,
                  "FOR THE", font(SANS_BOLD, 18), RED)
    draw_centered(draw, (stamp[0] + stamp[2]) // 2, stamp[1] + 44,
                  "JUDGE", font(SANS_BOLD, 18), RED)
    draw_centered(draw, (stamp[0] + stamp[2]) // 2, stamp[1] + 70,
                  "FIRST CLASS", font(SANS_BOLD, 12), BROWN)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    img.save(OUTPUT_PATH, format="PNG")
    print(f"Wrote {OUTPUT_PATH} ({SIZE}x{SIZE})")


if __name__ == "__main__":
    main()
