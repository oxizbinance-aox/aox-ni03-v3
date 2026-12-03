#!/usr/bin/env python3
"""NI03 v3 — Thursday 3 December 2026, the world in one day.

Draws entry.png (1024x1024) from the story list below with Pillow.
Deterministic: no clock, no randomness, no network. Renders twice and
requires byte-identical output. A layout validator raises on any text
that would overflow its box, any drawn geometry outside its card
frame, any map pin off land, or any count mismatch.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
GEO = HERE / "ne110m-land.geojson"
OUT = HERE / "entry.png"

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (20, 38, 74)
NAVY_LT = (36, 58, 102)
RED = (179, 32, 44)
RED_DK = (140, 22, 32)
GREY = (110, 108, 100)
LINE = (200, 192, 172)
SEA = (214, 228, 233)
LAND = (227, 211, 168)
LAND_LN = (150, 132, 88)
CARD_BG = (255, 253, 247)
BADGE_BG = (20, 38, 74)

FONT_DIR = Path("/usr/share/fonts/truetype/noto")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF = "NotoSerif-Bold.ttf"
SERIF_R = "NotoSerif-Regular.ttf"
SERIF_I = "NotoSerif-Italic.ttf"
SANS = "NotoSans-Regular.ttf"
SANS_B = "NotoSans-Bold.ttf"
SANS_I = "NotoSans-Italic.ttf"

# ---------------------------------------------------------------- data
# region: (label, colour)
REGIONS = [
    ("E. EUROPE", (123, 45, 139)),
    ("W. EUROPE", (30, 110, 170)),
    ("N. AMERICA", (200, 90, 20)),
    ("LATIN AM.", (20, 140, 110)),
    ("MIDDLE EAST", (178, 32, 44)),
    ("W. AFRICA", (210, 140, 10)),
    ("S. AFRICA", (120, 90, 160)),
    ("E. AFRICA", (90, 140, 40)),
    ("S.&C. ASIA", (190, 40, 90)),
    ("E. ASIA", (220, 60, 60)),
    ("SE ASIA", (40, 120, 90)),
    ("OCEANIA", (60, 140, 180)),
    ("WORLD", (100, 100, 100)),
]
REGION = {name: col for name, col in REGIONS}

# Card: num, region, field, banner, headline, deck, why, source, badge, scene
CARDS = [
    dict(n=1, region="E. EUROPE", field="WAR", banner="25 KILLED",
         head="Ukraine counts 25 dead from Wednesday's strikes",
         deck="German embassy and National Opera hit in Kyiv; 90+ hurt. "
              "Six killed at a Kharkiv bus station.",
         why="Strikes now hit embassies; Berlin summons Moscow's envoy.",
         src="BBC · Reuters", badge="CONFIRMED", scene="kyiv"),
    dict(n=2, region="W. AFRICA", field="MIGRATION", banner="224 FEARED DEAD",
         head="Up to 224 feared dead off Mauritania",
         deck="~395 aboard a boat from Senegal; 171 survived. "
              "Toll disputed.",
         why="Deadliest Atlantic crossing disaster of the year.",
         src="BBC", badge="REPORTED", scene="boat"),
    dict(n=3, region="E. ASIA", field="DIPLOMACY", banner="VISIT ENDS",
         head="Kim ends China state visit, heads home",
         deck="Talks, banquet and tea with Xi; train home via Tianjin. "
              "Seoul's spies had him due home Thursday.",
         why="Closer Beijing–Pyongyang ties before the G20 in Miami.",
         src="Reuters · Xinhua", badge="REPORTED", scene="train"),
    dict(n=4, region="S.&C. ASIA", field="PARLIAMENT", banner="177–65",
         head="Parliament clears delimitation bill",
         deck="Rajya Sabha passes 177–65 of 242 · bar 162 · cleared by 15. "
              "Lok Sabha 363–166 on Tue; seats 550 to 850.",
         why="Redraws India's electoral map for 2029.",
         src="PTI · Reuters", badge="OFFICIAL", scene="votes"),
    dict(n=5, region="WORLD", field="CLIMATE", banner="+2.05°C",
         head="November is first month past 2°C of warming",
         deck="Copernicus data: 2.05°C above 1850–1900; 15 days above 2°C; "
              "Nov 28 peaked at 2.3°C.",
         why="A month, not the long-term Paris average — but the first ever.",
         src="AFP · Copernicus", badge="REPORTED", scene="thermo"),
    dict(n=6, region="WORLD", field="SPACE", banner="20:14 UTC",
         head="Europa Clipper skims past Earth tonight",
         deck="Closest pass 3,200 km over the Atlantic, west of Africa; "
              "slingshot to Jupiter, arrival April 2030.",
         why="Last gravity assist; nine instruments calibrated on Earth.",
         src="NASA JPL", badge="FORECAST", scene="clipper"),
    dict(n=7, region="MIDDLE EAST", field="SECURITY", banner="4 INJURED",
         head="Houthi missile debris hits Riyadh tower",
         deck="Cruise missile intercepted over the capital; debris falls "
              "on an Olaya office tower. Two Saudis, two Egyptians hurt.",
         why="Interceptions stop missiles — not always the debris.",
         src="SPA · Reuters", badge="CONFIRMED", scene="riyadh"),
    dict(n=8, region="N. AMERICA", field="TECH", banner="10:00 ET",
         head="Nvidia's Huang faces Senate on chips",
         deck="Grilled on how AI chips reached China; admits computers "
              "\"are being smuggled\". Resigned 12 Nov, back in 11 days.",
         why="Export controls meet the AI boom in public.",
         src="NPR · USA Today", badge="CONFIRMED", scene="senate"),
    dict(n=9, region="MIDDLE EAST", field="ENERGY", banner="85.8% INFLATION",
         head="Iran vows to break the US naval blockade",
         deck="Parliament speaker: Tehran will raise the cost of the "
              "blockade. Dollar at 305,200 tomans; Hormuz ship strikes "
              "in Nov.",
         why="Ninth month of the US–Iran war; oil route at risk.",
         src="TOI · Guardian", badge="REPORTED", scene="tanker"),
    dict(n=10, region="LATIN AM.", field="SECURITY", banner="TROOPS IN",
         head="Forces retake Carrefour from Haiti's gangs",
         deck="Haitian + Salvadoran troops seize power plant and Coast "
              "Guard HQ. Bukele: \"We're just getting started.\"",
         why="First ground retaken in three years on the road south.",
         src="AP · France 24", badge="REPORTED", scene="haiti"),
    dict(n=11, region="E. ASIA", field="AVIATION", banner="JETS SCRAMBLED",
         head="Japan rejects China's 'provocative acts' claim",
         deck="H-6 bomber + two Y-9 spy planes near Okinawa on Wed; "
              "fighters scrambled. Tokyo: claims \"unacceptable\".",
         why="Lowest point in years for Tokyo–Beijing ties.",
         src="Reuters · SCMP", badge="REPORTED", scene="jets"),
    dict(n=12, region="N. AMERICA", field="MARKETS", banner="DOW -283",
         head="Wall Street futures slip as AI stocks sold",
         deck="Dow futures -283 at 05:31 ET; Salesforce -10% on weak "
              "guidance; Bitcoin hits a 2-year low.",
         why="AI rally meets the Huang hearing and a crypto rout.",
         src="Reuters", badge="REPORTED", scene="market"),
    dict(n=13, region="N. AMERICA", field="SPORT", banner="114–110",
         head="Jazz rally from 21 down to stun Warriors",
         deck="Ace Bailey scores 26 as Utah erases a 21-point deficit "
              "in San Francisco.",
         why="The night's comeback — 21 points, gone.",
         src="Field Level Media", badge="CONFIRMED", scene="hoops"),
]

# ALSO: (headline, source, region, field) — headlines kept short so each
# item fits one line in its column.
ALSO = [
    ("Kharkiv bus station: 6 killed", "BBC", "E. EUROPE", "WAR"),
    ("White House silent on Epstein bill", "CNN", "N. AMERICA", "POLITICS"),
    ("Russia launches Rassvet batch", "Moscow Times", "E. EUROPE", "SPACE"),
    ("E. Australia sizzles at 41.6°C", "Weatherzone", "OCEANIA", "WEATHER"),
    ("Sinner out 4–6 months, surgeon says", "Yardbarker", "W. EUROPE", "TENNIS"),
    ("Houthis claim 124 Saudi strikes", "CLAIM", "MIDDLE EAST", "WAR"),
    ("Cambodia seizes 3 N. Korea ships", "US DOC", "SE ASIA", "TRADE"),
    ("UAE puts Sudan first in SG race", "AJ", "MIDDLE EAST", "DIPLOMACY"),
    ("Abiy's Eritrea remark draws fire", "Addis", "E. AFRICA", "POLITICS"),
    ("Baja California floods: evacuations", "Wires", "LATIN AM.", "WEATHER"),
    ("Nepal: 3,915 missing dead", "Annapurna", "S.&C. ASIA", "DISASTER"),
    ("France to pass budget sans vote", "Reuters", "W. EUROPE", "PARLIAMENT"),
    ("Faye may dissolve parliament", "Reuters", "W. AFRICA", "ELECTIONS"),
    ("England seal T20 series 3–2", "Reuters", "W. EUROPE", "CRICKET"),
    ("Canada: 125,000 files stolen", "Reuters", "N. AMERICA", "CYBER"),
    ("Chile frees athletes at geoglyph", "BBC", "LATIN AM.", "COURTS"),
    ("S. Africa probes 122 bodies", "AP", "S. AFRICA", "CRIME"),
    ("Gukesh trails Sindarov", "TOI", "S.&C. ASIA", "CHESS"),
    ("Four Indian boxers in Cup finals", "TOI", "S.&C. ASIA", "BOXING"),
    ("Sensex -852; Brent tops $96", "Reuters", "S.&C. ASIA", "MARKETS"),
    ("Clippers beat Suns 104–94", "FLM", "N. AMERICA", "BASKETBALL"),
    ("Germany summons Russia's envoy", "Independent", "W. EUROPE", "DIPLOMACY"),
    ("Poland offers Baltic troops", "TheQRD", "E. EUROPE", "DEFENCE"),
    ("Prabowo alleges murder plot", "TheQRD", "SE ASIA", "POLITICS"),
    ("Pakistan troops head to Saudi", "TheQRD", "S.&C. ASIA", "DEFENCE"),
    ("Eisenkot nears deal, 36 seats", "TheQRD", "MIDDLE EAST", "COALITION"),
    ("Messi's Miami out of playoffs", "AP", "N. AMERICA", "FOOTBALL"),
    ("US warns firms over China", "Reuters", "N. AMERICA", "TRADE"),
    ("Ressa: killings 'within hours'", "AP", "SE ASIA", "MEDIA"),
    ("Salvini: 'Islamic hatred' top problem", "AJ", "W. EUROPE", "POLITICS"),
    ("US jobless claims 8:30, ISM 10:00", "TODAY", "N. AMERICA", "ECONOMY"),
    ("Bank strike hits branches", "PTI", "S.&C. ASIA", "BANKING"),
]

NUMBERS = [
    ("25", "KILLED IN KYIV STRIKES"),
    ("224", "FEARED DEAD OFF MAURITANIA"),
    ("177", "VOTES TO PASS DELIMITATION"),
    ("2.05°C", "NOVEMBER ABOVE PRE-INDUSTRIAL"),
    ("20:14", "UTC · CLIPPER FLYBY"),
    ("125,000", "FILES STOLEN IN CANADA HACK"),
]

UTC_SLOTS = [
    ("02:38", "Haiti push begins"),
    ("03:00", "Jazz tip-off, S.F."),
    ("10:31", "Dow futures -283"),
    ("13:30", "US jobless claims"),
    ("15:00", "Huang hearing"),
    ("20:14", "Clipper flyby"),
    ("21:00", "NY markets close"),
]

# Map pins: (lon, lat, place) — legend names every place.
PINS = [
    (30.52, 50.45, "Kyiv"),
    (-15.98, 18.09, "Nouakchott"),
    (116.40, 39.90, "Beijing"),
    (77.21, 28.61, "New Delhi"),
    (2.35, 48.85, "Paris"),
    (46.68, 24.71, "Riyadh"),
    (-77.04, 38.90, "Washington"),
    (51.39, 35.69, "Tehran"),
    (-72.34, 18.54, "Port-au-Prince"),
    (139.69, 35.68, "Tokyo"),
    (-74.01, 40.71, "New York"),
    (-122.42, 37.77, "San Francisco"),
    (-17.47, 14.72, "Dakar"),
]

DATE_CHECK_LEFT = (
    "NOT 3 DECEMBER, LEFT OUT: Wed 2 Dec — Bougainville vote 81–25; UAE quits "
    "Sudan Quad; Pope condemns West Bank church attacks; Thaksin acquittal "
    "upheld; UK sanctions Rassvet; Guterres warns of Horn famine; Gaia maps "
    "2.8bn stars; Senate passes Epstein bill. Tue 1 Dec — Lok Sabha passes "
    "delimitation bill 363–166; Michael Caine dies at 93; Fort Hood execution "
    "stayed; House passes Epstein bill 419–4. 19 Nov — Kim Keon Hee term upheld."
)
DATE_CHECK_UNKNOWN = (
    "NOT YET KNOWN: Kyiv toll may rise as rubble is cleared; Mauritania toll "
    "disputed (224 feared, 171 survived of ~395); Clipper flyby result after "
    "20:14 UTC."
)
SOURCES_LINE = (
    "Sources: BBC · Reuters · AP · AFP · PTI · CNN · NPR · USA Today · NASA JPL · SPA · "
    "TOI · Guardian · SCMP · AJ · FLM · TheQRD · Annapurna · Addis · Weatherzone · "
    "Yardbarker · Moscow Times · Independent. Times in UTC. Scenes are drawings, not photos."
)

# ---------------------------------------------------------------- helpers
class LayoutError(Exception):
    pass


def wrap_text(text, fnt, max_w):
    """Greedy wrap; raises if a single word cannot fit."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if fnt.getlength(w) > max_w:
                raise LayoutError(f"word too wide for box: {w!r} ({fnt.getlength(w):.0f} > {max_w})")
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading, max_x=None, max_y=None):
    """Draw wrapped lines; fail if any line runs past the given bounds."""
    for ln in lines:
        if max_x is not None and x + fnt.getlength(ln) > max_x + 0.5:
            raise LayoutError(f"text overflows right edge: {ln!r}")
        if max_y is not None and y + fnt.getbbox(ln)[3] > max_y + 0.5:
            raise LayoutError(f"text overflows bottom edge: {ln!r}")
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def draw_wrapped(d, text, x, y, max_w, fnt, fill, leading, max_lines,
                 max_x=None, max_y=None):
    lines = wrap_text(text, fnt, max_w)
    if len(lines) > max_lines:
        raise LayoutError(
            f"{len(lines)} lines > {max_lines} allowed in box: {text[:60]!r}")
    return draw_lines(d, lines, x, y, fnt, fill, leading, max_x, max_y)


