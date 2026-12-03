#!/usr/bin/env python3
"""news-image-20261203 entry: compose entry.png from the generated art.

The artwork (art.png, generated fresh this round by the media pipeline)
is a five-panel newspaper-style illustration of 3 December 2026. This
script lays it out as a front page: masthead on top, the art in the
middle, and one caption line per story at the foot. Output is a
1024x1024 PNG under 1 MiB, the competition's image limits.

    python3 draw.py            # regenerates entry.png (needs Pillow)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ART = HERE / "art.png"
OUT = HERE / "entry.png"

SIZE = 1024
MAX_BYTES = 1_048_576

MASTHEAD_H = 78
FOOTER_H = 132
ART_H = SIZE - MASTHEAD_H - FOOTER_H

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RULE = (120, 110, 95)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SERIF = str(FONT_DIR / "DejaVuSerif.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")

TITLE = "THE WORLD IN ONE DAY"
DATE_LINE = "Thursday, 3 December 2026  ·  Five stories, one image"

# (panel tag, caption) — facts first reported 2–3 December 2026, see README.
STORIES = [
    ("BUFFETT", "Warren Buffett, the 'Oracle of Omaha', dies at 96 — tributes pour in worldwide."),
    ("BEIJING", "Xi meets Kim in Beijing — Kim's first state visit to China in 15 years."),
    ("WASHINGTON", "US Senate passes bill forcing release of more Epstein files; sent to Trump."),
    ("KYIV", "Russia pounds Ukraine — 19 killed, an embassy damaged in the strikes."),
    ("CALIFORNIA", "Deadly storm floods Los Angeles — mudslides, submerged streets, emergency declared."),
]


def load_art():
    """The generated artwork, cropped to the layout's art area."""
    im = Image.open(ART).convert("RGB")
    return im


def draw_masthead(page):
    """Title + date line, with a rule underneath."""
    draw = ImageDraw.Draw(page)
    title_font = ImageFont.truetype(SERIF_BOLD, 40)
    date_font = ImageFont.truetype(SERIF, 17)
    tw = draw.textlength(TITLE, font=title_font)
    draw.text(((SIZE - tw) / 2, 8), TITLE, font=title_font, fill=INK)
    dw = draw.textlength(DATE_LINE, font=date_font)
    draw.text(((SIZE - dw) / 2, 52), DATE_LINE, font=date_font, fill=(90, 82, 70))
    draw.line([(24, MASTHEAD_H - 4), (SIZE - 24, MASTHEAD_H - 4)], fill=RULE, width=2)


def draw_footer(page):
    """One caption line per story, tag in bold + short caption."""
    draw = ImageDraw.Draw(page)
    tag_font = ImageFont.truetype(SANS_BOLD, 15)
    cap_font = ImageFont.truetype(SANS, 15)
    y = MASTHEAD_H + ART_H + 10
    for tag, caption in STORIES:
        label = tag + "  —  "
        draw.text((24, y), label, font=tag_font, fill=INK)
        x = 24 + draw.textlength(label, font=tag_font)
        draw.text((x, y), caption, font=cap_font, fill=(40, 38, 34))
        y += 24
    draw.line([(24, MASTHEAD_H + ART_H + 4), (SIZE - 24, MASTHEAD_H + ART_H + 4)],
              fill=RULE, width=1)


def fit_art(art):
    """Resize the artwork to the layout area and palette-quantize it so
    the finished front page stays under the 1 MiB limit. Text is drawn
    afterwards, so it stays crisp."""
    fitted = art.resize((SIZE, ART_H), Image.LANCZOS)
    return fitted.quantize(colors=80, method=Image.Quantize.MEDIANCUT,
                           dither=Image.Dither.NONE).convert("RGB")


def main():
    art = load_art()
    page = Image.new("RGB", (SIZE, SIZE), PAPER)
    page.paste(fit_art(art), (0, MASTHEAD_H))
    draw_masthead(page)
    draw_footer(page)
    page.save(OUT, optimize=True)
    print(f"entry.png: {OUT.stat().st_size} bytes, {SIZE}x{SIZE}")


if __name__ == "__main__":
    main()
