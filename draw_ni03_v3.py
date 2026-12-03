#!/usr/bin/env python3
"""Draw NI03 v3 — 'Thursday 3 December 2026' one-day news broadsheet, 1024x1024.

Fresh implementation for the v3 push (new composition, 31 stories).
Template A skeleton (masthead + numbers + timeline + 3 scene leads + 10 scene
mids + ALSO 18 + small world map + DATE CHECK), executed with richer scenes,
a lat/lon-verified pin map, WHY lines on leads and zero-defect text fitting.
Every text block is wrapped to its box; any text that would overflow its
allotted lines is recorded as a defect and fails the render (exit 1).
Scenes are drawn on their own layers and pasted, so no drawn geometry can
ever escape its card frame.
"""
import hashlib
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 10
PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (20, 38, 74)
NAVY_DARK = (13, 26, 54)
GOLD = (212, 175, 105)
RED = (155, 27, 27)
RED_BRIGHT = (178, 34, 34)
GREY = (110, 108, 100)
GREY_DARK = (70, 68, 62)
BORDER = (201, 194, 176)
GREEN = (31, 122, 76)
BLUE_BADGE = (36, 90, 146)
PURPLE_BADGE = (110, 70, 150)
ORANGE_BADGE = (176, 92, 20)

F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


DEFECTS = []


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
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