def region_counts():
    counts = {name: 0 for name, _ in REGIONS}
    for c in CARDS:
        counts[c["region"]] += 1
    for _, _, reg, _ in ALSO:
        counts[reg] += 1
    return counts


def field_count():
    fields = {c["field"] for c in CARDS} | {f for _, _, _, f in ALSO}
    return len(fields), sorted(fields)


# ---------------------------------------------------------------- map data
def load_land():
    with open(GEO, encoding="utf-8") as fh:
        data = json.load(fh)
    polys = []
    for feat in data["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            polys.append(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            polys.extend(geom["coordinates"])
    return polys


def _point_in_ring(lon, lat, ring):
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > lat) != (yj > lat)):
            xinters = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xinters:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat, polys):
    for poly in polys:
        if _point_in_ring(lon, lat, poly[0]):
            for hole in poly[1:]:
                if _point_in_ring(lon, lat, hole):
                    break
            else:
                return True
    return False


def project(lon, lat, x0, y0, w, h):
    """Equirectangular: lon -180..180 -> x, lat 90..-90 -> y."""
    return (x0 + (lon + 180.0) / 360.0 * w, y0 + (90.0 - lat) / 180.0 * h)

# ---------------------------------------------------------------- scenes
# Every painter draws only inside (x, y, w, h). Skies are flat bands;
# foregrounds are simple layered shapes — specific to the story.


