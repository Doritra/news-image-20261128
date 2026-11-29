"""Render the 28 November 2026 world-news front page to entry.png.

One 1024x1024 image holding 40 stories reported on Saturday
28 November 2026, grouped by region and field, with the three
biggest stories leading the page. Every glyph is drawn
programmatically with Pillow from the story lists below, so no
lettering can come out garbled.

The render is deterministic: a fixed palette, fixed fonts, no
clock, no randomness, no network. Running it twice writes
identical bytes.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 248, 241)
INK = (13, 16, 22)
BODY = (34, 37, 44)
MUTED = (92, 96, 104)
RULE = (196, 188, 168)
NAVY = (16, 32, 56)
RED = (168, 32, 36)
TEAL = (14, 102, 96)
GOLD = (176, 124, 22)
LEAD_BG = (232, 226, 208)
GOLD_TEXT = (214, 186, 120)

SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

ITEM_SIZE = 19
ITEM_STEP = 23


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    """Greedy word wrap measured with the real font; returns lines."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) > width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


LEADS = [
    ("AFGHAN SCHOOL BLAST KILLS 7",
     "An explosives depot beside a middle school in Asadabad, "
     "Kunar, blew up on Saturday morning, killing seven students "
     "and wounding more than 90. Officials blame negligence."),
    ("MYANMAR STRIKE HITS WEDDING",
     "A military airstrike hit a wedding gathering at Moe Bye in "
     "Shan State, killing at least 21 people, five of them "
     "children, and wounding over 40, witnesses say."),
    ("RECORD DRONE BATTLE OVERNIGHT",
     "Russia says it downed 1,246 Ukrainian drones overnight, "
     "over 400 bound for Moscow, a claim not verified. Ukraine "
     "says it downed 141 of 162 Russian drones; nine died."),
]

# (column, heading, colour, items) - left column first, then right.
SECTIONS = [
    ("L", "EUROPE & UKRAINE", RED, [
        "Zelensky slams Trump's 'friend' remark on Putin",
        "Germany passes record \u20ac556bn budget for 2027",
        "Spain holds final polls before Sunday vote",
        "S&P cuts France outlook to negative, keeps A+",
        "EU Parliament backs \u20ac25bn foreign aid boost",
        "Clashes in Tirana as crowds demand Rama quit",
        "Putin unveils new nuclear submarine",
    ]),
    ("L", "ASIA-PACIFIC", TEAL, [
        "Taiwan votes locally as China flies 33 jets",
        "Taipei mayor re-elected in tight race",
        "Victoria landslide ends 12 years of Labor",
        "Pakistan leaders hail first astronaut in space",
        "Bangladesh deploys border guards in 7 districts",
        "Taiwan lifts growth forecast to 13.28% on AI",
    ]),
    ("L", "AMERICAS", NAVY, [
        "United Fidelity seized in biggest bank failure",
        "Wall Street posts best week in over a year",
        "Black Friday online sales hit $13.1 billion",
        "Two jets clip wings at Washington airport",
        "Postponed Macy's parade gets Saturday do-over",
    ]),
    ("R", "MIDDLE EAST", GOLD, [
        "Gaza strike kills two MSF clinic staff",
        "Saudi air defences down Houthi missile",
        "US disables another ship breaching Iran blockade",
        "Iran digs nuclear site as inspections blocked",
        "Netanyahu offers Eisenkot first turn as PM",
        "Lebanon seeks deal to keep UN peacekeepers",
    ]),
    ("R", "AFRICA", RED, [
        "Kenya cult leader guilty over 123 more deaths",
        "13 Niger guard soldiers killed in attack",
        "Mali jihadists blockade town of Tonka",
        "Senegal PM asks president to dissolve assembly",
    ]),
    ("R", "TECHNOLOGY & CYBER", TEAL, [
        "UK welfare department confirms cyberattack",
        "US Treasury shuts crime portals after breach",
        "OpenAI countersues Apple over trade secrets",
    ]),
    ("R", "SCIENCE & HEALTH", GOLD, [
        "Mariana Trench team finds deep-sea blast clues",
        "Ebola cases pass 12,000 in DR Congo",
        "UN warns hunger worsening in 16 hotspots",
    ]),
    ("R", "SPORT", RED, [
        "Palmeiras beat Estudiantes, win Libertadores",
        "Italy beat Czechia 2-1, reach Davis Cup final",
        "Malinin sets skating world record, 114.81 pts",
    ]),
]

