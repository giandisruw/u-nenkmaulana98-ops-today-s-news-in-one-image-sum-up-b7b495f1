#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news summary as a newspaper front page.

Writes one PNG (1024x1024, under 1 MiB) to /output/entry.png
($MAKEFUN_OUTPUT_DIR overrides the output directory).

The news is baked into this file: one lead story plus five smaller
stories, every one verified against real reporting of Sunday 6 December
2026 and naming its source and the date on the page. All artwork is
original, drawn in code with PIL — no photographs, no network, no clock,
so every run writes byte-identical output. Standard library + PIL only.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
NAVY = (16, 28, 58)
GOLD = (217, 164, 65)
INK = (24, 24, 24)
BODY = (58, 58, 58)
FAINT = (110, 110, 110)
CARD = (255, 255, 255)
BORDER = (190, 185, 170)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)            # noqa: E731


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, fnt, x, y, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def tag_chip(draw, x, y, text, color):
    """Coloured tag chip; returns its width."""
    fnt = SANS_B(16)
    tw = draw.textlength(text, font=fnt)
    w = int(tw) + 22
    h = 28
    draw.rounded_rectangle([x, y, x + w, y + h], radius=5, fill=color)
    draw.text((x + 11, y + 5), text, font=fnt, fill=(255, 255, 255))
    return w


def source_line(draw, x, y, source):
    draw.text((x, y), "6 December 2026  ·  " + source,
              font=SANS(15), fill=FAINT)


def ballot_box(draw, x, y, s, color):
    """A ballot box with a slip going in; s = box width."""
    # slip
    draw.polygon([(x + s * 0.32, y - s * 0.28), (x + s * 0.62, y - s * 0.28),
                  (x + s * 0.62, y + s * 0.02), (x + s * 0.32, y + s * 0.02)],
                 fill=(255, 255, 255), outline=color, width=3)
    draw.line([(x + s * 0.38, y - s * 0.18), (x + s * 0.56, y - s * 0.18)],
              fill=color, width=3)
    draw.line([(x + s * 0.38, y - s * 0.08), (x + s * 0.56, y - s * 0.08)],
              fill=color, width=3)
    # lid + slot
    draw.rectangle([x, y, x + s, y + s * 0.12], fill=color)
    draw.rectangle([x + s * 0.35, y + s * 0.04, x + s * 0.65, y + s * 0.08],
                   fill=PAPER)
    # box body
    draw.rectangle([x + s * 0.06, y + s * 0.12, x + s * 0.94, y + s * 0.95],
                   fill=color)
    # check mark on the box
    draw.line([(x + s * 0.28, y + s * 0.55), (x + s * 0.44, y + s * 0.72),
               (x + s * 0.72, y + s * 0.32)], fill=(255, 255, 255), width=6)


def shield(draw, x, y, s, color):
    pts = [(x + s * 0.5, y), (x + s, y + s * 0.18), (x + s * 0.92, y + s * 0.62),
           (x + s * 0.5, y + s), (x + s * 0.08, y + s * 0.62),
           (x, y + s * 0.18)]
    draw.polygon(pts, fill=color)
    draw.line([(x + s * 0.32, y + s * 0.48), (x + s * 0.46, y + s * 0.64),
               (x + s * 0.72, y + s * 0.3)], fill=(255, 255, 255), width=5)


def pawn(draw, x, y, s, color):
    draw.ellipse([x + s * 0.32, y, x + s * 0.68, y + s * 0.36], fill=color)
    draw.polygon([(x + s * 0.38, y + s * 0.34), (x + s * 0.62, y + s * 0.34),
                  (x + s * 0.78, y + s * 0.78), (x + s * 0.22, y + s * 0.78)],
                 fill=color)
    draw.rectangle([x + s * 0.14, y + s * 0.78, x + s * 0.86, y + s * 0.94],
                   fill=color)


def star(draw, x, y, s, color):
    import math
    cx, cy, r = x + s / 2, y + s / 2, s / 2
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=color)


def columns(draw, x, y, s, color):
    # pediment
    draw.polygon([(x, y + s * 0.28), (x + s / 2, y), (x + s, y + s * 0.28)],
                 fill=color)
    for i in range(3):
        cx = x + s * (0.18 + 0.32 * i)
        draw.rectangle([cx - s * 0.06, y + s * 0.34, cx + s * 0.06,
                        y + s * 0.82], fill=color)
    draw.rectangle([x, y + s * 0.82, x + s, y + s * 0.95], fill=color)


def plane(draw, x, y, s, color):
    # simple side-view airplane silhouette
    draw.ellipse([x, y + s * 0.32, x + s, y + s * 0.58], fill=color)
    draw.polygon([(x + s * 0.42, y + s * 0.44), (x + s * 0.62, y + s * 0.44),
                  (x + s * 0.78, y + s * 0.86), (x + s * 0.52, y + s * 0.86)],
                 fill=color)
    draw.polygon([(x + s * 0.82, y + s * 0.3), (x + s * 0.95, y + s * 0.1),
                  (x + s, y + s * 0.42)], fill=color)
    draw.rectangle([x + s * 0.08, y + s * 0.38, x + s * 0.2, y + s * 0.52],
                   fill=color)