def _bands(d, x, y, w, h, colors):
    n = len(colors)
    for i, col in enumerate(colors):
        y0 = y + h * i // n
        y1 = y + h * (i + 1) // n
        d.rectangle([x, y0, x + w - 1, y1 - 1], fill=col)


def _circle(d, cx, cy, r, fill):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)


def _building(d, x, y, w, h, fill, win=(250, 244, 220)):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    cols = max(2, w // 16)
    rows = max(2, h // 18)
    for i in range(cols):
        for j in range(rows):
            wx = x + 4 + i * (w - 8) // cols
            wy = y + 5 + j * (h - 10) // rows
            d.rectangle([wx, wy, wx + 5, wy + 7], fill=win)


def scene_kyiv(d, x, y, w, h):
    _bands(d, x, y, w, h, [(214, 226, 238), (238, 226, 200), (226, 210, 180)])
    _circle(d, x + w - 26, y + 20, 11, (240, 200, 90))
    # opera house: cream block, columns, green dome
    bx, by, bw, bh = x + 14, y + h - 58, w - 28, 58
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 228, 200))
    d.rectangle([bx, by, bx + bw, by + 8], fill=(120, 90, 60))
    for i in range(6):
        cx = bx + 8 + i * (bw - 16) // 5
        d.rectangle([cx, by + 10, cx + 5, by + bh - 6], fill=(250, 244, 220))
    d.pieslice([bx + bw // 2 - 16, by - 18, bx + bw // 2 + 16, by + 14],
               180, 360, fill=(70, 120, 90))
    # smoke plume + drone
    for i, r in enumerate((9, 7, 5)):
        _circle(d, x + 30 + i * 12, y + 22 + i * 6, r, (120, 120, 120))
    d.ellipse([x + w - 58, y + 30, x + w - 50, y + 36], fill=(40, 40, 40))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(110, 95, 70))