NUMBERS = [
    ("1,246", "drones Russia claims downed"),
    ("\u20ac556bn", "German budget for 2027"),
    ("$13.1bn", "Black Friday online sales"),
    ("12,000", "Ebola cases in DR Congo"),
    ("114.81", "Malinin's record score"),
]


def draw_section(draw, x, y, width, title, colour, items):
    """One headed block of one-line stories; returns the y below it."""
    draw.rectangle([x, y, x + width, y + 28], fill=colour)
    draw.text((x + 10, y + 5), title, font=load(SANS_B, 18),
              fill=(255, 255, 255))
    y += 34
    bullet = load(SANS_B, ITEM_SIZE)
    text_font = load(SANS, ITEM_SIZE)
    for item in items:
        if draw.textlength(item, font=text_font) > width - 26:
            raise SystemExit("item too wide for its column: %r" % item)
        draw.text((x + 4, y), "\u2022", font=bullet, fill=colour)
        draw.text((x + 22, y), item, font=text_font, fill=INK)
        y += ITEM_STEP
    return y + 4


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead: nameplate, the day in full, story count, date block.
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    draw.text((36, 14), "THE WORLD IN ONE DAY", font=load(SANS_B, 21),
              fill=GOLD_TEXT)
    draw.text((36, 40), "Saturday 28 November 2026", font=load(SERIF_B, 46),
              fill=(255, 255, 255))
    draw.text((36, 94), "40 stories  \u00b7  every region  \u00b7  one page",
              font=load(SANS, 16), fill=(196, 208, 224))
    draw.text((812, 48), "28 NOV", font=load(SERIF_B, 34),
              fill=(255, 255, 255))
    draw.text((812, 86), "2026", font=load(SANS_B, 18), fill=GOLD_TEXT)

    # Lead band: three leads, the first one set larger and in red.
    y = 130
    draw.rectangle([24, y, W - 24, y + 160], fill=LEAD_BG)
    col_w, gap = 312, 12
    for i, (head, body) in enumerate(LEADS):
        x = 40 + i * (col_w + gap)
        head_size = 23 if i == 0 else 20
        # Never let a headline run into the next column: shrink it
        # until it fits its own column, then draw it.
        while (draw.textlength(head, font=load(SANS_B, head_size)) > col_w - 6
               and head_size > 14):
            head_size -= 1
        draw.text((x, y + 12), head, font=load(SANS_B, head_size),
                  fill=RED if i == 0 else INK)
        body_size = 16 if i == 0 else 15
        body_step = 21 if i == 0 else 20
        lines = wrap(draw, body, load(SANS, body_size), col_w - 6)
        by = y + 46
        for line in lines[:5]:
            draw.text((x, by), line, font=load(SANS, body_size), fill=BODY)
            by += body_step
    y += 172

    # Two-column sections, left and right tracked separately.
    cursors = {"L": y, "R": y}
    widths = {"L": 484, "R": 476}
    xs = {"L": 24, "R": 524}
    for side, title, colour, items in SECTIONS:
        cursors[side] = draw_section(draw, xs[side], cursors[side],
                                     widths[side], title, colour, items)

    # The day in numbers.
    ny = max(cursors.values()) + 2
    draw.rectangle([24, ny, W - 24, ny + 58], outline=RULE, width=2)
    draw.text((40, ny + 4), "THE DAY IN NUMBERS", font=load(SANS_B, 13),
              fill=NAVY)
    nx = 40
    for value, label in NUMBERS:
        draw.text((nx, ny + 20), value, font=load(SERIF_B, 20), fill=RED)
        draw.text((nx, ny + 43), label, font=load(SANS, 9), fill=MUTED)
        nx += 192

    draw.text((24, H - 18),
              "Sources: AP, Reuters, AFP, Al Jazeera, The Guardian and "
              "national reports of 28 Nov 2026.",
              font=load(SANS, 11), fill=MUTED)

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, format="PNG", optimize=True)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