def card(draw, x, y, w, h, tag, tag_color, headline, body, source, pic):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8,
                           fill=CARD, outline=BORDER, width=1)
    tag_chip(draw, x + 16, y + 14, tag, tag_color)
    pic(x + w - 62, y + 12, 46, tag_color)
    hf = SANS_B(27)
    lines = wrap(draw, headline, hf, w - 32)[:2]
    draw_lines(draw, lines, hf, x + 16, y + 52, INK, 33)
    bf = SANS(19)
    blines = wrap(draw, body, bf, w - 32)[:2]
    draw_lines(draw, blines, bf, x + 16, y + 124, BODY, 23)
    source_line(draw, x + 16, y + h - 26, source)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 150], fill=NAVY)
    title = "THE WORLD TODAY"
    tf = SERIF_B(56)
    d.text(((W - d.textlength(title, font=tf)) / 2, 16), title,
           font=tf, fill=(255, 255, 255))
    date = "SUNDAY  •  6 DECEMBER 2026"
    df = SANS_B(34)
    d.text(((W - d.textlength(date, font=df)) / 2, 80), date,
           font=df, fill=GOLD)
    tag = "Six stories from Sunday — as reported today"
    tgf = SANS(18)
    d.text(((W - d.textlength(tag, font=tgf)) / 2, 122), tag,
           font=tgf, fill=(200, 205, 220))
    d.rectangle([0, 150, W, 156], fill=GOLD)

    # ---- lead story: Gambia ----
    lx, ly, lw, lh = 20, 168, 984, 216
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=8,
                        fill=CARD, outline=BORDER, width=1)
    tag_chip(d, lx + 18, ly + 16, "GAMBIA  •  ELECTION", (160, 32, 32))
    ballot_box(d, lx + lw - 210, ly + 40, 150, (160, 32, 32))
    hf = SANS_B(38)
    head = "Gambia awaits its verdict"
    d.text((lx + 18, ly + 56), head, font=hf, fill=INK)
    bf = SANS(21)
    body = ("Gambians voted on Saturday in a presidential election, with "
            "incumbent Adama Barrow seeking a third term against six "
            "challengers. Results are expected on Sunday night.")
    lines = wrap(d, body, bf, lw - 260)[:3]
    draw_lines(d, lines, bf, lx + 18, ly + 108, BODY, 26)
    source_line(d, lx + 18, ly + lh - 28, "Reuters")

    # ---- four smaller cards, 2 x 2 ----
    cw, ch, gap = 482, 200, 20
    gx, gy = 20, 400
    card(d, gx, gy, cw, ch, "PAKISTAN  •  SECURITY", (107, 74, 31),
         "Eight killed as mine siege ends",
         "Siege at Reko Diq mine ended Saturday night: eight hostages "
         "dead, 950 rescued.",
         "CNN", lambda x, y, s, c: shield(d, x, y, s, c))
    card(d, gx + cw + gap, gy, cw, ch, "SPORT  •  CHESS", (31, 122, 58),
         "Gukesh must win Game 10",
         "Game 10 today at 15:00 CET in Geneva; Gukesh has White, "
         "Sindarov leads 5.5–3.5.",
         "Chess.com", lambda x, y, s, c: pawn(d, x, y, s, c))
    card(d, gx, gy + ch + gap, cw, ch, "INDIA  •  SECURITY", (31, 74, 138),
         "Modi closes police chiefs' meet",
         "DGPs' conference ends today in Tirupati; Modi visits the "
         "Madurai temple at 4:45 pm.",
         "Press Information Bureau", lambda x, y, s, c: star(d, x, y, s, c))
    card(d, gx + cw + gap, gy + ch + gap, cw, ch,
         "BANGLADESH  •  POLITICS", (122, 42, 107),
         "EC meets Jamaat alliance today",
         "Election Commission meets the Jamaat-led 11-party alliance "
         "ahead of union polls.",
         "TBS News", lambda x, y, s, c: columns(d, x, y, s, c))

    # ---- wide card: SpiceJet ----
    wx, wy, ww, wh = 20, 832, 984, 124
    d.rounded_rectangle([wx, wy, wx + ww, wy + wh], radius=8,
                        fill=CARD, outline=BORDER, width=1)
    tag_chip(d, wx + 16, wy + 14, "ECONOMY  •  AVIATION", (176, 106, 0))
    source_line(d, wx + ww - 232, wy + 18, "Reuters")
    hf2 = SANS_B(27)
    d.text((wx + 16, wy + 48), "SpiceJet stays grounded", font=hf2, fill=INK)
    bf2 = SANS(18)
    wbody = ("No scheduled flights from 5 to 10 December amid a cash crunch; "
             "a UK court backs lessors claiming over $114m. Services resume "
             "11 December.")
    draw_lines(d, wrap(d, wbody, bf2, ww - 32)[:2], bf2, wx + 16, wy + 82,
               BODY, 23)

    # ---- footer ----
    foot = ("Drawn summary of reports published 6 December 2026  •  "
            "Sources: Reuters, CNN, Chess.com, PIB, TBS News")
    ff = SANS(15)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 968), foot,
           font=ff, fill=FAINT)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    img.save(dst, "PNG", optimize=True)
    size = os.path.getsize(dst)
    if size > 1048576:
        raise SystemExit("entry.png is over the 1 MiB limit")
    print("wrote", dst, size, "bytes")


if __name__ == "__main__":
    main()