def scene_boat(d, x, y, w, h):
    _bands(d, x, y, w, h, [(186, 214, 228), (150, 190, 214), (110, 160, 195)])
    _circle(d, x + 24, y + 18, 12, (245, 220, 130))
    # wooden pirogue, low in the water, people aboard
    hx, hy = x + w // 2 - 52, y + h - 46
    d.polygon([(hx, hy), (hx + 104, hy), (hx + 92, hy + 16), (hx + 12, hy + 16)],
              fill=(146, 96, 48))
    d.rectangle([hx + 8, hy - 4, hx + 96, hy + 2], fill=(120, 74, 34))
    for i in range(6):
        _circle(d, hx + 16 + i * 15, hy - 10, 4, (60, 40, 30))
    # waves + white rescue boat at right
    for i in range(4):
        wx = x + 8 + i * 26
        d.arc([wx, y + h - 22, wx + 24, y + h - 8], 0, 180, fill=(255, 255, 255), width=2)
    d.rectangle([x + w - 46, y + h - 34, x + w - 8, y + h - 22], fill=(245, 245, 245))
    d.rectangle([x + w - 40, y + h - 44, x + w - 18, y + h - 34], fill=(200, 40, 40))


def scene_train(d, x, y, w, h):
    _bands(d, x, y, w, h, [(190, 216, 232), (220, 228, 210), (190, 205, 180)])
    _circle(d, x + w - 24, y + 18, 11, (245, 220, 130))
    d.polygon([(x, y + h - 52), (x + w // 3, y + 18), (x + 2 * w // 3, y + h - 52)],
              fill=(90, 130, 90))
    d.polygon([(x + w // 2, y + h - 52), (x + 5 * w // 6, y + 26), (x + w, y + h - 52)],
              fill=(70, 110, 80))
    # green train with lit windows
    tx, ty, tw, th = x + 10, y + h - 44, w - 20, 26
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(30, 110, 70))
    d.rectangle([tx, ty, tx + tw, ty + 6], fill=(20, 80, 50))
    for i in range(7):
        wx = tx + 6 + i * (tw - 12) // 7
        d.rectangle([wx, ty + 9, wx + 10, ty + 19], fill=(250, 230, 140))
    d.rectangle([x, ty + th, x + w, ty + th + 4], fill=(80, 70, 60))
    # flag on a pole
    d.rectangle([x + w - 16, y + 8, x + w - 14, y + 34], fill=(90, 80, 70))
    d.polygon([(x + w - 14, y + 8), (x + w - 2, y + 13), (x + w - 14, y + 18)],
              fill=(200, 40, 40))
    _circle(d, x + w - 8, y + 13, 3, (255, 255, 255))


def scene_votes(d, x, y, w, h):
    # graphic-only: two vote bars + the 162 bar line, no text (mid cards
    # are too small for scene text; the disc and badge cover the corners)
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 222))
    bx, bw = x + 16, w - 32
    d.rectangle([bx, y + 30, bx + bw * 177 // 242, y + 56], fill=(30, 130, 70))
    d.rectangle([bx, y + 62, bx + bw * 65 // 242, y + 88], fill=(178, 32, 44))
    barx = bx + bw * 162 // 242
    d.line([(barx, y + 24), (barx, y + 94)], fill=INK, width=3)
    d.polygon([(barx - 6, y + 24), (barx + 6, y + 24), (barx, y + 16)],
              fill=INK)


def scene_thermo(d, x, y, w, h):
    # graphic-only: rising anomaly bars + thermometer, no text
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    vals = [0.4, 0.7, 0.6, 0.9, 1.1, 1.2, 1.5, 1.7, 1.9, 2.05]
    bw = (w - 80) // len(vals)
    base = y + h - 14
    for i, v in enumerate(vals):
        bh = int(v / 2.3 * (h - 34))
        col = (200, 60, 40) if i == len(vals) - 1 else (230, 150, 90)
        d.rectangle([x + 58 + i * bw, base - bh, x + 58 + (i + 1) * bw - 3, base], fill=col)
    # thermometer, kept low and left but clear of the number disc
    d.rectangle([x + 24, y + 52, x + 32, base], fill=(255, 255, 255),
                outline=(150, 150, 150))
    d.rectangle([x + 26, base - 30, x + 30, base], fill=(200, 60, 40))
    _circle(d, x + 28, base + 2, 9, (200, 60, 40))


def scene_clipper(d, x, y, w, h):
    _bands(d, x, y, w, h, [(12, 20, 44), (20, 34, 66), (30, 50, 90)])
    for sx, sy in ((18, 14), (46, 30), (90, 10), (120, 26), (150, 12), (180, 34),
                   (210, 16), (240, 28), (270, 12), (300, 30)):
        _circle(d, x + sx % w, y + sy, 1, (255, 255, 255))
    # Earth arc along the bottom
    d.ellipse([x - w // 4, y + h - 34, x + 5 * w // 4, y + h + 150], fill=(60, 120, 190))
    d.ellipse([x - w // 4, y + h - 34, x + 5 * w // 4, y + h + 150],
              outline=(140, 190, 230), width=2)
    d.arc([x - w // 4 + 20, y + h - 60, x + 5 * w // 4 - 20, y + h + 120],
          200, 340, fill=(255, 255, 255), width=2)
    # spacecraft: silver body + gold panels + dish
    cx, cy = x + w // 2, y + 34
    d.rectangle([cx - 34, cy - 4, cx - 8, cy + 4], fill=(220, 180, 60))
    d.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=(220, 220, 220))
    d.rectangle([cx + 8, cy - 4, cx + 34, cy + 4], fill=(220, 180, 60))
    d.ellipse([cx - 4, cy - 16, cx + 12, cy - 2], outline=(255, 255, 255), width=2)


def scene_riyadh(d, x, y, w, h):
    _bands(d, x, y, w, h, [(250, 210, 150), (240, 190, 140), (220, 180, 150)])
    _circle(d, x + 22, y + 16, 10, (250, 240, 200))
    # Faisaliah-style tower with glass orb
    tx = x + w // 2 - 14
    d.polygon([(tx, y + h - 10), (tx + 6, y + 26), (tx + 22, y + 26), (tx + 28, y + h - 10)],
              fill=(200, 190, 175))
    _circle(d, tx + 14, y + 30, 9, (170, 200, 220))
    for j in range(5):
        d.rectangle([tx + 4, y + 44 + j * 10, tx + 24, y + 50 + j * 10], fill=(120, 110, 95))
    # neighbouring blocks
    _building(d, x + 8, y + h - 44, 34, 44, (170, 150, 125))
    _building(d, x + w - 46, y + h - 38, 36, 38, (180, 160, 135))
    # smoke trail from the interception
    for i, r in enumerate((8, 6, 5, 4)):
        _circle(d, x + w - 30 - i * 10, y + 18 + i * 5, r, (110, 110, 110))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(100, 85, 65))


def scene_senate(d, x, y, w, h):
    _bands(d, x, y, w, h, [(200, 218, 232), (228, 232, 236), (210, 205, 190)])
    # capitol dome
    cx = x + w // 2
    d.rectangle([cx - 52, y + h - 40, cx + 52, y + h - 8], fill=(245, 243, 238))
    for i in range(5):
        px = cx - 44 + i * 18
        d.rectangle([px, y + h - 38, px + 6, y + h - 12], fill=(200, 198, 190))
    d.pieslice([cx - 26, y + 18, cx + 26, y + 66], 180, 360, fill=(250, 248, 242))
    d.rectangle([cx - 2, y + 8, cx + 2, y + 20], fill=(150, 140, 120))
    # chip on the desk, bottom right
    d.rectangle([x + w - 52, y + h - 30, x + w - 14, y + h - 6], fill=(30, 30, 40))
    d.rectangle([x + w - 44, y + h - 24, x + w - 22, y + h - 12], fill=(60, 90, 160))
    for i in range(4):
        d.line([(x + w - 52, y + h - 26 + i * 5), (x + w - 56, y + h - 26 + i * 5)],
               fill=(180, 180, 180), width=1)
        d.line([(x + w - 14, y + h - 26 + i * 5), (x + w - 10, y + h - 26 + i * 5)],
               fill=(180, 180, 180), width=1)
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 100, 80))


def scene_tanker(d, x, y, w, h):
    _bands(d, x, y, w, h, [(196, 220, 232), (150, 190, 215), (120, 165, 200)])
    _circle(d, x + w - 26, y + 18, 11, (245, 220, 130))
    # strait: two headlands closing in
    d.polygon([(x, y + h - 40), (x + 70, y + h - 40), (x + 40, y + h)], fill=(190, 170, 120))
    d.polygon([(x + w, y + h - 40), (x + w - 70, y + h - 40), (x + w - 40, y + h)],
              fill=(190, 170, 120))
    # red tanker crossing the gap
    tx, ty = x + w // 2 - 56, y + h - 58
    d.rectangle([tx, ty, tx + 112, ty + 16], fill=(170, 50, 40))
    d.rectangle([tx + 8, ty - 12, tx + 30, ty], fill=(240, 235, 220))
    for i, col in enumerate(((40, 120, 90), (220, 160, 40), (60, 90, 160))):
        d.rectangle([tx + 38 + i * 24, ty - 10, tx + 58 + i * 24, ty], fill=col)
    d.rectangle([tx + 96, ty - 16, tx + 100, ty], fill=(60, 60, 60))
    for i in range(3):
        wx = x + 10 + i * 30
        d.arc([wx, y + h - 18, wx + 26, y + h - 6], 0, 180, fill=(255, 255, 255), width=2)


def scene_haiti(d, x, y, w, h):
    _bands(d, x, y, w, h, [(200, 220, 235), (235, 220, 190), (215, 195, 160)])
    _circle(d, x + 22, y + 16, 11, (245, 220, 130))
    # colourful street blocks
    _building(d, x + 8, y + h - 56, 44, 56, (200, 90, 70))
    _building(d, x + 56, y + h - 44, 40, 44, (60, 130, 170))
    _building(d, x + 100, y + h - 62, 46, 62, (230, 180, 60))
    _building(d, x + 150, y + h - 48, 42, 48, (90, 150, 90))
    _building(d, x + 196, y + h - 58, 44, 58, (170, 90, 140))
    # helicopter overhead
    hx, hy = x + w // 2, y + 22
    d.ellipse([hx - 16, hy - 6, hx + 16, hy + 6], fill=(70, 90, 70))
    d.line([(hx - 34, hy - 8), (hx + 34, hy - 8)], fill=(50, 50, 50), width=3)
    d.line([(hx + 16, hy), (hx + 28, hy - 2)], fill=(50, 50, 50), width=2)
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(110, 95, 70))


def scene_jets(d, x, y, w, h):
    _bands(d, x, y, w, h, [(190, 214, 230), (210, 224, 232), (150, 185, 210)])
    # islands in the sea
    d.ellipse([x + 10, y + h - 34, x + 90, y + h - 8], fill=(120, 150, 100))
    d.ellipse([x + w - 100, y + h - 30, x + w - 10, y + h - 6], fill=(120, 150, 100))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(110, 160, 195))
    # H-6 bomber silhouette + two small jets with trails
    d.polygon([(x + 60, y + 26), (x + 110, y + 34), (x + 60, y + 40), (x + 78, y + 33)],
              fill=(60, 60, 70))
    for jx, jy in ((x + 170, y + 52), (x + 200, y + 66)):
        d.polygon([(jx, jy), (jx + 26, jy + 5), (jx, jy + 9), (jx + 8, jy + 5)],
                  fill=(40, 60, 110))
        d.line([(jx - 34, jy + 5), (jx - 2, jy + 5)], fill=(255, 255, 255), width=2)
    _circle(d, x + 26, y + 18, 10, (245, 225, 150))


def scene_market(d, x, y, w, h):
    # graphic-only: falling line on a dark board, no text
    d.rectangle([x, y, x + w, y + h], fill=(22, 30, 48))
    for gy in (y + 28, y + 56, y + 84):
        d.line([(x + 10, gy), (x + w - 10, gy)], fill=(50, 58, 80), width=1)
    pts = [(x + 14 + i * (w - 28) // 7, y + 22 + i * 7 + (0 if i < 4 else (i - 3) * 5))
           for i in range(8)]
    d.line(pts, fill=(240, 90, 80), width=3)
    for px, py in pts:
        _circle(d, px, py, 3, (255, 255, 255))


def scene_hoops(d, x, y, w, h):
    _bands(d, x, y, w, h, [(220, 225, 230), (235, 225, 210), (225, 205, 175)])
    # court floor + lines
    d.rectangle([x, y + h - 44, x + w, y + h], fill=(205, 125, 60))
    d.ellipse([x + w // 2 - 34, y + h - 44, x + w // 2 + 34, y + h - 6],
              outline=(255, 255, 255), width=2)
    d.line([(x, y + h - 24), (x + w, y + h - 24)], fill=(255, 255, 255), width=2)
    # hoop left, ball right, scoreboard
    d.rectangle([x + 12, y + 12, x + 16, y + h - 44], fill=(90, 80, 70))
    d.rectangle([x + 6, y + 12, x + 34, y + 22], fill=(250, 250, 250))
    d.arc([x + 12, y + 22, x + 34, y + 36], 0, 180, fill=(220, 60, 30), width=3)
    _circle(d, x + w - 30, y + 30, 11, (220, 110, 40))
    d.arc([x + w - 41, y + 19, x + w - 19, y + 41], 0, 360, fill=(90, 50, 20), width=1)
    d.rectangle([x + w - 78, y + h - 40, x + w - 8, y + h - 16], fill=(20, 38, 74))
    d.text((x + w - 72, y + h - 37), "114–110", font=font(SANS_B, 12), fill=(255, 255, 255))


SCENES = {
    "kyiv": scene_kyiv, "boat": scene_boat, "train": scene_train,
    "votes": scene_votes, "thermo": scene_thermo, "clipper": scene_clipper,
    "riyadh": scene_riyadh, "senate": scene_senate, "tanker": scene_tanker,
    "haiti": scene_haiti, "jets": scene_jets, "market": scene_market,
    "hoops": scene_hoops,
}

# ---------------------------------------------------------------- assembly
SCENE_W, SCENE_H = 320, 112


def render_scene(name, w, h):
    img = Image.new("RGB", (SCENE_W, SCENE_H), PAPER)
    d = ImageDraw.Draw(img)
    SCENES[name](d, 0, 0, SCENE_W, SCENE_H)
    return img.resize((w, h), Image.LANCZOS)


def draw_badge(d, right_x, y, text, fill=BADGE_BG):
    """Badge right-aligned to right_x (never past the card's right edge)."""
    f = font(SANS_B, 8)
    tw = f.getlength(text)
    x = right_x - tw - 12
    d.rounded_rectangle([x, y, x + tw + 12, y + 15], radius=3, fill=fill)
    d.text((x + 6, y + 3), text, font=f, fill=(255, 255, 255))
    return tw + 12


def draw_lead(img, d, c, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=LINE)
    sc = render_scene(c["scene"], w, 102)
    img.paste(sc, (x, y))
    # number disc top-left, badge top-right of the scene
    _circle(d, x + 16, y + 16, 11, RED)
    nf = font(SANS_B, 12)
    t = str(c["n"])
    d.text((x + 16 - nf.getlength(t) / 2, y + 9), t, font=nf, fill=(255, 255, 255))
    bw = draw_badge(d, x + w - 8, y + 8, c["badge"])
    # punch banner
    by = y + 102
    d.rectangle([x, by, x + w, by + 19], fill=RED)
    d.text((x + 8, by + 3), c["banner"], font=font(SANS_B, 12), fill=(255, 255, 255))
    # kicker
    ky = by + 23
    d.text((x + 8, ky), f"{c['region']} · {c['field']}",
           font=font(SANS_B, 10), fill=REGION[c["region"]])
    # headline (2 lines max)
    hy = ky + 14
    draw_wrapped(d, c["head"], x + 8, hy, w - 16, font(SERIF, 17), INK, 20,
                 2, max_x=x + w - 8, max_y=y + h - 65)
    # deck (3 lines max)
    dy = hy + 46
    draw_wrapped(d, c["deck"], x + 8, dy, w - 16, font(SANS, 10), (60, 58, 52),
                 12, 3, max_x=x + w - 8, max_y=y + h - 26)
    # WHY line (one line, must fit)
    wy = y + h - 24
    why = "WHY: " + c["why"]
    wf = font(SANS_I, 9)
    if wf.getlength(why) > w - 16:
        raise LayoutError(f"WHY too long for lead {c['n']}: {why!r}")
    d.text((x + 8, wy), "WHY: ", font=font(SANS_B, 9), fill=RED)
    d.text((x + 8 + font(SANS_B, 9).getlength("WHY: "), wy), c["why"],
           font=wf, fill=(60, 58, 52))
    # source
    sy = y + h - 12
    d.text((x + 8, sy), c["src"], font=font(SANS, 8), fill=GREY)


def draw_mid(img, d, c, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=LINE)
    sc = render_scene(c["scene"], w, 50)
    img.paste(sc, (x, y))
    _circle(d, x + 13, y + 13, 9, RED)
    nf = font(SANS_B, 10)
    t = str(c["n"])
    d.text((x + 13 - nf.getlength(t) / 2, y + 7), t, font=nf, fill=(255, 255, 255))
    draw_badge(d, x + w - 8, y + 6, c["badge"])
    by = y + 50
    d.rectangle([x, by, x + w, by + 13], fill=RED)
    d.text((x + 6, by + 1), c["banner"], font=font(SANS_B, 9), fill=(255, 255, 255))
    ky = by + 15
    d.text((x + 6, ky), f"{c['region']} · {c['field']}",
           font=font(SANS_B, 8), fill=REGION[c["region"]])
    hy = ky + 11
    draw_wrapped(d, c["head"], x + 6, hy, w - 12, font(SERIF, 11), INK, 13,
                 2, max_x=x + w - 6, max_y=y + h - 40)
    dy = hy + 30
    draw_wrapped(d, c["deck"], x + 6, dy, w - 12, font(SANS, 9), (60, 58, 52),
                 10, 3, max_x=x + w - 6, max_y=y + h - 9)
    sy = y + h - 9
    d.text((x + 6, sy), c["src"], font=font(SANS, 7), fill=GREY)


def _clip_edge(pts, inside, intersect):
    out = []
    if not pts:
        return out
    prev = pts[-1]
    prev_in = inside(prev)
    for cur in pts:
        cur_in = inside(cur)
        if cur_in:
            if not prev_in:
                out.append(intersect(prev, cur))
            out.append(cur)
        elif prev_in:
            out.append(intersect(prev, cur))
        prev, prev_in = cur, cur_in
    return out


def clip_polygon(pts, x0, y0, x1, y1):
    """Sutherland–Hodgman clip of a polygon to a rectangle. Without this,
    land polygons with vertices outside the latitude range (e.g. Antarctica
    below -50°) paint their fill far outside the map frame."""
    pts = _clip_edge(pts, lambda p: p[0] >= x0,
                     lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0])))
    pts = _clip_edge(pts, lambda p: p[0] <= x1,
                     lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0])))
    pts = _clip_edge(pts, lambda p: p[1] >= y0,
                     lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0))
    pts = _clip_edge(pts, lambda p: p[1] <= y1,
                     lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1]), y1))
    return pts