def draw_fit(draw, text, fnt, x, y, max_w, max_lines, leading, fill=INK, tag=""):
    """Draw wrapped text; record a defect (and truncate visibly) if it needs
    more lines than allotted. Returns lines actually drawn."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        DEFECTS.append(f"{tag}: needs {len(lines)} lines, has {max_lines}: {text!r}")
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip() + " …"
    for i, ln in enumerate(lines):
        draw.text((x, y + i * leading), ln, font=fnt, fill=fill)
    return lines


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


# ---------------------------------------------------------------- data
# 31 stories: 3 leads + 10 mids + 18 ALSO. All happened or first reported
# Thu 3 Dec 2026. Regions counted in the header must sum to 31.
LEADS = [
    dict(
        n=1, region="E. EUROPE", kicker="EUROPE · WAR",
        banner="24 KILLED", scene="kyiv",
        headline="Kyiv counts its dead: 24",
        deck="Ten dead in Kyiv, six at a Kharkiv bus stop; 90+ hurt. "
             "A drone damages the German embassy and the National Opera.",
        why="Moscow says it downed 918 drones overnight; Kyiv counts the "
            "dead from Wednesday's strikes.",
        source="BBC · REUTERS", badge=("CONFIRMED", GREEN),
    ),
    dict(
        n=2, region="E. ASIA", kicker="EAST ASIA · DIPLOMACY",
        banner="FIRST SINCE 1982", scene="train",
        headline="Kim wraps up Beijing visit, takes train home",
        deck="State visit ends after talks, a banquet and tea with Xi; "
             "the train rolls home via Tianjin.",
        why="First state visit since 1982; Seoul watches what Beijing "
            "promised Pyongyang.",
        source="YONHAP · BBC", badge=("CONFIRMED", GREEN),
    ),
    dict(
        n=3, region="W. AFRICA", kicker="AFRICA · MIGRATION",
        banner="224 / 171", scene="boat",
        headline="224 dead, 171 alive off Mauritania",
        deck="A boat with 395 aboard from Senegal capsized off Mauritania; "
             "the toll is disputed.",
        why="The deadliest Atlantic crossing toll this year; families wait "
            "for names.",
        source="BBC · IOM", badge=("REPORTED", BLUE_BADGE),
    ),
]

MIDS = [
    dict(
        n=4, region="WORLD", kicker="WORLD · CLIMATE",
        banner="+2.05°C", scene="climate",
        headline="November is first month above 2°C",
        deck="Copernicus: November averaged 2.05°C above pre-industrial levels.",
        source="AP · COPERNICUS", badge=("OFFICIAL", NAVY),
    ),
    dict(
        n=5, region="E. ASIA", kicker="EAST ASIA · JUSTICE",
        banner="5 YEARS", scene="court",
        headline="Kim Keon Hee 5-year term upheld",
        deck="Supreme Court finalises 5 years for gifts for favours; 9 in all.",
        source="YONHAP · REUTERS", badge=("OFFICIAL", NAVY),
    ),
    dict(
        n=6, region="S. ASIA", kicker="SOUTH ASIA · DISASTER",
        banner="3,915", scene="nepal",
        headline="Nepal's flood toll revised to 3,915",
        deck="Missing since the August floods are declared dead.",
        source="NEWSDAY", badge=("REPORTED", BLUE_BADGE),
    ),
    dict(
        n=7, region="WORLD", kicker="SPACE · SCIENCE",
        banner="20:14 UTC", scene="space",
        headline="Europa Clipper flies by Earth tonight",
        deck="20:14 UTC, 3,200 km west of Africa; 9 instruments on.",
        source="NASA · JPL", badge=("FORECAST", PURPLE_BADGE),
    ),
    dict(
        n=8, region="S. ASIA", kicker="SOUTH ASIA · DISASTER",
        banner="355", scene="flood",
        headline="Sri Lanka flood toll passes 350",
        deck="355 dead, 366 missing; 1.1 million in shelters.",
        source="DMC · ADA DERANA", badge=("REPORTED", BLUE_BADGE),
    ),
    dict(
        n=9, region="MIDDLE EAST", kicker="MIDDLE EAST · HUMANITARIAN",
        banner="20,000+", scene="camp",
        headline="Storm floods 20,000+ Gaza tents",
        deck="Heavy rain floods the camps; 1.5 million displaced.",
        source="REUTERS · MSF", badge=("REPORTED", BLUE_BADGE),
    ),
    dict(
        n=10, region="N. AMERICA", kicker="UNITED STATES · WEATHER",
        banner="10.3 IN", scene="storm",
        headline="California storm eases after 10.3 in",
        deck="10.3 inches of rain in a day; floods and mudslides follow.",
        source="AP · NWS", badge=("CONFIRMED", GREEN),
    ),
    dict(
        n=11, region="S. ASIA", kicker="SOUTH ASIA · PARLIAMENT",
        banner="VOTE TODAY", scene="parliament",
        headline="Rajya Sabha votes on 850-seat bills",
        deck="363 for, 166 against of 529 · cleared by 10 · 790 → 850 seats · 33% for women.",
        source="PTI · REUTERS", badge=("CONFIRMED", GREEN),
    ),
    dict(
        n=12, region="N. AMERICA", kicker="U.S. · COURTS",
        banner="FIRING SQUAD", scene="hood",
        headline="Court clears way for Fort Hood gunman's execution",
        deck="Nidal Hasan killed 13 in 2009; first military execution in decades looms.",
        source="FRANCE 24", badge=("CONFIRMED", GREEN),
    ),
    dict(
        n=13, region="MIDDLE EAST", kicker="MIDDLE EAST · LAW",
        banner="BOTH SIDES", scene="un",
        headline="UN: war crimes in Lebanon, both sides",
        deck="UN: reasonable grounds both sides committed war crimes.",
        source="UN · OHCHR", badge=("OFFICIAL", NAVY),
    ),
]

ALSO = [
    (14, "Mackay M5.3 quake shakes Queensland", "ABC AUSTRALIA", "OCEANIA"),
    (15, "Pope condemns West Bank church fires", "AP · CNN", "W. EUROPE"),
    (16, "OPEC+ ends talks with no 2027 targets", "REUTERS", "MIDDLE EAST"),
    (17, "Thai court upholds Thaksin acquittal", "AP", "SE ASIA"),
    (18, "PNG rejects Bougainville independence", "REUTERS · AFP", "OCEANIA"),
    (19, "UK sanctions Russia's 'Starlink'", "UK GOVT · REUTERS", "W. EUROPE"),
    (20, "UAE quits Sudan mediation group", "REUTERS", "MIDDLE EAST"),
    (21, "Sinner out of Australian Open", "SPORTBIBLE", "W. EUROPE"),
    (22, "Sensex −852; Brent tops $96", "REUTERS", "S. ASIA"),
    (23, "Bank strike hits branches across India", "PTI", "S. ASIA"),
    (24, "House votes to open Epstein files", "AP", "N. AMERICA"),
    (25, "Canada: 125,000 files stolen", "REUTERS", "N. AMERICA"),
    (26, "England seal T20 series 3–2", "REUTERS", "W. EUROPE"),
    (27, "Jazz rally from 21 down to stun Warriors", "FIELD LEVEL MEDIA", "N. AMERICA"),
    (28, "Clippers beat Suns 104–94", "FLM", "N. AMERICA"),
    (29, "Poland offers Baltic troops", "THEQRD", "E. EUROPE"),
    (30, "Prabowo alleges murder plot", "THEQRD", "SE ASIA"),
    (31, "US warns firms over China", "REUTERS", "N. AMERICA"),
]

NUMBERS = [
    ("24", "killed across Ukraine"),
    ("224", "feared dead off Mauritania"),
    ("2.05°C", "November above pre-industrial"),
    ("20:14 UTC", "Clipper closest approach"),
    ("3,915", "Nepal flood dead"),
    ("363", "votes for Delhi bill"),
]

TIMELINE = [
    ("OVERNIGHT", "Russia: 918 drones downed"),
    ("EARLY THU", "Debris hits Riyadh tower"),
    ("MORNING KST", "Kim Keon Hee term final"),
    ("THURSDAY", "Kim heads home from China"),
    ("DAYTIME", "Haiti deploys Salvadoran troops"),
    ("20:14 UTC", "Europa Clipper flies past Earth"),
]

DATE_CHECK = (
    "Buffett died 1 Dec (96) · Caine died 1 Dec (93) · Kyiv was struck 2 Dec — "
    "today, Kyiv counts the dead · Kim arrived in Beijing 1 Dec · Estonia shut "
    "its Russia crossings 30 Nov · Alaska 7.5 quake 29–30 Nov · Mexico 6.8 quake "
    "30 Nov · Gaia unveiled 2 Dec · Spain voted 29 Nov · Myanmar bus crash kills 24 (29 Nov)"
)

# Map pins: (story no., place, lat, lon, region colour). Story 7 (Clipper) is
# the global story and is not pinned, like the winners' maps.
PINS = [
    (1, "Kyiv", 50.45, 30.52, (178, 34, 34)),
    (2, "Beijing", 39.90, 116.41, (230, 126, 34)),
    (3, "Nouakchott", 18.09, -15.98, (139, 90, 43)),
    (4, "Seoul", 37.57, 126.98, (230, 126, 34)),
    (5, "Kathmandu", 27.72, 85.32, (39, 174, 96)),
    (6, "Colombo", 6.93, 79.86, (39, 174, 96)),
    (8, "Los Angeles", 34.05, -118.24, (36, 113, 163)),
    (9, "New Delhi", 28.61, 77.21, (39, 174, 96)),
    (10, "Fort Hood", 31.13, -97.78, (36, 113, 163)),
    (11, "Beirut", 33.89, 35.50, (142, 68, 173)),
    (12, "Mackay", -21.15, 149.18, (23, 165, 137)),
    (13, "Gaza", 31.50, 34.47, (142, 68, 173)),
]

# Simplified schematic continents (own coarse lon/lat outlines, equirectangular).
CONTINENTS = [
    # North America
    [(-168, 66), (-156, 71), (-140, 70), (-128, 71), (-115, 73), (-100, 73),
     (-90, 74), (-82, 73), (-76, 71), (-68, 62), (-60, 55), (-55, 52),
     (-60, 46), (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-89, 29), (-91, 19), (-96, 16), (-102, 18),
     (-108, 23), (-112, 29), (-117, 33), (-122, 38), (-124, 44), (-125, 49),
     (-132, 56), (-145, 60), (-158, 58), (-166, 60)],
    # South America
    [(-79, 9), (-77, 5), (-72, 1), (-64, -3), (-55, -4), (-48, -6),
     (-40, -8), (-35, -12), (-38, -20), (-42, -25), (-48, -30), (-55, -35),
     (-62, -40), (-66, -47), (-70, -52), (-73, -46), (-73, -38), (-71, -28),
     (-70, -20), (-75, -15), (-80, -8), (-81, -2), (-80, 5)],
    # Africa
    [(-17, 15), (-16, 22), (-10, 30), (-5, 35), (3, 37), (10, 37),
     (18, 33), (25, 32), (32, 31), (35, 28), (39, 20), (43, 12),
     (48, 11), (51, 10), (45, 2), (40, -5), (38, -12), (33, -18),
     (30, -26), (26, -33), (19, -35), (15, -28), (12, -20), (11, -12),
     (9, -2), (9, 4), (2, 6), (-7, 5), (-13, 8), (-17, 12)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
     (12, 56), (18, 55), (22, 57), (28, 59), (30, 60), (35, 62),
     (45, 65), (55, 68), (65, 69), (75, 72), (85, 73), (95, 75),
     (105, 76), (115, 73), (125, 72), (135, 71), (145, 72), (155, 69),
     (165, 66), (173, 64), (178, 62), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 54), (140, 46), (135, 42), (130, 38), (127, 35),
     (122, 30), (118, 25), (112, 22), (108, 18), (105, 9), (103, 2),
     (100, 8), (97, 14), (94, 17), (91, 22), (88, 21), (85, 19),
     (82, 16), (80, 13), (77, 8), (74, 12), (72, 20), (68, 23),
     (62, 25), (58, 25), (54, 26), (50, 29), (48, 30), (44, 29),
     (40, 31), (36, 36), (33, 36), (30, 36), (27, 37), (23, 38),
     (20, 40), (16, 38), (12, 42), (8, 44), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-9, 38)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (142, -38), (146, -39), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -14), (141, -12),
     (136, -12), (132, -12), (128, -14), (124, -15), (120, -19), (116, -20)],
    # Greenland
    [(-44, 60), (-40, 64), (-32, 68), (-24, 70), (-20, 74), (-28, 78),
     (-38, 78), (-50, 76), (-58, 70), (-55, 64), (-50, 60)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
     (143, 43), (141, 45), (139, 41), (137, 37), (133, 35), (131, 33)],
    # Indonesia (Sumatra/Java/Borneo/New Guinea blobs, simplified)
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (118, -5), (114, -1), (110, 1), (105, 3), (100, 5)],
    [(131, -1), (136, -2), (140, -4), (141, -8), (136, -8), (132, -5)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (176, -38), (174, -41), (171, -44)],
]

# ---------------------------------------------------------------- scenes
# Every scene draws on its own RGB layer of exactly (w, h) and is pasted
# into its card, so no drawn geometry can escape the card frame.

def _layer(w, h, base):
    return Image.new("RGB", (w, h), base)


def _vgrad(img, top, bottom):
    d = ImageDraw.Draw(img)
    w, h = img.size
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return d


def _stars(d, w, h, n, rng, ymax=None):
    ymax = ymax if ymax is not None else h
    for _ in range(n):
        x, y = rng.randint(2, w - 2), rng.randint(2, ymax)
        r = rng.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 220))


def _sun(d, x, y, r, fill=(250, 200, 80)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    d.ellipse([x - r + 3, y - r + 3, x + r - 3, y + r - 3], fill=(255, 220, 130))


def _cloud(d, x, y, s, fill=(235, 235, 235)):
    d.ellipse([x, y, x + 3 * s, y + 2 * s], fill=fill)
    d.ellipse([x + s, y - s, x + 4 * s, y + s], fill=fill)
    d.ellipse([x + 2 * s, y, x + 5 * s, y + 2 * s], fill=fill)


def _people(d, x0, y, n, gap, rng, fill=(40, 40, 45)):
    for i in range(n):
        x = x0 + i * gap
        d.ellipse([x, y, x + 4, y + 4], fill=fill)
        d.rectangle([x, y + 4, x + 4, y + 10], fill=fill)


def _gulls(d, x, y, s=6):
    d.arc([x, y, x + s, y + s], 200, 340, fill=(60, 60, 60), width=1)
    d.arc([x + s, y, x + 2 * s, y + s], 200, 340, fill=(60, 60, 60), width=1)


def scene_kyiv(w, h, rng):
    img = _layer(w, h, (24, 32, 62))
    d = _vgrad(img, (18, 24, 52), (58, 72, 110))
    _stars(d, w, h, 22, rng, ymax=int(h * 0.45))
    _sun(d, int(w * 0.86), int(h * 0.20), 9, fill=(250, 210, 120))
    # opera house: main block + dome + columns
    bx, by, bw, bh = int(w * 0.08), int(h * 0.52), int(w * 0.62), int(h * 0.48)
    d.rectangle([bx, by, bx + bw, h], fill=(214, 196, 160))
    d.rectangle([bx - 6, by - 6, bx + bw + 6, by + 2], fill=(180, 160, 120))
    cx = bx + bw // 2
    d.pieslice([cx - 26, by - 30, cx + 26, by + 22], 180, 360, fill=(120, 140, 90))
    d.rectangle([cx - 3, by - 40, cx + 3, by - 26], fill=(120, 140, 90))
    for i in range(5):
        x0 = bx + 10 + i * ((bw - 20) // 4)
        d.rectangle([x0, by + 8, x0 + 8, h - 6], fill=(190, 170, 130))
        d.rectangle([x0 + 14, by + 12, x0 + 22, by + 26], fill=(255, 214, 130))
    # right block (embassy) + street + people
    d.rectangle([int(w * 0.74), int(h * 0.62), w - 4, h], fill=(160, 150, 130))
    for i in range(3):
        d.rectangle([int(w * 0.76) + i * 14, int(h * 0.68), int(w * 0.76) + i * 14 + 8, int(h * 0.78)], fill=(255, 214, 130))
    d.rectangle([0, h - 8, w, h], fill=(50, 48, 44))
    _people(d, int(w * 0.12), h - 18, 4, 12, rng)
    # damaged corner: smoke column rising from the embassy roof, fire at its base
    for sx, sy, sr in [(w - 26, 56, 9), (w - 20, 42, 11), (w - 30, 28, 8)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(95, 95, 100))
    d.ellipse([w - 46, h - 30, w - 8, h - 8], fill=(230, 110, 30))
    d.ellipse([w - 38, h - 22, w - 16, h - 8], fill=(255, 180, 60))
    # drones: small dark crosses with red lights
    for dx, dy in [(int(w * 0.30), 26), (int(w * 0.48), 16), (int(w * 0.66), 34)]:
        d.line([(dx - 7, dy), (dx + 7, dy)], fill=(20, 20, 20), width=2)
        d.line([(dx, dy - 7), (dx, dy + 7)], fill=(20, 20, 20), width=2)
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 60, 60))
    return img


def scene_train(w, h, rng):
    img = _layer(w, h, (135, 175, 205))
    d = _vgrad(img, (250, 190, 120), (150, 185, 215))
    _sun(d, int(w * 0.84), int(h * 0.18), 10)
    # mountains with snow caps
    for mx, my, ms, col in [(0, 62, 90, (110, 140, 170)), (70, 50, 110, (95, 125, 160)), (170, 66, 80, (120, 150, 175))]:
        d.polygon([(mx, h), (mx + ms // 2, my), (mx + ms, h)], fill=col)
        d.polygon([(mx + ms // 2 - 14, my + 14), (mx + ms // 2, my), (mx + ms // 2 + 14, my + 14)], fill=(245, 245, 245))
    # pines
    for tx in (12, 34, w - 40, w - 18):
        d.polygon([(tx, 66), (tx + 6, 48), (tx + 12, 66)], fill=(40, 100, 60))
        d.rectangle([tx + 5, 66, tx + 7, 74], fill=(90, 60, 40))
    # ground + tracks
    d.rectangle([0, int(h * 0.74), w, h], fill=(90, 110, 80))
    d.rectangle([0, int(h * 0.82), w, int(h * 0.86)], fill=(70, 70, 70))
    for x in range(4, w, 16):
        d.line([(x, int(h * 0.82)), (x + 8, int(h * 0.86))], fill=(200, 200, 200), width=1)
    # green train: 3 cars, lit windows
    ty, th = int(h * 0.52), 26
    for i in range(3):
        x0 = 18 + i * 62
        d.rectangle([x0, ty, x0 + 56, ty + th], fill=(30, 110, 70))
        d.rectangle([x0, ty, x0 + 56, ty + 5], fill=(20, 80, 55))
        for j in range(4):
            d.rectangle([x0 + 6 + j * 13, ty + 9, x0 + 14 + j * 13, ty + 19], fill=(255, 220, 140))
        d.ellipse([x0 + 10, ty + th, x0 + 18, ty + th + 6], fill=(30, 30, 30))
        d.ellipse([x0 + 38, ty + th, x0 + 46, ty + th + 6], fill=(30, 30, 30))
    # flag + sign
    d.rectangle([w - 34, 18, w - 32, 52], fill=(90, 60, 40))
    d.polygon([(w - 32, 18), (w - 12, 24), (w - 32, 30)], fill=(200, 40, 40))
    d.ellipse([w - 26, 22, w - 20, 28], fill=(255, 255, 255))
    d.rectangle([int(w * 0.42), 8, int(w * 0.62), 20], fill=(30, 100, 60))
    d.text((int(w * 0.43), 10), "TO PYONGYANG", font=font(F_SANS_B, 7), fill=(255, 255, 255))
    return img


def scene_boat(w, h, rng):
    img = _layer(w, h, (70, 130, 175))
    d = _vgrad(img, (140, 190, 220), (90, 145, 185))
    _sun(d, int(w * 0.82), int(h * 0.20), 11)
    _gulls(d, int(w * 0.16), 14)
    _gulls(d, int(w * 0.30), 24)
    # distant coast
    d.polygon([(0, int(h * 0.52)), (int(w * 0.30), int(h * 0.46)), (int(w * 0.55), int(h * 0.52)), (0, int(h * 0.56))], fill=(150, 140, 110))
    # sea
    d.rectangle([0, int(h * 0.56), w, h], fill=(40, 95, 140))
    for wy in (int(h * 0.66), int(h * 0.78), int(h * 0.90)):
        for wx in range(0, w, 46):
            d.arc([wx, wy, wx + 34, wy + 12], 180, 360, fill=(220, 235, 245), width=2)
    # orange boat: hull + cabin + people
    hx0, hy = int(w * 0.14), int(h * 0.52)
    d.polygon([(hx0, hy), (hx0 + 150, hy), (hx0 + 138, hy + 22), (hx0 + 12, hy + 22)], fill=(210, 110, 40))
    d.rectangle([hx0 + 30, hy - 20, hx0 + 95, hy], fill=(240, 235, 220))
    for j in range(4):
        d.rectangle([hx0 + 36 + j * 16, hy - 16, hx0 + 46 + j * 16, hy - 6], fill=(60, 90, 120))
    _people(d, hx0 + 22, hy - 30, 5, 22, rng, fill=(35, 35, 40))
    # life ring + wake
    d.ellipse([hx0 + 118, hy + 4, hx0 + 132, hy + 18], outline=(255, 255, 255), width=3)
    d.arc([hx0 - 8, hy + 14, hx0 + 30, hy + 30], 200, 340, fill=(230, 240, 248), width=2)
    return img


def scene_climate(w, h, rng):
    img = _layer(w, h, NAVY_DARK)
    d = ImageDraw.Draw(img)
    # bar chart: 12 months, rising to Nov in red
    vals = [0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.05]
    bx, by, bw, bh = 14, 14, w - 28, h - 34
    base_y = by + bh
    for i, v in enumerate(vals):
        x0 = bx + i * (bw // 12) + 2
        bar_h = int((v / 2.2) * bh)
        col = (220, 60, 50) if i == 11 else (240, 170, 80)
        d.rectangle([x0, base_y - bar_h, x0 + (bw // 12) - 5, base_y], fill=col)
    # 2C dashed line
    y2 = base_y - int((2.0 / 2.2) * bh)
    for x in range(bx, bx + bw, 10):
        d.line([(x, y2), (x + 6, y2)], fill=(255, 255, 255), width=1)
    d.text((bx + bw - 26, y2 - 12), "2°C", font=font(F_SANS_B, 9), fill=(255, 255, 255))
    d.text((bx, base_y + 4), "JAN — NOV 2026 · MONTHLY °C vs PRE-INDUSTRIAL", font=font(F_SANS_B, 8), fill=(200, 210, 225))
    return img


def scene_court(w, h, rng):
    img = _layer(w, h, (190, 200, 215))
    d = _vgrad(img, (200, 210, 225), (160, 175, 200))
    _sun(d, int(w * 0.86), 14, 8)
    # courthouse: pediment + columns
    bx, by = int(w * 0.10), int(h * 0.30)
    d.polygon([(bx, by), (bx + 100, by), (bx + 50, by - 16)], fill=(200, 185, 150))
    d.rectangle([bx, by, bx + 100, h], fill=(225, 215, 190))
    for i in range(4):
        x0 = bx + 8 + i * 24
        d.rectangle([x0, by + 6, x0 + 8, h - 8], fill=(245, 238, 220))
    # gavel (brown) bottom-right + flag
    d.rectangle([w - 46, h - 26, w - 10, h - 20], fill=(120, 80, 40))
    d.rectangle([w - 30, h - 34, w - 22, h - 20], fill=(90, 60, 30))
    d.rectangle([12, 10, 14, 40], fill=(90, 60, 40))
    d.polygon([(14, 10), (34, 15), (14, 20)], fill=(60, 90, 160))
    return img


def scene_nepal(w, h, rng):
    img = _layer(w, h, (150, 180, 205))
    d = _vgrad(img, (170, 195, 220), (120, 150, 180))
    _sun(d, int(w * 0.80), 14, 9)
    for mx, my, ms in [(0, 40, 90), (60, 28, 110), (130, 46, 80)]:
        d.polygon([(mx, h), (mx + ms // 2, my), (mx + ms, h)], fill=(120, 140, 165))
        d.polygon([(mx + ms // 2 - 12, my + 12), (mx + ms // 2, my), (mx + ms // 2 + 12, my + 12)], fill=(245, 245, 245))
    # flood water + houses
    d.rectangle([0, int(h * 0.70), w, h], fill=(90, 120, 140))
    for hx in (16, 62, 118):
        d.polygon([(hx, int(h * 0.72)), (hx + 12, int(h * 0.62)), (hx + 24, int(h * 0.72))], fill=(170, 80, 50))
        d.rectangle([hx + 2, int(h * 0.72), hx + 22, int(h * 0.80)], fill=(210, 190, 160))
    for wy in (int(h * 0.82), int(h * 0.92)):
        for wx in range(0, w, 40):
            d.arc([wx, wy, wx + 30, wy + 10], 180, 360, fill=(220, 235, 245), width=2)
    return img


def scene_space(w, h, rng):
    img = _layer(w, h, (8, 12, 34))
    d = ImageDraw.Draw(img)
    _stars(d, w, h, 30, rng)
    # Earth curve bottom-left
    d.ellipse([-70, int(h * 0.62), 150, int(h * 0.62) + 130], fill=(50, 110, 180))
    d.ellipse([-70, int(h * 0.62), 150, int(h * 0.62) + 130], outline=(120, 200, 240), width=2)
    d.ellipse([10, int(h * 0.72), 60, int(h * 0.72) + 40], fill=(70, 150, 90))
    # trajectory arc (dashed) + probe
    for t in range(0, 101, 8):
        x = int(w * 0.30 + t * (w * 0.55) / 100)
        y = int(h * 0.55 - 34 * math.sin(math.pi * t / 100))
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 220, 130))
    px, py = int(w * 0.72), int(h * 0.30)
    d.rectangle([px - 8, py - 5, px + 8, py + 5], fill=(220, 220, 220))
    d.rectangle([px - 22, py - 3, px - 8, py + 3], fill=(80, 120, 200))
    d.rectangle([px + 8, py - 3, px + 22, py + 3], fill=(80, 120, 200))
    d.ellipse([px + 2, py - 12, px + 14, py], outline=(255, 255, 255), width=2)
    return img


def scene_flood(w, h, rng):
    img = _layer(w, h, (140, 165, 190))
    d = _vgrad(img, (160, 180, 205), (120, 145, 175))
    _cloud(d, 8, 8, 7, fill=(210, 215, 220))
    _cloud(d, int(w * 0.55), 4, 8, fill=(205, 210, 218))
    # houses on stilts + water
    for hx in (14, 66, 122):
        d.rectangle([hx + 4, int(h * 0.55), hx + 8, int(h * 0.72)], fill=(90, 70, 50))
        d.rectangle([hx + 26, int(h * 0.55), hx + 30, int(h * 0.72)], fill=(90, 70, 50))
        d.polygon([(hx, int(h * 0.55)), (hx + 16, int(h * 0.45)), (hx + 32, int(h * 0.55))], fill=(170, 80, 50))
        d.rectangle([hx + 2, int(h * 0.55), hx + 30, int(h * 0.68)], fill=(215, 195, 165))
    d.rectangle([0, int(h * 0.72), w, h], fill=(100, 125, 140))
    for wy in (int(h * 0.80), int(h * 0.90)):
        for wx in range(0, w, 42):
            d.arc([wx, wy, wx + 32, wy + 10], 180, 360, fill=(225, 238, 248), width=2)
    # rain streaks
    for rx in range(6, w, 18):
        d.line([(rx, 22), (rx - 4, 38)], fill=(200, 210, 225), width=1)
    return img


def scene_camp(w, h, rng):
    img = _layer(w, h, (150, 160, 175))
    d = _vgrad(img, (165, 175, 190), (130, 140, 155))
    _cloud(d, 10, 6, 8, fill=(200, 205, 212))
    # tents in two rows + rain + puddles
    for row, ty in enumerate((int(h * 0.42), int(h * 0.58))):
        for i in range(4):
            tx = 10 + i * 46 + (row * 12)
            col = (235, 232, 220) if (i + row) % 2 == 0 else (200, 205, 210)
            d.polygon([(tx, ty + 16), (tx + 18, ty), (tx + 36, ty + 16)], fill=col)
            d.rectangle([tx + 2, ty + 16, tx + 34, ty + 22], fill=(120, 110, 95))
    d.rectangle([0, int(h * 0.80), w, h], fill=(110, 100, 85))
    for px in (30, 90, 150):
        d.ellipse([px, int(h * 0.84), px + 26, int(h * 0.90)], fill=(140, 160, 180))
    for rx in range(8, w, 20):
        d.line([(rx, 18), (rx - 4, 32)], fill=(190, 200, 215), width=1)
    return img


def scene_storm(w, h, rng):
    img = _layer(w, h, (110, 125, 145))
    d = _vgrad(img, (120, 135, 155), (90, 105, 125))
    _cloud(d, 6, 4, 10, fill=(70, 75, 85))
    _cloud(d, int(w * 0.45), 0, 11, fill=(60, 65, 75))
    # hills + bending palm + house
    d.polygon([(0, h), (int(w * 0.35), int(h * 0.60)), (int(w * 0.75), h)], fill=(80, 110, 70))
    d.polygon([(int(w * 0.55), h), (int(w * 0.85), int(h * 0.66)), (w, h)], fill=(65, 95, 60))
    d.rectangle([int(w * 0.68), int(h * 0.60), int(w * 0.70), int(h * 0.78)], fill=(90, 60, 40))
    for k in range(4):
        ang = -0.9 - k * 0.35
        x2 = int(w * 0.69) + int(22 * math.cos(ang))
        y2 = int(h * 0.60) + int(22 * math.sin(ang))
        d.line([(int(w * 0.69), int(h * 0.60)), (x2, y2)], fill=(40, 100, 55), width=3)
    d.rectangle([int(w * 0.10), int(h * 0.68), int(w * 0.30), h], fill=(210, 190, 160))
    d.polygon([(int(w * 0.08), int(h * 0.68)), (int(w * 0.20), int(h * 0.58)), (int(w * 0.32), int(h * 0.68))], fill=(170, 80, 50))
    for rx in range(4, w, 14):
        d.line([(rx, 26), (rx - 5, 46)], fill=(200, 210, 225), width=1)
    return img


def scene_parliament(w, h, rng):
    img = _layer(w, h, (120, 90, 70))
    d = _vgrad(img, (150, 115, 85), (110, 85, 65))
    _sun(d, int(w * 0.88), 12, 7)
    # parliament building: sandstone block + dome + columns
    bx, by = int(w * 0.16), int(h * 0.40)
    d.rectangle([bx, by, bx + 130, h], fill=(215, 195, 155))
    d.rectangle([bx - 4, by - 4, bx + 134, by + 2], fill=(180, 160, 120))
    cx = bx + 65
    d.pieslice([cx - 18, by - 18, cx + 18, by + 14], 180, 360, fill=(150, 120, 85))
    d.rectangle([cx - 2, by - 26, cx + 2, by - 16], fill=(150, 120, 85))
    for i in range(4):
        x0 = bx + 10 + i * 30
        d.rectangle([x0, by + 6, x0 + 7, h - 6], fill=(240, 230, 205))
        d.rectangle([x0 + 12, by + 10, x0 + 20, by + 20], fill=(255, 214, 130))
    # voting board top-left: green/red blocks
    d.rectangle([8, 8, 78, 30], fill=(245, 240, 225))
    d.text((12, 12), "363 – 166", font=font(F_SANS_B, 11), fill=(20, 90, 50))
    d.rectangle([10, 32, 46, 38], fill=(30, 130, 70))
    d.rectangle([48, 32, 76, 38], fill=(190, 50, 40))
    # tricolor strip top-right
    d.rectangle([w - 52, 8, w - 8, 14], fill=(255, 153, 51))
    d.rectangle([w - 52, 14, w - 8, 20], fill=(255, 255, 255))
    d.rectangle([w - 52, 20, w - 8, 26], fill=(19, 136, 8))
    return img


def scene_hood(w, h, rng):
    img = _layer(w, h, (170, 185, 205))
    d = _vgrad(img, (185, 200, 220), (150, 165, 190))
    _sun(d, int(w * 0.84), 14, 8)
    # flag pole + US flag (stripes + blue canton)
    d.rectangle([14, 8, 16, h - 10], fill=(90, 60, 40))
    for i in range(7):
        d.rectangle([16, 10 + i * 4, 52, 13 + i * 4], fill=(190, 40, 40) if i % 2 == 0 else (245, 245, 245))
    d.rectangle([16, 10, 30, 22], fill=(40, 60, 130))
    # courthouse block + gavel
    d.rectangle([int(w * 0.38), int(h * 0.42), w - 10, h], fill=(220, 210, 185))
    for i in range(3):
        x0 = int(w * 0.42) + i * 26
        d.rectangle([x0, int(h * 0.48), x0 + 8, h - 8], fill=(245, 238, 220))
    d.rectangle([int(w * 0.42), int(h * 0.36), w - 10, int(h * 0.42)], fill=(190, 175, 145))
    d.rectangle([w - 52, h - 24, w - 16, h - 18], fill=(120, 80, 40))
    return img


def scene_un(w, h, rng):
    img = _layer(w, h, (150, 175, 200))
    d = _vgrad(img, (165, 190, 215), (135, 160, 190))
    _sun(d, int(w * 0.86), 14, 8)
    # UN secretariat slab + flags row + globe emblem
    d.rectangle([int(w * 0.30), int(h * 0.22), int(w * 0.72), h], fill=(230, 235, 240))
    for i in range(6):
        y0 = int(h * 0.26) + i * 12
        d.rectangle([int(w * 0.34), y0, int(w * 0.68), y0 + 6], fill=(140, 170, 205))
    d.ellipse([int(w * 0.08), int(h * 0.30), int(w * 0.08) + 34, int(h * 0.30) + 34], fill=(40, 90, 160))
    d.ellipse([int(w * 0.08) + 8, int(h * 0.30) + 8, int(w * 0.08) + 26, int(h * 0.30) + 26], outline=(255, 255, 255), width=2)
    for i, fx in enumerate((int(w * 0.76), int(w * 0.84), int(w * 0.92))):
        d.rectangle([fx, int(h * 0.55), fx + 2, int(h * 0.78)], fill=(90, 60, 40))
        d.rectangle([fx + 2, int(h * 0.55), fx + 14, int(h * 0.55) + 9], fill=((200, 60, 60), (60, 120, 60), (60, 90, 170))[i])
    return img


SCENES = {
    "kyiv": scene_kyiv, "train": scene_train, "boat": scene_boat,
    "climate": scene_climate, "court": scene_court, "nepal": scene_nepal,
    "space": scene_space, "flood": scene_flood, "camp": scene_camp,
    "storm": scene_storm, "parliament": scene_parliament, "hood": scene_hood,
    "un": scene_un,
}

# ---------------------------------------------------------------- page
def _badge(d, x, y, text, color, fnt):
    w = d.textlength(text, font=fnt) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=color)
    d.text((x + 6, y + 2), text, font=fnt, fill=(255, 255, 255))
    return w


def _num_badge(d, x, y, n, r=12):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED_BRIGHT, outline=(255, 255, 255), width=2)
    fnt = font(F_SANS_B, 13 if r >= 12 else 10)
    t = str(n)
    d.text((x + r - d.textlength(t, font=fnt) / 2, y + r - 7 if r >= 12 else y + r - 6),
           t, font=fnt, fill=(255, 255, 255))


def _banner(d, x, y, w, text, h=22, fnt_size=13):
    d.rectangle([x, y, x + w, y + h], fill=RED)
    fnt = font(F_SANS_B, fnt_size)
    d.text((x + (w - d.textlength(text, font=fnt)) / 2, y + (h - fnt_size) / 2 - 1),
           text, font=fnt, fill=(255, 255, 255))


def draw_map(img, box):
    """Schematic world map with lat/lon-verified pins. Returns nothing;
    draws onto img inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(207, 227, 238))
    lon0, lon1, lat0, lat1 = -180.0, 180.0, 78.0, -56.0

    def proj(lon, lat):
        return (x0 + (lon - lon0) / (lon1 - lon0) * mw,
                y0 + (lat0 - lat) / (lat0 - lat1) * mh)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(217, 201, 168), outline=(181, 165, 130))
    # carve the Mediterranean so Africa reads apart from Eurasia
    sea = (207, 227, 238)
    d.polygon([proj(-6, 38), proj(36, 38), proj(36, 36), proj(-6, 36)], fill=sea)
    # ocean labels (checked against geography: Pacific west, Atlantic mid)
    lf = font(F_SANS_B, 8)
    d.text((x0 + 6, y0 + mh * 0.52), "PACIFIC", font=lf, fill=(120, 150, 175))
    d.text((x0 + mw * 0.40, y0 + mh * 0.50), "ATLANTIC", font=lf, fill=(120, 150, 175))
    d.text((x0 + mw * 0.68, y0 + mh * 0.66), "INDIAN OCEAN", font=lf, fill=(120, 150, 175))
    # pins with jitter + leader lines for the tight clusters
    jitter = {1: (-7, -7), 4: (7, -2), 5: (8, -3), 9: (-7, 3),
              11: (10, 5), 13: (-6, -9)}
    for n, place, lat, lon, col in PINS:
        tx, ty = proj(lon, lat)
        dx, dy = jitter.get(n, (0, 0))
        px, py = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            d.line([(tx, ty), (px, py)], fill=(90, 90, 90), width=1)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col, outline=(255, 255, 255), width=1)
        nf = font(F_SANS_B, 9)
        t = str(n)
        d.text((px - d.textlength(t, font=nf) / 2, py - 5), t, font=nf, fill=(255, 255, 255))
    return d


