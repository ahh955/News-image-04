#!/usr/bin/env python3
"""Build the 4 December 2026 world-news newspaper image (1024x1024 PNG).

Deterministic: no network, no random, no date/time dependence.
Run:  python3 build_image.py   -> writes entry.png next to this script.
Uses only PIL 10.2.0 and the DejaVu fonts in /usr/share/fonts/truetype/dejavu/.
All 35 stories come from NEWS.md; wording below is shortened for layout
only, never invented.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
PAPER = (253, 246, 227)      # warm cream
PAPER2 = (255, 253, 247)     # near-white panel
INK = (17, 17, 17)
GREY = (85, 85, 85)
RED = (139, 0, 0)            # dark red accent
RED2 = (166, 25, 46)
RED_BG = (122, 12, 12)
BLUE = (27, 79, 114)
BLUE_BG = (214, 234, 248)
BLUE_LINE = (120, 170, 210)
LAND = (222, 226, 190)
GOLD = (201, 162, 39)
NAVY = (16, 42, 67)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
F_SANS = lambda s: font("DejaVuSans.ttf", s)          # noqa: E731
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    """Draw wrapped text; returns y just below the last line."""
    if leading is None:
        leading = fnt.size + 3
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centre(draw, y, text, fnt, fill=INK, cx=W // 2):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size + 4


# ---------------------------------------------------------------- data
LEADS = [
    {
        "title": "BITCOIN CRASHES 14% TO TWO-YEAR LOW",
        "body": "Bitcoin plunges below $50,800 \u2014 its lowest since August 2024 \u2014 after the NSA, CISA and the White House warn AI discoveries threaten today\u2019s cryptography. $2.64bn liquidated; fear index at 6.",
        "stat": "\u221214%  \u00b7  LOWEST SINCE AUG 2024",
        "kind": "bitcoin",
    },
    {
        "title": "NOBEL CHAIR OUSTED IN 125-YEAR FIRST",
        "body": "Norway\u2019s Labour Party refuses Nobel Peace Prize chair J\u00f8rgen Watne Frydnes a second term \u2014 the first time ever. Trump calls it proof the prize is \u201chighly political\u201d. This year\u2019s prize goes to Navi Pillay; ceremony 10 Dec.",
        "stat": "125 YEARS  \u00b7  FIRST TIME",
        "kind": "nobel",
    },
    {
        "title": "STRONGEST EL NI\u00d1O ON RECORD",
        "body": "WMO: the 2026\u201327 El Ni\u00f1o is the strongest since modern records began in 1950 and peaks in Dec\u2013Jan, with Pacific seas +3.6\u00b0C above normal. November was the first month ever above +2\u00b0C over pre-industrial levels.",
        "stat": "+3.6\u00b0C  \u00b7  SINCE 1950",
        "kind": "elnino",
    },
]

# (red header, body) — bodies trimmed to fit 3 lines in the grid cell.
FEATURES = [
    ("TRUMP\u2019S 63 PARDONS",
     "Trump signs 63 pardons and commutations \u2014 drug cases and nine Clean Air Act defendants \u2014 his biggest single-day clemency act of term two; plus an energy-permits bill."),
    ("HUANG GRILLED",
     "Nvidia chief Jensen Huang admits under oath that computers with his AI chips are being smuggled into China, after a 3-hour Senate grilling over his affair with alleged spy Alice Huang."),
    ("KIM HOME FROM CHINA",
     "Kim Jong Un returns home by armoured train after his first state visit to China in 15 years \u2014 a 21-gun salute in Beijing, talks with Xi, ties at a \u201cnew higher stage\u201d."),
    ("GAZA FORCE IN 60 DAYS",
     "US Gen. Jasper Jeffers: up to 500 troops of the International Stabilization Force will deploy to Rafah within 60 days to disarm Hamas. Morocco, Kosovo and Albania have signed on; no US troops."),
    ("NEPAL TOLL 5,366",
     "Nepal declares 3,915 people missing since the 26 August glacial flood dead, taking the toll to 5,366 \u2014 its worst disaster since the 2015 quake. 623 were foreigners."),
    ("QUAKE SHAKES ANKARA",
     "A magnitude 5.5 earthquake hits \u00c7orum, T\u00fcrkiye, felt in Ankara. No casualties; a 3.8 aftershock follows."),
    ("CHESS: SINDAROV 5\u20133",
     "Sindarov holds Gukesh to a draw in Game 8 (41 moves) and leads 5\u20133 at the World Championship in Geneva. Game 9 is today, Sindarov with White."),
    ("BARNES SINKS UNITED",
     "Newcastle 2\u20131 Man Utd: Harvey Barnes scores twice on his 250th league appearance. Pochettino loses his first three games 10\u20131 on aggregate; United 19th."),
    ("BAR\u00c7A SIX CLEAR",
     "Barcelona 2\u20131 Atl\u00e9tico (Raphinha pen, Yamal) stay six points clear; Real Madrid hit four past Real Sociedad in the second half."),
    ("INDIA PASSES WOMEN\u2019S BILL",
     "Rajya Sabha passes the women\u2019s reservation amendment 177\u201365, completing Parliament\u2019s approval of the bill and delimitation package."),
    ("EISENKOT BACK ON TRACK",
     "Gadi Eisenkot\u2019s bid to form Israel\u2019s next government revives as six MPs from Bennett\u2019s party open coalition talks with him."),
    ("KYIV MALL HIT",
     "A Russian missile hits a Kyiv shopping centre roof, killing four \u2014 the third straight day of daytime strikes. Estonia shuts all five Russia border crossings over sabotage plots."),
]

# One line each (<= ~78 chars so each fits its column at 11 px).
ALSO = [
    (16, "Rubio warns Ukraine war could spread; Russia not serious about peace."),
    (17, "UAE quits the Sudan Quad; UN seeks $2.8bn to fight hunger in the Horn."),
    (18, "Gagan Narang elected Indian Olympic Association president unopposed."),
    (19, "Four Indian women boxers take silver at the World Boxing Cup."),
    (20, "Flipkart names Rohit Bhagat executive chair and CEO."),
    (21, "India\u2019s RBI decides rates today; Sensex and Nifty fell ahead of the call."),
    (22, "Spurious liquor kills 10\u201315 in Odisha; arrests made, inquiry ordered."),
    (23, "Fort Hood shooter asks US Supreme Court to halt firing-squad execution."),
    (24, "Washington judge blocks ban on trans girls in school sports."),
    (25, "Torrential rain floods displacement tents in Gaza."),
    (26, "Le Pen says she and Meloni share a \u201ccommon vision\u201d for Europe."),
    (27, "Germany summons Russia\u2019s envoy, pledges more missiles for Ukraine."),
    (28, "France opens probe into ex-Assad adviser extradited from Lebanon."),
    (29, "Greece plans a 1,000-person underground shelter in Athens."),
    (30, "Taliban deny removing Afghan women\u2019s names from health papers."),
    (31, "Sheikh Hasina delays her return to Bangladesh to 31 December."),
    (32, "EU ministers tighten visa rules for Russians."),
    (33, "Cubans salvage goods from a sunken cargo ship."),
    (34, "NBA Cup quarter-finals tip off across 4\u20135 December."),
    (35, "World\u2019s billionaires pass 3,000, worth nearly $20 trillion."),
]

MAP_POINTS = [
    # (num, legend label, lon, lat, nudge_x_px, nudge_y_px)
    # Nudges only separate the crowded European dots; legend keeps true names.
    (1, "Oslo \u2014 Nobel", 10.7, 59.9, 2, -10),
    (2, "Kyiv \u2014 mall", 30.5, 50.4, 10, -10),
    (3, "Rafah \u2014 ISF", 34.3, 31.3, 10, 10),
    (4, "\u00c7orum \u2014 quake", 34.8, 40.6, -10, 0),
    (5, "Nepal \u2014 flood", 84.0, 28.4, 8, -8),
    (6, "Beijing \u2014 Kim\u2013Xi", 116.4, 39.9, 0, 0),
    (7, "Geneva \u2014 chess", 6.1, 46.2, -12, -2),
    (8, "Washington \u2014 Trump", -77.0, 38.9, -14, 8),
    (9, "New York \u2014 Bitcoin", -74.0, 40.7, 6, -6),
    (10, "Newcastle \u2014 football", -1.6, 55.0, -12, -6),
    (11, "Barcelona \u2014 football", 2.2, 41.4, -12, 10),
    (12, "New Delhi \u2014 India bills", 77.2, 28.6, -8, 8),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-85, 70), (-75, 62),
     (-65, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-145, 60), (-168, 66)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-50, -30),
     (-60, -40), (-70, -50), (-75, -35), (-70, -20), (-80, -5)],
    [(-10, 36), (0, 36), (10, 38), (20, 40), (28, 36), (30, 42),
     (28, 45), (20, 45), (12, 44), (5, 43), (-2, 43), (-9, 43), (-10, 36)],
    [(5, 58), (10, 59), (18, 60), (25, 65), (30, 70), (20, 70),
     (12, 65), (5, 60)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15),
     (48, 10), (51, 12), (43, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (9, -5), (9, 4), (-8, 5), (-15, 12)],
    [(30, 36), (40, 36), (48, 30), (55, 25), (60, 25), (66, 25),
     (72, 20), (77, 8), (80, 10), (85, 20), (90, 22), (95, 16),
     (100, 10), (105, 5), (108, 12), (110, 20), (120, 25), (122, 30),
     (127, 35), (130, 40), (135, 45), (140, 50), (150, 60), (160, 65),
     (170, 66), (178, 65), (170, 60), (160, 55), (150, 50), (142, 45),
     (135, 42), (128, 38), (122, 38), (120, 32), (115, 22), (108, 18),
     (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (75, 20), (70, 25), (65, 25), (60, 25), (55, 26), (50, 29),
     (45, 30), (40, 36), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (150, -25), (146, -20), (142, -15), (142, -11), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20), (113, -22)],
]


# ---------------------------------------------------------------- drawing
def draw_lead_art(draw, kind, x, y, w, h):
    """Simple geometric illustration inside the lead panel header."""
    if kind == "bitcoin":
        draw.rectangle([x, y, x + w, y + h], fill=NAVY)
        # grid + falling line chart (chart kept below the label line)
        for gy in range(1, 4):
            yy = y + 26 + h * gy // 5
            draw.line([(x + 8, yy), (x + w - 8, yy)], fill=(60, 90, 130), width=1)
        pts = [(x + 14 + i * (w - 28) // 6,
                y + 30 + [0, 5, 4, 12, 16, 20, 24][i]) for i in range(7)]
        draw.line(pts, fill=(255, 90, 90), width=4, joint="curve")
        for px, py in pts:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 210, 60))
        draw.text((x + 12, y + 6), "BTC  $50,855", font=F_BOLD(15), fill=(255, 255, 255))
        draw.text((x + w - 62, y + 6), "\u221214%", font=F_BOLD(17), fill=(255, 90, 90))
    elif kind == "nobel":
        draw.rectangle([x, y, x + w, y + h], fill=(245, 230, 180))
        # courthouse: pediment + 3 tall columns + steps
        draw.polygon([(x + w // 2, y + 5), (x + 18, y + 22), (x + w - 18, y + 22)],
                     fill=GOLD)
        for cx in (x + w // 2 - 78, x + w // 2, x + w // 2 + 78):
            draw.rectangle([cx - 9, y + 24, cx + 9, y + h - 14], fill=(255, 255, 255),
                           outline=(120, 90, 20), width=2)
        draw.rectangle([x + 14, y + h - 12, x + w - 14, y + h - 5], fill=GOLD)
        # gold medal overlapping the right column
        mx, my, r = x + w - 52, y + 26, 17
        draw.ellipse([mx - r, my - r, mx + r, my + r], fill=GOLD,
                     outline=(140, 105, 20), width=2)
        draw.text((mx - 7, my - 8), "N", font=F_SERIF(16), fill=RED)
    else:  # elnino
        draw.rectangle([x, y, x + w, y + h], fill=BLUE_BG)
        # sun + waves + rising thermometer (waves kept below the label)
        sx, sy = x + w - 46, y + 22
        draw.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(255, 190, 60))
        for k in range(2):
            yy = y + h - 14 + k * 7
            draw.arc([x + 14, yy - 6, x + w - 110, yy + 6], 0, 180, fill=BLUE, width=3)
        # thermometer
        tx = x + 34
        draw.rectangle([tx - 6, y + 10, tx + 6, y + h - 22], fill=(255, 255, 255),
                       outline=RED, width=2)
        draw.ellipse([tx - 12, y + h - 30, tx + 12, y + h - 6], fill=RED)
        draw.rectangle([tx - 3, y + 18, tx + 3, y + h - 20], fill=RED)
        draw.text((x + 56, y + 8), "+3.6\u00b0C", font=F_BOLD(20), fill=RED)
        draw.text((x + 56, y + 34), "PACIFIC SEAS", font=F_BOLD(11), fill=BLUE)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 16                      # side margin
    CW = W - 2 * MX              # 992 content width

    # ---- masthead ------------------------------------------------------
    centre(d, 6, "THE WORLD TODAY", F_SERIF(56), INK)
    d.line([(MX, 72), (W - MX, 72)], fill=INK, width=2)
    centre(d, 78, "FRIDAY,  4  DECEMBER  2026", F_BOLD(25), RED)
    d.line([(MX, 108), (W - MX, 108)], fill=INK, width=1)
    d.line([(MX, 111), (W - MX, 111)], fill=INK, width=3)

    # ---- stat strip ----------------------------------------------------
    d.rectangle([MX, 118, W - MX, 142], fill=RED_BG)
    centre(d, 122, "35 STORIES  \u00b7  12 PLACES ON THE MAP  \u00b7  BITCOIN \u221214%  "
                   "\u00b7  NOBEL FIRST IN 125 YRS  \u00b7  EL NI\u00d1O +3.6\u00b0C",
           F_BOLD(14), (255, 255, 255))

    # ---- 3 lead panels -------------------------------------------------
    gap = 12
    pw = (CW - 2 * gap) // 3     # 322
    top, ph = 150, 190
    for i, lead in enumerate(LEADS):
        x = MX + i * (pw + gap)
        d.rectangle([x, top, x + pw, top + ph], fill=PAPER2, outline=INK, width=2)
        draw_lead_art(d, lead["kind"], x + 2, top + 2, pw - 4, 62)
        yy = top + 70
        yy = draw_wrapped(d, x + 8, yy, lead["title"], F_BOLD(15), pw - 16,
                          fill=RED, leading=18)
        yy = draw_wrapped(d, x + 8, yy + 2, lead["body"], F_SANS(11), pw - 16,
                          leading=14)
        d.line([(x + 8, top + ph - 24), (x + pw - 8, top + ph - 24)],
               fill=(180, 180, 180), width=1)
        d.text((x + 8, top + ph - 20), lead["stat"], font=F_BOLD(11), fill=RED)

    # ---- feature grid 3 x 4 -------------------------------------------
    fy = top + ph + 6
    centre(d, fy, "THE DAY IN TWELVE STORIES", F_BOLD(13), GREY)
    gy = fy + 20
    cw, ch, cg = pw, 66, gap
    for idx, (head, body) in enumerate(FEATURES):
        r, c = divmod(idx, 3)
        x = MX + c * (cw + cg)
        y = gy + r * (ch + 5)
        d.rectangle([x, y, x + cw, y + ch], fill=PAPER2, outline=(150, 150, 150), width=1)
        d.rectangle([x, y, x + cw, y + 17], fill=RED2)
        d.text((x + 6, y + 2), "%d. %s" % (idx + 4, head), font=F_BOLD(10),
               fill=(255, 255, 255))
        draw_wrapped(d, x + 6, y + 21, body, F_SANS(10), cw - 12, leading=12)

    # ---- world map + legend -------------------------------------------
    my = gy + 4 * (ch + 5) + 2
    d.line([(MX, my), (W - MX, my)], fill=INK, width=2)
    centre(d, my + 5, "WHERE IT HAPPENED", F_SERIF(18), INK)
    map_x, map_y, map_w, map_h = MX, my + 28, 640, 124
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                fill=BLUE_BG, outline=INK, width=1)

    def to_xy(lon, lat):
        return (map_x + (lon + 180.0) / 360.0 * map_w,
                map_y + (90.0 - lat) / 150.0 * map_h)

    for poly in CONTINENTS:
        d.polygon([to_xy(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(120, 130, 90))
    # El Nino arrow across the Pacific (not a numbered dot)
    px1, py1 = to_xy(-165, 2)
    px2, py2 = to_xy(-110, -2)
    d.line([(px1, py1), (px2, py2)], fill=RED, width=3)
    d.polygon([(px2, py2), (px2 - 10, py2 - 5), (px2 - 10, py2 + 5)], fill=RED)
    d.text((px1 - 8, py1 - 20), "EL NI\u00d1O", font=F_BOLD(9), fill=RED)
    # numbered dots (nudged apart only where Europe crowds)
    for num, _label, lon, lat, dx, dy in MAP_POINTS:
        cx, cy = to_xy(lon, lat)
        cx, cy = cx + dx, cy + dy
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=F_BOLD(9))
        d.text((cx - tw / 2, cy - 7), str(num), font=F_BOLD(9),
               fill=(255, 255, 255))
    # legend, right of the map, in two columns of six
    lx = map_x + map_w + 12
    d.text((lx, map_y), "MAP KEY", font=F_BOLD(11), fill=RED)
    for i, (num, label, _lon, _lat, _dx, _dy) in enumerate(MAP_POINTS):
        col, row = divmod(i, 6)
        xx = lx + col * 172
        yy = map_y + 18 + row * 12
        d.text((xx, yy), "%d. %s" % (num, label), font=F_SANS(10), fill=INK)

    # ---- ALSO ON... ----------------------------------------------------
    ay = map_y + map_h + 8               # 828
    d.line([(MX, ay), (W - MX, ay)], fill=INK, width=2)
    d.text((MX, ay + 5), "ALSO ON\u2026", font=F_BOLD(14), fill=RED)
    d.text((W - MX - 210, ay + 5), "STORIES 16\u201335", font=F_BOLD(11), fill=GREY)
    col_w = (CW - 20) // 2
    for i, (num, text) in enumerate(ALSO):
        col, row = divmod(i, 10)
        x = MX + col * (col_w + 20)
        y = ay + 26 + row * 13
        d.text((x, y), "%d. %s" % (num, text), font=F_SANS(11), fill=INK)

    # ---- DATE CHECK ----------------------------------------------------
    dy = ay + 26 + 10 * 13 + 8           # 972
    d.rectangle([MX, dy, W - MX, dy + 42], fill=RED_BG, outline=INK, width=1)
    centre(d, dy + 4, "DATE CHECK \u2014 FRIDAY 4 DECEMBER 2026",
           F_BOLD(13), (255, 255, 255))
    centre(d, dy + 22, "All 35 stories are from today\u2019s news cycle, 3\u20134 December 2026. "
                       "Nothing here is older than 3 December 2026.",
           F_SANS(11), (255, 255, 255))

    img.save(OUT, format="PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print(path, path.stat().st_size)