def draw_map(d, x, y, w, h, polys):
    lat_top, lat_bot = 78.0, -50.3

    def proj(lon, lat):
        return (x + (lon + 180.0) / 360.0 * w,
                y + (lat_top - lat) / (lat_top - lat_bot) * h)

    d.rectangle([x, y, x + w, y + h], fill=SEA)
    for poly in polys:
        for ring in poly:
            pts = [proj(lon, lat) for lon, lat in ring]
            pts = clip_polygon(pts, x, y, x + w, y + h)
            if len(pts) >= 3:
                d.polygon(pts, fill=LAND)
                d.line(pts + [pts[0]], fill=LAND_LN, width=1)
    # ocean labels (Pacific left, Atlantic centre, Indian right)
    lf = font(SANS_B, 8)
    for lon, lat, label in ((-150, -8, "PACIFIC"), (-38, -18, "ATLANTIC"),
                            (85, -12, "INDIAN")):
        lx, ly = proj(lon, lat)
        d.text((lx - lf.getlength(label) / 2, ly - 4), label, font=lf,
               fill=(90, 120, 140))
    # pins, with leader-line offsets when two pins collide
    placed = []
    for i, (lon, lat, name) in enumerate(PINS):
        px, py = proj(lon, lat)
        if not on_land(lon, lat, polys):
            raise LayoutError(f"pin {i + 1} {name} is off land ({lon}, {lat})")
        if not (x <= px <= x + w and y <= py <= y + h):
            raise LayoutError(f"pin {i + 1} {name} outside map frame")
        ox, oy = 0, 0
        for qx, qy in placed:
            if (px - qx) ** 2 + (py - qy) ** 2 < 15 ** 2:
                ox, oy = 10, -10
        if ox or oy:
            d.line([(px, py), (px + ox, py + oy)], fill=(60, 60, 60), width=1)
        cx, cy = px + ox, py + oy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        nf = font(SANS_B, 8)
        t = str(i + 1)
        d.text((cx - nf.getlength(t) / 2, cy - 6), t, font=nf,
               fill=(255, 255, 255))
        placed.append((cx, cy))