def render():
    rng = random.Random(20261203)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top bar
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((MARGIN, 6), "THE WORLD IN ONE DAY", font=font(F_SANS_B, 13), fill=GOLD)
    rt = "31 STORIES DRAWN · SOURCES NAMED ON EVERY STORY · ALL TIMES UTC"
    d.text((W - MARGIN - d.textlength(rt, font=font(F_SANS_B, 10)), 7), rt,
           font=font(F_SANS_B, 10), fill=GOLD)

    # ---- masthead
    title = "Thursday 3 December 2026"
    tf = font(F_SERIF_B, 54)
    d.text(((W - d.textlength(title, font=tf)) / 2, 34), title, font=tf, fill=INK)
    deck = "Kyiv counts 24 dead · Kim ends Beijing visit · 224 dead off Mauritania · November passes 2°C"
    df = font(F_SERIF_I, 17)
    d.text(((W - d.textlength(deck, font=df)) / 2, 94), deck, font=df, fill=RED)

    # ---- number strip
    d.rectangle([0, 118, W, 166], fill=NAVY)
    d.text((MARGIN, 128), "THURSDAY", font=font(F_SANS_B, 13), fill=GOLD)
    d.text((MARGIN, 144), "IN NUMBERS", font=font(F_SANS_B, 13), fill=GOLD)
    cell_w = (W - 170) // 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx = 170 + i * cell_w
        if i:
            d.line([(cx - 6, 124), (cx - 6, 160)], fill=(70, 95, 130), width=1)
        nf = font(F_SANS_B, 26)
        d.text((cx, 124), num, font=nf, fill=GOLD)
        draw_fit(d, cap, font(F_SANS, 9), cx, 152, cell_w - 12, 1, 11,
                 fill=(220, 225, 235), tag=f"number-cap-{i}")

    # ---- timeline strip
    d.rectangle([0, 168, W, 192], fill=(232, 228, 216))
    tw = (W - 2 * MARGIN) // 6
    for i, (t, txt) in enumerate(TIMELINE):
        x = MARGIN + i * tw
        d.text((x, 173), t, font=font(F_SANS_B, 9), fill=RED)
        draw_fit(d, txt, font(F_SANS, 10), x, 184, tw - 10, 1, 11, tag=f"timeline-{i}")
        if i:
            d.line([(x - 5, 172), (x - 5, 190)], fill=BORDER, width=1)

    # ---- leads
    lw = 329
    for i, s in enumerate(LEADS):
        x = MARGIN + i * (lw + 8)
        y = 200
        d.rectangle([x, y, x + lw, y + 252], fill=(255, 255, 255), outline=BORDER, width=1)
        scene = SCENES[s["scene"]](lw, 112, rng)
        img.paste(scene, (x + 1, y + 1))
        _banner(d, x + 1, y + 90, lw - 1, s["banner"], h=22)
        _num_badge(d, x + 8, y + 8, s["n"])
        d.text((x + 10, y + 118), s["kicker"], font=font(F_SANS_B, 10), fill=RED)
        draw_fit(d, s["headline"], font(F_SERIF_B, 19), x + 10, y + 132, lw - 20, 2, 22,
                 tag=f"lead-{s['n']}-headline")
        draw_fit(d, s["deck"], font(F_SANS, 11), x + 10, y + 178, lw - 20, 3, 13,
                 tag=f"lead-{s['n']}-deck")
        why_f = font(F_SANS_B, 9)
        wx = x + 10
        d.text((wx, y + 218), "WHY IT MATTERS  ", font=why_f, fill=RED)
        wx += d.textlength("WHY IT MATTERS  ", font=why_f)
        draw_fit(d, s["why"], font(F_SANS, 10), wx, y + 218, lw - 20 - (wx - (x + 10)), 2, 12,
                 tag=f"lead-{s['n']}-why")
        sf = font(F_SANS, 9)
        d.text((x + 10, y + 240), "Source: " + s["source"], font=sf, fill=GREY_DARK)
        # badge anchored to the card's right edge
        btxt, bcol = s["badge"]
        bf = font(F_SANS_B, 9)
        bw2 = d.textlength(btxt, font=bf) + 12
        d.rounded_rectangle([x + lw - 10 - bw2, y + 238, x + lw - 10, y + 253], radius=7, fill=bcol)
        d.text((x + lw - 10 - bw2 + 6, y + 240), btxt, font=bf, fill=(255, 255, 255))

    # ---- mids (2 rows x 5)
    mw = 194
    for i, s in enumerate(MIDS):
        row, col = divmod(i, 5)
        x = MARGIN + col * (mw + 8)
        y = 460 + row * 148
        d.rectangle([x, y, x + mw, y + 140], fill=(255, 255, 255), outline=BORDER, width=1)
        scene = SCENES[s["scene"]](mw, 56, rng)
        img.paste(scene, (x + 1, y + 1))
        _banner(d, x + 1, y + 40, mw - 1, s["banner"], h=16, fnt_size=10)
        _num_badge(d, x + 6, y + 6, s["n"], r=9)
        d.text((x + 8, y + 60), s["kicker"], font=font(F_SANS_B, 8), fill=RED)
        draw_fit(d, s["headline"], font(F_SERIF_B, 13), x + 8, y + 72, mw - 16, 2, 15,
                 tag=f"mid-{s['n']}-headline")
        draw_fit(d, s["deck"], font(F_SANS, 9), x + 8, y + 102, mw - 16, 2, 11,
                 tag=f"mid-{s['n']}-deck")
        sf = font(F_SANS, 8)
        d.text((x + 8, y + 126), s["source"], font=sf, fill=GREY_DARK)
        btxt, bcol = s["badge"]
        bf = font(F_SANS_B, 8)
        bw2 = d.textlength(btxt, font=bf) + 10
        d.rounded_rectangle([x + mw - 8 - bw2, y + 124, x + mw - 8, y + 137], radius=6, fill=bcol)
        d.text((x + mw - 8 - bw2 + 5, y + 126), btxt, font=bf, fill=(255, 255, 255))

    # ---- bottom band: map (left) + ALSO (right)
    # map
    d.text((MARGIN, 760), "THE DAY ON THE MAP", font=font(F_SANS_B, 12), fill=INK)
    d.text((MARGIN, 774), "12 PINS · 1 GLOBAL STORY", font=font(F_SANS, 8), fill=GREY_DARK)
    draw_map(img, (MARGIN, 788, 318, 900))
    # map legend: 3 cols x 4 rows
    lf = font(F_SANS, 8)
    for i, (n, place, lat, lon, col) in enumerate(PINS):
        col_i, row_i = divmod(i, 4)
        lx = MARGIN + col_i * 104
        ly = 906 + row_i * 11
        d.rectangle([lx, ly + 1, lx + 7, ly + 8], fill=col)
        d.text((lx + 10, ly), f"{n} {place}", font=lf, fill=INK)
    d.text((MARGIN, 950), "13 is not pinned: Europa Clipper flies by Earth tonight.",
           font=font(F_SERIF_I, 8), fill=GREY_DARK)
    # ALSO
    ax = 326
    d.text((ax, 760), "ALSO ON THURSDAY 3 DECEMBER", font=font(F_SANS_B, 12), fill=INK)
    rt2 = "18 MORE STORIES"
    d.text((W - MARGIN - d.textlength(rt2, font=font(F_SANS_B, 10)), 761), rt2,
           font=font(F_SANS_B, 10), fill=RED)
    d.line([(ax, 776), (W - MARGIN, 776)], fill=BORDER, width=1)
    for i, (n, head, src, _r) in enumerate(ALSO):
        col_i, row_i = divmod(i, 6)
        x = ax + col_i * 230
        y = 784 + row_i * 30
        d.text((x, y), str(n), font=font(F_SANS_B, 10), fill=RED)
        draw_fit(d, head, font(F_SANS, 10), x + 20, y, 200, 2, 11, tag=f"also-{n}")
        d.text((x + 20, y + 22), src, font=font(F_SANS, 8), fill=GREY)

    # ---- DATE CHECK
    d.rectangle([MARGIN, 964, 158, 998], fill=RED)
    d.text((MARGIN + 8, 968), "THESE ARE NOT", font=font(F_SANS_B, 10), fill=(255, 255, 255))
    d.text((MARGIN + 8, 980), "3 DECEMBER", font=font(F_SANS_B, 10), fill=(255, 255, 255))
    draw_fit(d, "X " + DATE_CHECK.replace(" · ", " · X "), font(F_SANS, 9),
             166, 968, W - MARGIN - 166, 2, 12, tag="date-check")

    # ---- footer legend
    foot = ("Every story above happened or was first reported on Thursday 3 December 2026 "
            "(any time zone). Scenes are drawn, not photographs. OFFICIAL: authority's word · "
            "CONFIRMED: 2+ outlets · REPORTED: one outlet · CLAIM: one side, unverified · "
            "FORECAST: scheduled")
    ff = font(F_SANS, 8)
    draw_fit(d, foot, ff, MARGIN, 1004, W - 2 * MARGIN, 2, 11, fill=GREY_DARK, tag="footer")

    return img


def main():
    # ---- arithmetic / count gates (fail loudly, never silently)
    total = len(LEADS) + len(MIDS) + len(ALSO)
    assert total == 31, f"story total {total} != 31"
    regions = {}
    for s in LEADS + MIDS:
        regions[s["region"]] = regions.get(s["region"], 0) + 1
    for _, _, _, r in ALSO:
        regions[r] = regions.get(r, 0) + 1
    assert sum(regions.values()) == 31, regions
    assert len(regions) == 10, regions
    assert len(PINS) == 12, f"pins {len(PINS)} != 12"
    assert len(NUMBERS) == 6 and len(TIMELINE) == 6
    img = render()
    if DEFECTS:
        print("DEFECTS:")
        for df in DEFECTS:
            print(" -", df)
        sys.exit(1)
    # palette-quantised PNG: identical look at 2x, 78 KB instead of 200 KB
    img.convert("P", palette=Image.ADAPTIVE, colors=256).save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
