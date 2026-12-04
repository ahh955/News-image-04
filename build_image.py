#!/usr/bin/env python3
"""News-image-04 v4 generator: v3 text layout + real illustration panels.

Composes entry.png (1024x1024) from the cropped illustration panels in
panels/ and the 35 verified stories in ../makefun-news04/NEWS.md.
Written from scratch; no earlier generator was read.
Deterministic: same inputs -> byte-identical output.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PANELS = os.path.join(BASE, "panels")

W, H = 1024, 1024
MX = 16                      # side margin
CW = W - 2 * MX              # content width = 992

PAPER = (246, 239, 221)
INK = (26, 26, 26)
DARKRED = (122, 31, 31)
RED = (163, 35, 35)
NAVY = (31, 42, 68)
GREY = (107, 107, 107)
LIGHTGREY = (150, 150, 150)
GREEN = (46, 125, 50)
BLUE = (21, 101, 192)
PURPLE = (106, 27, 154)
OCEAN = (184, 210, 230)
LAND = (220, 207, 169)
LANDLINE = (180, 164, 120)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(SANS_B, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def cover(panel, tw, th):
    """Center-crop the panel to the target aspect, then resize."""
    iw, ih = panel.size
    ta = tw / th
    ia = iw / ih
    if ia > ta:  # too wide: crop sides
        nw = int(ih * ta)
        x0 = (iw - nw) // 2
        box = (x0, 0, x0 + nw, ih)
    else:        # too tall: crop top/bottom
        nh = int(iw / ta)
        y0 = (ih - nh) // 2
        box = (0, y0, iw, y0 + nh)
    return panel.crop(box).resize((tw, th), Image.LANCZOS)


def number_circle(d, cx, cy, num, r=10):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline="white", width=2)
    f = font(SANS_B, 12 if len(str(num)) == 1 else 10)
    tw = d.textlength(str(num), font=f)
    d.text((cx - tw / 2, cy - 7 if len(str(num)) == 1 else cy - 6),
           str(num), fill="white", font=f)


def badge(d, x_right, y, label, color, size=8):
    """Status pill, right-aligned at x_right, top y. Returns its left x."""
    f = font(SANS_B, size)
    tw = d.textlength(label, font=f)
    w = int(tw) + 12
    h = 13
    d.rounded_rectangle([x_right - w, y, x_right, y + h], radius=6,
                        fill=color)
    d.text((x_right - w + 6, y + 2), label, fill="white", font=f)
    return x_right - w


def fit_source(d, src, label, max_w):
    """Largest source font size (7, 6.5, 6) for which source + badge fit."""
    for size in (7, 6.5, 6):
        f = font(SANS, size)
        bf = font(SANS_B, 7)
        need = (d.textlength(src, font=f)
                + d.textlength(label, font=bf) + 12 + 6)
        if need <= max_w:
            return size
    return 6


# ---------------------------------------------------------------- data
# Sources/badges per v3 (verified live); stories 16-35 carry none.
LEADS = [
    dict(num=1, panel="l1-bitcoin.png",
         head="BITCOIN CRASHES 14% TO TWO-YEAR LOW",
         body="Bitcoin plunges below $50,800 \u2014 its lowest since "
              "August 2024 \u2014 as the NSA, CISA and the White House "
              "warn AI threatens today's cryptography.",
         stat="\u221214% \u00b7 $2.64BN LIQUIDATED \u00b7 FEAR 6",
         src="REUTERS \u00b7 BLOOMBERG \u00b7 COINDESK",
         badge=("CONFIRMED", GREEN)),
    dict(num=2, panel="l2-nobel.png",
         head="NOBEL CHAIR OUSTED IN 125-YEAR FIRST",
         body="Norway's Labour Party refuses Nobel chair J\u00f8rgen "
              "Watne Frydnes a second term \u2014 the first time ever. "
              "Prize to Navi Pillay; ceremony 10 Dec.",
         stat="125 YRS \u00b7 FIRST TIME \u00b7 TRUMP: \u2018HIGHLY POLITICAL\u2019",
         src="CNN \u00b7 REUTERS \u00b7 NRK",
         badge=("CONFIRMED", GREEN)),
    dict(num=3, panel="l3-elnino.png",
         head="STRONGEST EL NI\u00d1O ON RECORD",
         body="WMO: the 2026\u201327 El Ni\u00f1o is the strongest since "
              "1950, peaking in Dec\u2013Jan. Pacific seas +3.6\u00b0C "
              "above normal.",
         stat="+3.6\u00b0C \u00b7 SINCE 1950 \u00b7 NOV 1ST ABOVE +2\u00b0C",
         src="WMO",
         badge=("OFFICIAL", BLUE)),
]

FEATURES = [
    dict(num=4, panel="04-pardons.png", head="TRUMP'S 63 PARDONS",
         summ="63 pardons, his biggest single-day clemency act.",
         src="AP \u00b7 AL JAZEERA", badge=("CONFIRMED", GREEN)),
    dict(num=5, panel="05-huang.png", head="HUANG GRILLED",
         summ="Nvidia chief admits his AI chips are smuggled into China.",
         src="REUTERS \u00b7 WSJ", badge=("CONFIRMED", GREEN)),
    dict(num=6, panel="06-kim.png", head="KIM HOME FROM CHINA",
         summ="Armoured train home after a first China visit in 15 years.",
         src="KCNA \u00b7 REUTERS", badge=("CONFIRMED", GREEN)),
    dict(num=7, panel="07-gaza.png", head="GAZA FORCE IN 60 DAYS",
         summ="500 stabilization troops to Rafah in 60 days.",
         src="REUTERS \u00b7 MILITARY TIMES", badge=("CONFIRMED", GREEN)),
    dict(num=8, panel="08-nepal.png", head="NEPAL TOLL 5,366",
         summ="Worst since the 2015 quake; 3,915 missing declared dead.",
         src="AFP \u00b7 CNN", badge=("CONFIRMED", GREEN)),
    dict(num=9, panel="09-corum.png", head="QUAKE SHAKES ANKARA",
         summ="5.5 quake in \u00c7orum, felt in Ankara; no casualties.",
         src="REUTERS \u00b7 AFAD", badge=("CONFIRMED", GREEN)),
    dict(num=10, panel="10-chess.png", head="CHESS: SINDAROV 5\u20133",
         summ="Holds Gukesh to a draw in Game 8, leads 5\u20133 in Geneva.",
         src="CHESS.COM \u00b7 FIDE", badge=("CONFIRMED", GREEN)),
    dict(num=11, panel="11-barnes.png", head="BARNES SINKS UNITED",
         summ="Newcastle 2\u20131 Man Utd; Barnes scores twice.",
         src="NUFC \u00b7 OPTA", badge=("CONFIRMED", GREEN)),
    dict(num=12, panel="12-barca.png", head="BAR\u00c7A SIX CLEAR",
         summ="Barcelona 2\u20131 Atl\u00e9tico stay six points clear.",
         src="FC BARCELONA \u00b7 FOTMOB", badge=("CONFIRMED", GREEN)),
    dict(num=13, panel="13-india.png", head="INDIA PASSES WOMEN'S BILL",
         summ="Women's reservation amendment passes 177\u201365.",
         src="HINDU BUSINESSLINE \u00b7 LAWBEAT", badge=("CONFIRMED", GREEN)),
    dict(num=14, panel="14-eisenkot.png", head="EISENKOT BACK ON TRACK",
         summ="Bid to form Israel's next government revives.",
         src="REUTERS \u00b7 HINDU BUSINESSLINE", badge=("CONFIRMED", GREEN)),
    dict(num=15, panel="15-kyiv.png", head="KYIV MALL HIT",
         summ="Russian missile hits Kyiv mall roof, killing four.",
         src="AP \u00b7 BBC", badge=("CONFIRMED", GREEN)),
]

# Region briefs: stories 16-35 minus the 12 illustrated features.
BRIEFS = [
    ("AMERICAS", [
        (23, "FORT HOOD APPEAL \u2014 Asks the Supreme Court to halt his "
             "firing-squad execution."),
        (24, "TRANS BAN BLOCKED \u2014 Washington judge blocks a ban on "
             "trans girls in sports."),
        (33, "CUBANS SALVAGE SUNKEN SHIP \u2014 Cubans salvage goods from "
             "a sunken cargo ship."),
        (34, "NBA CUP TIPS OFF \u2014 NBA Cup quarter-finals tip off "
             "across 4\u20135 December."),
    ]),
    ("EUROPE", [
        (16, "RUBIO WARNS \u2014 Ukraine war could spread; Russia not "
             "serious about peace."),
        (26, "LE PEN\u2013MELONI PACT \u2014 Le Pen: she and Meloni share a "
             "\u201ccommon vision\u201d."),
        (27, "GERMANY SUMMONS ENVOY \u2014 Summons Russia's envoy; more "
             "missiles for Ukraine."),
        (28, "FRANCE PROBES ADVISER \u2014 Probe into an ex-Assad adviser "
             "from Lebanon."),
        (29, "GREECE PLANS SHELTER \u2014 Plans a 1,000-person underground "
             "shelter in Athens."),
        (32, "EU TIGHTENS VISA RULES \u2014 EU ministers tighten visa rules "
             "for Russians."),
    ]),
    ("MIDDLE EAST & AFRICA", [
        (17, "UAE QUITS SUDAN QUAD \u2014 UAE quits; seeks $2.8bn for "
             "hunger in the Horn."),
        (25, "GAZA RAINS FLOOD TENTS \u2014 Torrential rain floods "
             "displacement tents in Gaza."),
    ]),
    ("ASIA-PACIFIC", [
        (18, "NARANG ELECTED IOA CHIEF \u2014 Elected Indian Olympic "
             "Association president."),
        (19, "BOXERS TAKE SILVER \u2014 Four Indian women take silver at "
             "the World Boxing Cup."),
        (20, "FLIPKART NAMES NEW CEO \u2014 Names Rohit Bhagat executive "
             "chair and CEO."),
        (21, "RBI DECIDES RATES \u2014 India's central bank decides rates "
             "today."),
        (22, "ODISHA LIQUOR DEATHS \u2014 Spurious liquor kills 10\u201315; "
             "inquiry ordered."),
        (30, "TALIBAN DENY REMOVAL \u2014 Deny removing Afghan women's "
             "names from health papers."),
        (31, "HASINA DELAYS RETURN \u2014 Delays her return to Bangladesh "
             "to 31 December."),
    ]),
    ("GLOBAL", [
        (35, "BILLIONAIRES PASS 3,000 \u2014 Pass 3,000, worth nearly "
             "$20 trillion."),
    ]),
]

NUMBERS = [
    ("\u221214%", "BITCOIN, 2-YEAR LOW"),
    ("+3.6\u00b0C", "EL NI\u00d1O PEAK"),
    ("5,366", "NEPAL FLOOD TOLL"),
    ("63", "TRUMP PARDONS"),
    ("177\u201365", "INDIA WOMEN'S BILL VOTE"),
]

EXCLUSIONS = ("LEFT OUT \u2014 NOT 4 DECEMBER: Warren Buffett dies, 96 "
              "(2 DEC) \u00b7 Kharkiv bus station strike kills six (2 DEC) "
              "\u00b7 Pope Leo condemns West Bank church attacks (2 DEC) "
              "\u00b7 Brazil economy contracts, first since 2021 (2 DEC) "
              "\u00b7 Euro zone inflation eases to 3.7% (1 DEC)")

# Map: (lon, lat, nudge dx, nudge dy) in px, key label
MAP_DOTS = [
    (10.7, 59.9, 16, 0, "1. Oslo \u2014 Nobel"),
    (30.5, 50.5, 20, -4, "2. Kyiv \u2014 mall"),
    (34.3, 31.3, -2, 14, "3. Rafah \u2014 ISF"),
    (34.8, 40.5, 22, 4, "4. \u00c7orum \u2014 quake"),
    (84.0, 28.0, 12, 0, "5. Nepal \u2014 flood"),
    (116.4, 39.9, 0, 0, "6. Beijing \u2014 Kim\u2013Xi"),
    (6.1, 46.2, -4, 12, "7. Geneva \u2014 chess"),
    (-77.0, 38.9, -14, -6, "8. Washington \u2014 Trump"),
    (-74.0, 40.7, 14, 6, "9. New York \u2014 Bitcoin"),
    (-1.6, 55.0, -20, 2, "10. Newcastle \u2014 football"),
    (2.17, 41.4, -12, 16, "11. Barcelona \u2014 football"),
    (77.2, 28.6, -4, 8, "12. New Delhi \u2014 India bills"),
]

# Rough continent outlines (lon, lat), schematic, not exact geography.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
     (-60, 47), (-75, 40), (-80, 32), (-85, 30), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 48), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-60, 10), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-75, -40), (-72, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (0, 46), (5, 53), (8, 57), (18, 56), (21, 55),
     (28, 59), (30, 60), (25, 65), (20, 70), (12, 68), (5, 60), (-5, 50),
     (-2, 48), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (9, -5), (9, 4), (-8, 4), (-13, 8),
     (-17, 12)],
    [(30, 60), (40, 68), (60, 70), (80, 72), (100, 76), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (160, 55), (150, 50),
     (140, 45), (135, 40), (130, 35), (127, 38), (122, 32), (120, 25),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 15), (75, 10), (70, 20), (65, 25), (60, 25), (55, 26),
     (50, 28), (45, 30), (40, 35), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (118, -35), (125, -32), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (150, -25),
     (146, -20), (142, -15), (140, -12), (135, -12), (130, -13),
     (125, -15), (120, -20), (115, -21)],
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 4

    # ---- masthead
    f = font(SERIF_B, 46)
    t = "THE WORLD TODAY"
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=INK, font=f)
    y += 54
    d.line([MX, y, W - MX, y], fill=INK, width=2)
    d.line([MX, y + 3, W - MX, y + 3], fill=INK, width=1)
    y += 8

    # ---- date
    f = font(SERIF_B, 26)
    t = "FRIDAY, 4 DECEMBER 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=DARKRED, font=f)
    y += 34

    # ---- ticker
    d.rectangle([MX, y, W - MX, y + 20], fill=DARKRED)
    f = font(SANS_B, 11)
    t = ("35 STORIES \u00b7 5 REGIONS \u00b7 BITCOIN \u221214% \u00b7 "
         "NOBEL FIRST IN 125 YRS \u00b7 EL NI\u00d1O +3.6\u00b0C")
    d.text(((W - d.textlength(t, font=f)) / 2, y + 4), t, fill="white",
           font=f)
    y += 24

    # ---- FRIDAY IN NUMBERS strip: label cell + 5 number cells
    d.rectangle([MX, y, W - MX, y + 38], fill=NAVY)
    label_w = 120
    cell = (CW - label_w) / 5
    f1 = font(SANS_B, 13)
    d.text((MX + 8, y + 4), "FRIDAY", fill=RED, font=f1)
    d.text((MX + 8, y + 19), "IN NUMBERS", fill="white", font=f1)
    d.line([MX + label_w, y + 5, MX + label_w, y + 33],
           fill=(90, 100, 130), width=1)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MX + label_w + cell * i
        f1 = font(SANS_B, 21)
        tw = d.textlength(num, font=f1)
        d.text((cx + (cell - tw) / 2, y + 2), num, fill="white", font=f1)
        f2 = font(SANS_B, 8)
        tw = d.textlength(lab, font=f2)
        d.text((cx + (cell - tw) / 2, y + 25), lab, fill=(200, 205, 220),
               font=f2)
        if i:
            d.line([cx, y + 5, cx, y + 33], fill=(90, 100, 130), width=1)
    y += 42

    # ---- section header
    f = font(SERIF_B, 15)
    t = "THE WORLD, IN PICTURES"
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=INK, font=f)
    y += 20

    # ---- leads: horizontal cards, square image left, text right
    lead_w = (CW - 2 * 8) // 3
    lead_img = 150
    lead_h = 150
    for i, L in enumerate(LEADS):
        x = MX + i * (lead_w + 8)
        panel = Image.open(os.path.join(PANELS, L["panel"])).convert("RGB")
        img.paste(panel.resize((lead_img, lead_img), Image.LANCZOS),
                  (x, y))
        d.rectangle([x, y, x + lead_img, y + lead_img],
                    outline=(120, 110, 90), width=1)
        number_circle(d, x + 12, y + 12, L["num"])
        tx = x + lead_img + 8
        tw = lead_w - lead_img - 8
        ty = y + 2
        f = font(SERIF_B, 13)
        for line in wrap(d, L["head"], f, tw):
            d.text((tx, ty), line, fill=DARKRED, font=f)
            ty += 16
        ty += 2
        f = font(SERIF, 9)
        for line in wrap(d, L["body"], f, tw):
            d.text((tx, ty), line, fill=INK, font=f)
            ty += 11
        ty += 2
        # stat: largest size that fits on one line, else wrap at 8pt
        stat_done = False
        for ssize in (8, 7.5, 7):
            fs = font(SANS_B, ssize)
            if d.textlength(L["stat"], font=fs) <= tw:
                d.text((tx, ty), L["stat"], fill=RED, font=fs)
                ty += 11
                stat_done = True
                break
        if not stat_done:
            f = font(SANS_B, 8)
            for line in wrap(d, L["stat"], f, tw)[:2]:
                d.text((tx, ty), line, fill=RED, font=f)
                ty += 11
        f = font(SANS, 7)
        d.text((tx, ty), L["src"], fill=GREY, font=f)
        ty += 13
        bl, bc = L["badge"]
        badge(d, x + lead_w, ty, bl, bc)
    y += lead_h + 8

    # ---- features: 2 rows x 6 cols, image on top
    fw = (CW - 5 * 7) // 6
    fh_img = 88
    for row in range(2):
        for col in range(6):
            F = FEATURES[row * 6 + col]
            x = MX + col * (fw + 7)
            panel = Image.open(os.path.join(PANELS, F["panel"])).convert("RGB")
            img.paste(cover(panel, fw, fh_img), (x, y))
            d.rectangle([x, y, x + fw, y + fh_img],
                        outline=(120, 110, 90), width=1)
            number_circle(d, x + 11, y + 11, F["num"], r=9)
            ty = y + fh_img + 4
            f = font(SERIF_B, 11)
            for line in wrap(d, F["head"], f, fw)[:2]:
                d.text((x, ty), line, fill=DARKRED, font=f)
                ty += 13
            f = font(SERIF, 8)
            for line in wrap(d, F["summ"], f, fw)[:2]:
                d.text((x, ty), line, fill=INK, font=f)
                ty += 10
            bl, bc = F["badge"]
            ssize = fit_source(d, F["src"], bl, fw)
            f = font(SANS, ssize)
            d.text((x, ty + 1), F["src"], fill=GREY, font=f)
            badge(d, x + fw, ty, bl, bc, size=7)
        y += fh_img + 56
        if row == 0:
            y += 8

    # ---- briefs header
    f = font(SERIF_B, 13)
    t = "AND ALSO \u2014 STORIES 16\u201335"
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=INK, font=f)
    y += 17

    # ---- region briefs, two columns
    col_w = (CW - 8) // 2
    col_x = [MX, MX + col_w + 8]
    # left: AMERICAS + EUROPE ; right: ME&A + ASIA-PACIFIC + GLOBAL
    groups_left = BRIEFS[0:2]
    groups_right = BRIEFS[2:5]
    nba_thumb = Image.open(os.path.join(PANELS, "34-nba.png")).convert("RGB")
    nba_thumb = nba_thumb.resize((44, 44), Image.LANCZOS)
    brief_bottom = y
    for gi, groups in enumerate((groups_left, groups_right)):
        cx = col_x[gi]
        cy = y
        for name, items in groups:
            count = len(items)
            d.rectangle([cx, cy, cx + col_w, cy + 15], fill=DARKRED)
            f = font(SANS_B, 9)
            d.text((cx + 5, cy + 3), f"{name} \u00b7 {count} MORE",
                   fill="white", font=f)
            cy += 17
            for num, text in items:
                f = font(SERIF, 9)
                if num == 34:
                    img.paste(nba_thumb, (cx, cy))
                    d.rectangle([cx, cy, cx + 44, cy + 44],
                                outline=(120, 110, 90), width=1)
                    lines = wrap(d, f"{num}. {text}", f, col_w - 50)
                    ly = cy + 1
                    for line in lines[:3]:
                        d.text((cx + 50, ly), line, fill=INK, font=f)
                        ly += 11
                    # TODAY badge at the right of the first line
                    badge(d, cx + col_w, cy + 1, "TODAY", PURPLE)
                    cy += 48
                else:
                    lines = wrap(d, f"{num}. {text}", f, col_w)
                    for line in lines[:1]:
                        d.text((cx, cy), line, fill=INK, font=f)
                    cy += 11
            cy += 3
        brief_bottom = max(brief_bottom, cy)
    y = brief_bottom + 2

    # ---- map
    f = font(SERIF_B, 13)
    t = "WHERE IT HAPPENED"
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=INK, font=f)
    y += 16
    map_x0, map_y0 = MX, y
    map_w, map_h = 624, 68
    map_x1, map_y1 = map_x0 + map_w, map_y0 + map_h
    d.rectangle([map_x0, map_y0, map_x1, map_y1], fill=OCEAN,
                outline=(120, 110, 90), width=1)

    def proj(lon, lat):
        return (map_x0 + (lon + 170) / 360 * map_w,
                map_y0 + (75 - lat) / 130 * map_h)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    # El Nino arrow in the Pacific (bottom-left of the map)
    ax0, ay = map_x0 + 18, map_y1 - 12
    d.line([ax0, ay, ax0 + 52, ay], fill=RED, width=3)
    d.polygon([(ax0 + 52, ay - 4), (ax0 + 60, ay), (ax0 + 52, ay + 4)],
              fill=RED)
    f = font(SANS_B, 8)
    d.text((ax0, ay - 12), "EL NI\u00d1O", fill=RED, font=f)
    # dots
    fnum = font(SANS_B, 8)
    for lon, lat, dx, dy, _label in MAP_DOTS:
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, cx, cy], fill=(90, 90, 90), width=1)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline="white", width=1)
        num = _label.split(".")[0]
        tw = d.textlength(num, font=fnum)
        d.text((cx - tw / 2, cy - 5), num, fill="white", font=fnum)
    # map key, three columns right of the map
    kx = map_x1 + 12
    f = font(SANS_B, 9)
    d.text((kx, map_y0), "MAP KEY", fill=DARKRED, font=f)
    f = font(SERIF, 8)
    for i, (_lon, _lat, _dx, _dy, label) in enumerate(MAP_DOTS):
        col = i // 4
        row = i % 4
        d.text((kx + col * 118, map_y0 + 14 + row * 11), label, fill=INK,
               font=f)
    y = map_y1 + 6

    # ---- date-check footer
    d.rectangle([MX, y, W - MX, y + 62], fill=DARKRED)
    f = font(SANS_B, 11)
    t = "DATE CHECK \u2014 FRIDAY 4 DECEMBER 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, y + 4), t, fill="white",
           font=f)
    f = font(SERIF, 9)
    t = ("All 35 stories are from today's news cycle, 3\u20134 December "
         "2026. Nothing here is older than 3 December 2026.")
    d.text(((W - d.textlength(t, font=f)) / 2, y + 20), t, fill="white",
           font=f)
    f = font(SERIF, 8)
    for i, line in enumerate(wrap(d, EXCLUSIONS, f, CW - 24)):
        d.text(((W - d.textlength(line, font=f)) / 2, y + 33 + i * 10),
               line, fill=(235, 220, 200), font=f)
    y += 66

    # ---- legend / disclosure line
    f = font(SANS, 8)
    t = ("Scenes are editorial illustrations, not photographs. \u00b7 "
         "CONFIRMED 2+ outlets \u00b7 OFFICIAL source/agency \u00b7 TODAY "
         "scheduled event \u2014 sources named only where verified")
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=GREY, font=f)
    y += 12

    assert y <= H, f"layout overflow: used {y}px > {H}"
    return img, y


def main():
    # story-number audit: 1-35 exactly once
    used = [L["num"] for L in LEADS]
    used += [F["num"] for F in FEATURES]
    for _name, items in BRIEFS:
        used += [n for n, _t in items]
    assert sorted(used) == list(range(1, 36)), f"story audit failed: {sorted(used)}"
    img, used_h = build()
    out = os.path.join(BASE, "entry.png")
    img.save(out)
    data = open(out, "rb").read()
    print(f"entry.png {len(data)} bytes  "
          f"md5 {hashlib.md5(data).hexdigest()}  used height {used_h}/1024")


if __name__ == "__main__":
    main()