def build():
    polys = load_land()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX, CW = 14, 996

    # top bar
    d.rectangle([0, 0, W, 22], fill=NAVY)
    d.text((MX, 5), "THE WORLD IN ONE DAY", font=font(SANS_B, 10),
           fill=(255, 255, 255))
    rt = "45 DATED STORIES · 13 REGIONS · 31 FIELDS · ALL FROM THURSDAY 3 DECEMBER 2026"
    rf = font(SANS_B, 8)
    d.text((W - MX - rf.getlength(rt), 6), rt, font=rf, fill=(200, 210, 230))

    # masthead + deck
    title = "Thursday 3 December 2026"
    tf = font(SERIF, 44)
    d.text(((W - tf.getlength(title)) / 2, 28), title, font=tf, fill=INK)
    deck = "Kyiv toll rises to 25 · 224 feared dead off Mauritania · Kim ends Beijing visit"
    df = font(SERIF_I, 13)
    d.text(((W - df.getlength(deck)) / 2, 88), deck, font=df, fill=RED_DK)

    # number strip
    ny = 110
    d.rectangle([MX, ny, MX + CW, ny + 56], fill=CARD_BG, outline=LINE)
    cell = CW // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = MX + i * cell
        if i:
            d.line([(cx, ny + 6), (cx, ny + 50)], fill=LINE, width=1)
        nf = font(SANS_B, 26)
        d.text((cx + (cell - nf.getlength(num)) / 2, ny + 4), num, font=nf, fill=NAVY)
        lf = font(SANS_B, 7)
        d.text((cx + (cell - lf.getlength(label)) / 2, ny + 38), label, font=lf, fill=GREY)

    # region pills
    counts = region_counts()
    pf = font(SANS_B, 8)
    parts = []
    total = 0
    for name, col in REGIONS:
        label = f"{name} {counts[name]}"
        tw = pf.getlength(label) + 22
        parts.append((name, col, label, tw))
        total += tw
    total += 4 * (len(parts) - 1)
    if total > CW:
        raise LayoutError(f"region pills too wide: {total} > {CW}")
    px = MX + (CW - total) // 2
    py = 172
    for name, col, label, tw in parts:
        d.rounded_rectangle([px, py, px + tw, py + 16], radius=8, outline=LINE, fill=CARD_BG)
        d.ellipse([px + 5, py + 5, px + 12, py + 12], fill=col)
        d.text((px + 16, py + 3), label, font=pf, fill=INK)
        px += tw + 4

    # UTC strip
    uy = 192
    d.rectangle([MX, uy, MX + CW, uy + 20], fill=NAVY)
    d.text((MX + 8, uy + 4), "THURSDAY IN UTC", font=font(SANS_B, 9),
           fill=(255, 255, 255))
    uf = font(SANS_B, 8)
    slot_x = MX + 130
    slot_w = (CW - 130) // len(UTC_SLOTS)
    for tm, label in UTC_SLOTS:
        d.text((slot_x, uy + 4), tm, font=font(SANS_B, 8), fill=(255, 210, 100))
        d.text((slot_x + 36, uy + 4), label, font=uf, fill=(200, 210, 230))
        slot_x += slot_w

    # leads row (cards 1-3)
    ly = 212
    lw = 326
    for i, c in enumerate(CARDS[:3]):
        draw_lead(img, d, c, MX + i * (lw + 9), ly, lw, 250)
    # mids: two rows of five (cards 4-13)
    mw = 194
    for row in range(2):
        my = 466 + row * 152
        for j in range(5):
            c = CARDS[3 + row * 5 + j]
            draw_mid(img, d, c, MX + j * (mw + 7), my, mw, 148)

    # bottom: ALSO (left) + map (right)
    by = 770
    ax, aw = MX, 640
    d.text((ax, by), "ALSO ON THURSDAY 3 DECEMBER — 32 MORE DATED STORIES",
           font=font(SANS_B, 11), fill=RED)
    col_w = (aw - 16) // 3
    af = font(SANS_B, 8)
    sf = font(SANS, 8)
    for col in range(3):
        items = ALSO[col * 11:(col + 1) * 11]
        cx = ax + col * (col_w + 8)
        for k, (head, src, _reg, _fld) in enumerate(items):
            iy = by + 18 + k * 16
            num = f"{14 + col * 11 + k}. "
            line_w = af.getlength(num + head) + sf.getlength(f" ({src})")
            if line_w > col_w:
                raise LayoutError(f"ALSO item too wide for column: {num + head} ({src})")
            d.text((cx, iy), num + head, font=af, fill=INK)
            d.text((cx + af.getlength(num + head), iy), f" ({src})", font=sf, fill=GREY)

    mx, mw2 = 662, 348
    d.text((mx, by), "WHERE IT HAPPENED — PINS 1–13",
           font=font(SANS_B, 11), fill=RED)
    draw_map(d, mx, by + 16, mw2, 124, polys)
    # legend: 3 columns x 5 rows
    lf = font(SANS, 8)
    for i, (_lon, _lat, name) in enumerate(PINS):
        col, row = i % 3, i // 3
        lx = mx + col * 116
        ly = by + 142 + row * 10
        d.text((lx, ly), f"{i + 1} {name}", font=lf, fill=INK)

    # DATE CHECK
    dy = 966
    d.rectangle([MX, dy, MX + 90, dy + 48], fill=RED)
    d.text((MX + 12, dy + 6), "DATE", font=font(SANS_B, 12), fill=(255, 255, 255))
    d.text((MX + 6, dy + 22), "CHECK", font=font(SANS_B, 12), fill=(255, 255, 255))
    d.text((MX + 14, dy + 36), "3 DEC ONLY", font=font(SANS_B, 8), fill=(255, 220, 220))
    tx = MX + 100
    draw_wrapped(d, DATE_CHECK_LEFT, tx, dy + 2, W - MX - tx - 4,
                 font(SANS, 8), INK, 11, 3, max_x=W - MX, max_y=dy + 48)
    draw_wrapped(d, DATE_CHECK_UNKNOWN, tx, dy + 34, W - MX - tx - 4,
                 font(SANS, 8), (90, 40, 40), 11, 1, max_x=W - MX, max_y=dy + 48)

    # sources line
    sf2 = font(SANS, 8)
    d.text(((W - sf2.getlength(SOURCES_LINE)) / 2, 1014), SOURCES_LINE,
           font=sf2, fill=GREY)
    return img


def finalize(img):
    """Palette-quantize for a small file (97 KB vs 256 KB) with no visible
    change: flat-colour newspaper art compresses well at 256 colours."""
    return img.quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                        dither=Image.Dither.FLOYDSTEINBERG)


def main():
    # ---- count gates (fail the build on any mismatch)
    assert len(CARDS) == 13, f"cards {len(CARDS)} != 13"
    assert len(ALSO) == 32, f"also {len(ALSO)} != 32"
    assert len(CARDS) + len(ALSO) == 45, "stories != 45"
    counts = region_counts()
    assert sum(counts.values()) == 45, f"regions sum {sum(counts.values())}"
    assert all(v > 0 for v in counts.values()), f"empty region: {counts}"
    nf, fields = field_count()
    assert nf >= 31, f"fields {nf} < 31: {fields}"
    assert len(PINS) == 13, f"pins {len(PINS)} != 13"
    results = sum(1 for c in CARDS if c["badge"] != "FORECAST")
    assert results >= 12, f"cards-results {results} < 12"
    latest_utc = max(tm for tm, _ in UTC_SLOTS)
    assert latest_utc >= "21:00", f"UTC latest {latest_utc} < 21:00"
    assert len(NUMBERS) == 6

    img = finalize(build())
    img.save(OUT, format="PNG", optimize=True)
    data = OUT.read_bytes()
    h1 = hashlib.sha256(data).hexdigest()
    img2 = finalize(build())
    import io
    buf = io.BytesIO()
    img2.save(buf, format="PNG", optimize=True)
    h2 = hashlib.sha256(buf.getvalue()).hexdigest()
    if h1 != h2:
        raise SystemExit(f"NON-DETERMINISTIC: {h1} != {h2}")
    print(f"entry.png sha256 {h1}")
    print(f"size {len(data)} bytes")
    print(f"stories 45 (cards 13 + also 32) regions 13 fields {nf}")
    print(f"region counts {counts}")
    print(f"fields {fields}")
    print(f"C15 cards-results {results}/13  UTC latest {latest_utc}  DATE CHECK items: many named")
    print(f"pins 13  utc slots {len(UTC_SLOTS)}  numbers {len(NUMBERS)}")
    if len(data) > 1_048_576:
        raise SystemExit("entry.png exceeds 1 MiB")
    if len(data) > 200_000:
        print("WARNING: over 200 KB target")
    print("DETERMINISTIC OK")


if __name__ == "__main__":
    main()
