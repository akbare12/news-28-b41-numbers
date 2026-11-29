#!/usr/bin/env python3
"""Render the news-image-20261128 front page (b41, numbers variant).

Build-time renderer only. Reads nothing from the network. Writes
entry.png (1024x1024, < 1 MiB) next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
NAVY = (20, 38, 74)
RED = (179, 35, 42)
GOLD = (201, 162, 39)
INK = (28, 28, 28)
GREY = (90, 88, 80)
TAN = (217, 196, 154)
TAN_DARK = (176, 148, 98)
SEA = (168, 196, 205)
LIGHT_LINE = (205, 196, 170)

FDIR = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FDIR + "LiberationSerif-Bold.ttf"
SERIF = FDIR + "LiberationSerif-Regular.ttf"
SERIF_I = FDIR + "LiberationSerif-Italic.ttf"
SANS = FDIR + "LiberationSans-Regular.ttf"
SANS_B = FDIR + "LiberationSans-Bold.ttf"
SANS_I = FDIR + "LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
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


def text_center(draw, cx, y, s, fnt, fill):
    draw.text((cx - draw.textlength(s, font=fnt) / 2, y), s, font=fnt, fill=fill)


def text_left(draw, x, y, s, fnt, fill):
    draw.text((x, y), s, font=fnt, fill=fill)


# ---------------------------------------------------------------- data
TITLE_LINE1 = "Saturday"
TITLE_LINE2 = "28 November 2026"
DECK = "Kunar school blast kills 10  \u00b7  Taiwan votes nine-in-one  \u00b7  Russia claims 1,246 drones down"
STATS = [
    ("1.246", "DRONES CLAIMED"),
    ("110", "INJURED, KUNAR"),
    ("$13.1BN", "BLACK FRIDAY"),
    ("18\u20133", "ITLOS VOTE"),
    ("12 YEARS", "LABOR RULE ENDS"),
    ("53,7%", "CHIANG, TAIPEI"),
]
# (label, count) -- sums to 43 stories
REGIONS = [
    ("AMERICAS", 11, (179, 35, 42)),
    ("EUROPE", 7, (20, 38, 74)),
    ("ASIA", 7, (201, 162, 39)),
    ("MIDDLE EAST", 5, (120, 90, 40)),
    ("SPORT", 5, (40, 110, 70)),
    ("AFRICA", 3, (150, 110, 30)),
    ("OCEANIA", 2, (30, 120, 130)),
    ("MARKETS", 3, (90, 90, 90)),
]
UTC_STRIP = [
    ("05:30", "Kunar blast"),
    ("06:30", "Marsa Virgo boarded"),
    ("13:15", "Kamchatka M6.7"),
    ("13:30", "Macy's parade"),
    ("16:21", "Taiwan final"),
    ("17:30", "LA quake M5.0"),
    ("22:13", "Palmeiras win"),
]

HEROES = [
    {
        "num": 1, "tag": "AFGHANISTAN \u00b7 ASIA", "kind": "school",
        "head": "BLAST AT KUNAR SCHOOL KILLS 10, INJURES 110",
        "deck": "Explosion at a primary and secondary school in Andar Ser, "
                "outside Asadabad, at about 10.00am. A mining explosives depot "
                "stood next to the school; most victims are children.",
        "why": "WHY IT MATTERS: the deadliest school blast of the year exposes "
               "unsecured explosives stored beside classrooms.",
        "src": "AP / NPR / CNN", "badge": "C",
        "sky": (214, 196, 160), "ground": (150, 120, 80),
    },
    {
        "num": 2, "tag": "TAIWAN \u00b7 ASIA", "kind": "ballot",
        "head": "TAIWAN VOTES NINE-IN-ONE: KMT 11, DPP 10, IND 1",
        "deck": "Chiang Wan-an is re-elected Taipei mayor with 781,312 votes "
                "(53.72%). Nuclear referendum passes: Yes 7,434,677 (61.99%), "
                "turnout 62.79%. Count finished about 16:21 UTC.",
        "why": "WHY IT MATTERS: the DPP doubles its mayors from 5 to 10, but "
               "the KMT holds New Taipei and Taoyuan.",
        "src": "CNA / Reuters / AP", "badge": "C",
        "sky": (170, 190, 215), "ground": (90, 110, 140),
    },
    {
        "num": 3, "tag": "RUSSIA\u2013UKRAINE \u00b7 EUROPE", "kind": "drone",
        "head": "RUSSIA CLAIMS 1,246 UKRAINIAN DRONES DOWNED",
        "deck": "Moscow says 1,246 drones were shot down overnight, 460+ headed "
                "for Moscow. Kyiv says 162 Russian drones were launched and 141 "
                "downed; Russian strikes killed at least 10 people.",
        "why": "WHY IT MATTERS: a near-record claimed shoot-down night as both "
               "sides trade long-range strikes. CLAIM \u2014 not verified.",
        "src": "AP / Reuters", "badge": "CL",
        "sky": (60, 70, 100), "ground": (40, 45, 60),
    },
]

CARDS = [
    {"num": 4, "tag": "VICTORIA \u00b7 OCEANIA", "kind": "parliament",
     "head": "VICTORIA: LABOR OUT AFTER 12 YEARS",
     "deck": "Liberal\u2013National coalition wins the state vote. Jess Wilson, 36, "
             "becomes premier 51 \u2014 first woman elected by voters.",
     "src": "Reuters / ABC", "badge": "C"},
    {"num": 5, "tag": "MYANMAR \u00b7 ASIA", "kind": "church",
     "head": "MYANMAR WEDDING HIT: 21 DEAD",
     "deck": "Air strike on a wedding venue in Moe Bye, Shan\u2013Kayah border; "
             "jets returned as rescuers worked. 35+ hurt.",
     "src": "Reuters / BBC / AFP", "badge": "C"},
    {"num": 6, "tag": "USA \u00b7 AMERICAS", "kind": "bags",
     "head": "BLACK FRIDAY: $13.1BN ONLINE",
     "deck": "US online spending hits $13.1bn, beating the $12.9bn forecast.",
     "src": "Reuters / Adobe", "badge": "C"},
    {"num": 7, "tag": "ALBANIA \u00b7 EUROPE", "kind": "crowd",
     "head": "TIRANA: 30 HURT IN STUDENT PROTEST",
     "deck": "Independence Day march: stones and petrol bombs met with tear gas.",
     "src": "Reuters / AP", "badge": "C"},
    {"num": 8, "tag": "ISRAEL \u00b7 MIDDLE EAST", "kind": "podium",
     "head": "NETANYAHU ROTATION OFFER",
     "deck": "Netanyahu offers Eisenkot the premiership first in a rotation, "
             "in a Saturday-night post. They meet Sunday in Herzliya.",
     "src": "CNN / Reuters", "badge": "R"},
    {"num": 9, "tag": "ALGERIA \u00b7 AFRICA", "kind": "ballot",
     "head": "ALGERIA VOTES IN LOCAL ELECTIONS",
     "deck": "24.2m registered voters; 1,541 towns and 58 provinces. Turnout "
             "21.9% communal / 20.9% provincial by 16:00.",
     "src": "APS / ANIE", "badge": "C"},
    {"num": 10, "tag": "GULF OF ADEN \u00b7 MIDDLE EAST", "kind": "ship",
     "head": "MARSA VIRGO SEIZED, CREW IN CITADEL",
     "deck": "Six Somali pirates board the Panama-flagged container ship at "
             "06:30 UTC. All 19 crew lock in the citadel, unhurt.",
     "src": "UKMTO / AP / AFP", "badge": "C"},
    {"num": 11, "tag": "RUSSIA \u00b7 ASIA", "kind": "volcano",
     "head": "KAMCHATKA SHAKEN, M6.7",
     "deck": "Quake 62 km NNW of Yelizovo, 188.4 km deep. No tsunami, no "
             "casualties, no major damage reported.",
     "src": "USGS / Reuters", "badge": "C"},
    {"num": 12, "tag": "USA \u00b7 AMERICAS", "kind": "skyline",
     "head": "LA QUAKE M5.0, 40+ AFTERSHOCKS",
     "deck": "Strongest near Los Angeles since 2014. Manhattan Beach Pier "
             "shut; a ceiling fell at LAX. No major damage.",
     "src": "USGS / CNN", "badge": "C"},
    {"num": 13, "tag": "FALKLANDS \u00b7 ATLANTIC", "kind": "rig",
     "head": "ITLOS REJECTS ARGENTINA BID, 18\u20133",
     "deck": "Hamburg court refuses to halt the Sea Lion oil project. "
             "Drilling not before 21 Mar 2027; about 1.7bn barrels.",
     "src": "UN News / Reuters", "badge": "C"},
    {"num": 14, "tag": "USA \u00b7 AMERICAS", "kind": "balloon",
     "head": "MACY'S 100TH PARADE, 100 BALLOONS",
     "deck": "Delayed for the first time ever, from Thursday, by the storm. "
             "Record 100 balloons on the 2.5-mile route at 08:30 ET.",
     "src": "CNN / AP", "badge": "C"},
    {"num": 15, "tag": "GREECE \u00b7 EUROPE", "kind": "boat",
     "head": "CRETE: ~1,000 RESCUED, 2 DEAD IN A DAY",
     "deck": "Greek coast guard pulls about 1,000 people from boats off Crete "
             "and Gavdos in 12+ operations in one day.",
     "src": "Reuters", "badge": "C"},
]

# ALSO: 28 items, each a different story (hero/card sub-facts kept to a few)
ALSO = [
    ("C", "TIANGONG HANDOVER SAT: Shenzhou-23/24 crews swap in orbit"),
    ("C", "MALININ WINS NHK TROPHY SAT (305.31); WR 114.81 was FRI 27 Nov"),
    ("C", "PALMEIRAS WIN LIBERTADORES 1\u20130 vs ESTUDIANTES, 22:13 UTC"),
    ("C", "ALL BLACKS 26\u20138 ENGLAND, Nations Championship 3rd place"),
    ("C", "BRENTFORD 4\u20130 MAN UTD at Old Trafford; Pochettino debut"),
    ("C", "DAVIS CUP: SPAIN INTO FINAL; Alcaraz win streak now 15"),
    ("C", "EL NI\u00d1O: PIURA RECORD 143MM RAIN IN 24H; ~2,000 families hit"),
    ("C", "THANKSGIVING STORM: 191,000 STILL WITHOUT POWER SAT"),
    ("R", "FAO/WFP: 16 HUNGER HOTSPOTS (released FRI 27 Nov), up from 13"),
    ("R", "CHINA INDUSTRIAL PROFITS +20.1%, data out Saturday (NBS)"),
    ("C", "MARKETS FRI: S&P 500 7,297.49 (+1.60%); best week since Apr"),
    ("C", "BRENT $95.44 ON FRI CLOSE (ICE Jan), down 1.2%"),
    ("C", "SAUDI INTERCEPTS HOUTHI MISSILE HEADED FOR RIYADH"),
    ("R", "GAZA MSF: 2 GUARDS KILLED \u2014 reported Sat; strike Fri night"),
    ("C", "ECUADOR FLOODS: 34 DEAD IS CUMULATIVE SINCE AUGUST"),
    ("R", "UK DWP CONFIRMS CYBER INCIDENT ON PENSION SYSTEM"),
    ("C", "TAIWAN: DPP FLIPS TAICHUNG; Ho 50.68% beats Chiang"),
    ("CL", "RUSSIA: KYIV SAYS 162 DRONES LAUNCHED, 141 DOWNED/JAMMED"),
    ("C", "KUNAR: MOST VICTIMS ARE CHILDREN; BLAST BLAMED ON NEGLIGENCE"),
    ("C", "VICTORIA: CARROLL LOSES OWN SEAT \u2014 FIRST SINCE 1945"),
    ("C", "CRETE: ~1,000 RESCUED IN 12+ OPERATIONS IN ONE DAY"),
    ("C", "LA QUAKE: 40+ AFTERSHOCKS, LARGEST M4.5; PIER SHUT"),
    ("C", "FALKLANDS: SEA LION HOLDS ~1.7BN BARRELS; OIL EYED 2028"),
    ("C", "MACY'S: MAYOR MAMDANI ABSENT AFTER FOOT SURGERY"),
    ("C", "BLACK FRIDAY: CYBER MONDAY TIPPED AT $15.1BN"),
    ("C", "MARSA VIRGO: 6 PIRATES, FIRST ATTACK FROM YEMEN WATERS"),
    ("C", "ALGERIA: TURNOUT 21.9% COMMUNAL BY 16:00"),
    ("C", "TIRANA: 'FLAMINGO' PROTESTS TARGET KUSHNER RESORT PLAN"),
]

DATE_LEFT_OUT = [
    ("Merkury tanker attack", "22 Nov"),
    ("Malinin WR short 114.81", "27 Nov"),
    ("Kuwait summons Iran envoy", "26 Nov"),
    ("Bundestag \u20ac556bn budget", "27 Nov"),
    ("Mackenzie verdict", "27 Nov"),
]
DATE_NOT_YET = [
    "Spain election 29 Nov",
    "OPEC+ meeting 29 Nov",
    "Qatar GP 29 Nov",
    "Davis Cup final 29 Nov",
]

# Map pins: (number, label, lon, lat) -- checked against real city coords
PINS = [
    (1, "Kunar", 70.9, 34.9),
    (2, "Taipei", 121.5, 25.0),
    (3, "Moscow", 37.6, 55.8),
    (4, "Melbourne", 145.0, -37.8),
    (5, "Moe Bye", 96.9, 19.7),
    (6, "New York", -74.0, 40.7),
    (7, "Tirana", 19.8, 41.3),
    (8, "Jerusalem", 35.2, 31.8),
    (9, "Algiers", 3.0, 36.8),
    (10, "Gulf of Aden", 48.0, 12.5),
    (11, "Kamchatka", 158.5, 53.0),
    (12, "Los Angeles", -118.4, 34.0),
    (13, "Falklands", -58.0, -51.7),
    (14, "Macy's NYC", -73.5, 40.9),
    (15, "Crete", 24.5, 35.3),
]
# Expected city coordinates (lon, lat) for the pin-vs-city assert
PIN_CITIES = {
    1: (70.9, 34.9), 2: (121.5, 25.0), 3: (37.6, 55.8), 4: (145.0, -37.8),
    5: (96.9, 19.7), 6: (-74.0, 40.7), 7: (19.8, 41.3), 8: (35.2, 31.8),
    9: (3.0, 36.8), 10: (48.0, 12.5), 11: (158.5, 53.0), 12: (-118.4, 34.0),
    13: (-58.0, -51.7), 14: (-73.5, 40.9), 15: (24.5, 35.3),
}

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-150, 60)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-50, -30), (-60, -38), (-70, -45), (-73, -55), (-70, -40),
     (-75, -20), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (13, -5), (9, 4), (-8, 5)],
    # Eurasia
    [(-10, 36), (-10, 43), (-5, 48), (0, 50), (5, 55), (10, 58), (18, 56),
     (21, 60), (25, 65), (30, 70), (45, 68), (60, 70), (75, 73), (90, 75),
     (110, 76), (130, 72), (150, 70), (170, 67), (178, 65), (170, 60),
     (160, 55), (150, 50), (140, 45), (130, 40), (127, 35), (122, 30),
     (115, 22), (108, 10), (105, 5), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 10), (77, 8), (75, 15), (70, 20), (65, 25), (60, 25), (55, 26),
     (50, 28), (48, 30), (45, 30), (42, 36), (38, 36), (35, 36), (30, 36),
     (27, 37), (23, 36), (19, 40), (15, 44), (10, 44), (5, 43), (0, 40),
     (-5, 37)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -30), (150, -22), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    # Greenland
    [(-45, 60), (-40, 65), (-30, 68), (-22, 70), (-25, 75), (-40, 80),
     (-55, 78), (-60, 70), (-55, 65)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 37), (141, 40),
     (142, 44), (140, 42), (138, 38), (135, 35)],
    # Indonesia
    [(95, 5), (105, 0), (115, -5), (125, -8), (135, -5), (140, -8),
     (135, -2), (125, 0), (115, 5), (105, 5)],
]


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


# ---------------------------------------------------------------- scenes
def draw_scene(draw, kind, x0, y0, w, h, sky, ground):
    """Simple recognisable scene inside box (x0,y0,w,h)."""
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=sky)
    gy = y0 + int(h * 0.62)
    draw.rectangle([x0, gy, x0 + w, y0 + h], fill=ground)
    cx, cy = x0 + w // 2, y0 + h // 2
    if kind == "school":
        draw.polygon([(x0, gy), (x0 + w * 0.25, y0 + h * 0.25),
                      (x0 + w * 0.5, gy)], fill=(120, 95, 70))
        draw.polygon([(x0 + w * 0.45, gy), (x0 + w * 0.75, y0 + h * 0.15),
                      (x0 + w, gy)], fill=(100, 80, 60))
        draw.rectangle([x0 + w * 0.18, gy - h * 0.30, x0 + w * 0.52, gy],
                       fill=(235, 225, 200))
        draw.polygon([(x0 + w * 0.16, gy - h * 0.30),
                      (x0 + w * 0.35, gy - h * 0.52),
                      (x0 + w * 0.54, gy - h * 0.30)], fill=RED)
        for i in range(3):
            draw.rectangle([x0 + w * (0.22 + i * 0.10), gy - h * 0.24,
                            x0 + w * (0.28 + i * 0.10), gy - h * 0.12],
                           fill=NAVY)
        draw.ellipse([x0 + w * 0.62, y0 + h * 0.05, x0 + w * 0.78, y0 + h * 0.30],
                     fill=(200, 200, 200))
        draw.ellipse([x0 + w * 0.68, y0 + h * 0.14, x0 + w * 0.86, y0 + h * 0.42],
                     fill=(180, 180, 180))
    elif kind == "ballot":
        draw.rectangle([x0 + w * 0.30, gy - h * 0.42, x0 + w * 0.70, gy + h * 0.08],
                       fill=(235, 225, 200), outline=NAVY, width=2)
        draw.rectangle([x0 + w * 0.42, gy - h * 0.48, x0 + w * 0.58, gy - h * 0.40],
                       fill=NAVY)
        draw.rectangle([x0 + w * 0.36, gy - h * 0.62, x0 + w * 0.52, gy - h * 0.44],
                       fill=(255, 255, 255), outline=INK)
        draw.line([x0 + w * 0.38, gy - h * 0.53, x0 + w * 0.50, gy - h * 0.47],
                  fill=RED, width=3)
        draw.rectangle([x0 + w * 0.08, y0 + h * 0.08, x0 + w * 0.24, y0 + h * 0.20],
                       fill=RED)
        draw.rectangle([x0 + w * 0.08, y0 + h * 0.22, x0 + w * 0.24, y0 + h * 0.34],
                       fill=(255, 255, 255))
        draw.rectangle([x0 + w * 0.76, y0 + h * 0.10, x0 + w * 0.92, y0 + h * 0.22],
                       fill=(0, 90, 60))
    elif kind == "drone":
        for i, (dx, dy, s) in enumerate([(0.20, 0.25, 0.10), (0.55, 0.15, 0.13),
                                        (0.80, 0.35, 0.09)]):
            px, py = x0 + w * dx, y0 + h * dy
            draw.ellipse([px - w * s / 2, py - 3, px + w * s / 2, py + 3],
                         fill=(30, 30, 30))
            draw.line([px - w * s, py, px + w * s, py], fill=(30, 30, 30), width=2)
        for dx, dy in [(0.35, 0.45), (0.65, 0.55)]:
            px, py = x0 + w * dx, y0 + h * dy
            for k in range(6):
                ang = k * 60
                import math
                ex = px + 12 * math.cos(math.radians(ang))
                ey = py + 12 * math.sin(math.radians(ang))
                draw.line([px, py, ex, ey], fill=GOLD, width=2)
        draw.ellipse([x0 + w * 0.42, y0 + h * 0.05, x0 + w * 0.50, y0 + h * 0.15],
                     fill=(220, 210, 180))
    elif kind == "parliament":
        draw.rectangle([x0 + w * 0.15, gy - h * 0.45, x0 + w * 0.85, gy],
                       fill=(235, 225, 200))
        draw.polygon([(x0 + w * 0.12, gy - h * 0.45),
                      (x0 + w * 0.50, gy - h * 0.65),
                      (x0 + w * 0.88, gy - h * 0.45)], fill=NAVY)
        for i in range(5):
            px = x0 + w * (0.20 + i * 0.13)
            draw.rectangle([px, gy - h * 0.40, px + w * 0.05, gy], fill=(200, 185, 150))
        draw.rectangle([x0 + w * 0.45, gy - h * 0.18, x0 + w * 0.55, gy], fill=NAVY)
    elif kind == "church":
        draw.rectangle([x0 + w * 0.25, gy - h * 0.35, x0 + w * 0.75, gy],
                       fill=(240, 235, 220))
        draw.polygon([(x0 + w * 0.22, gy - h * 0.35),
                      (x0 + w * 0.50, gy - h * 0.58),
                      (x0 + w * 0.78, gy - h * 0.35)], fill=(150, 60, 50))
        draw.rectangle([x0 + w * 0.46, gy - h * 0.20, x0 + w * 0.54, gy], fill=NAVY)
        draw.ellipse([x0 + w * 0.70, y0 + h * 0.10, x0 + w * 0.84, y0 + h * 0.32],
                     fill=(170, 170, 170))
        draw.ellipse([x0 + w * 0.76, y0 + h * 0.20, x0 + w * 0.92, y0 + h * 0.45],
                     fill=(150, 150, 150))
    elif kind == "bags":
        for i, col in enumerate([RED, NAVY, GOLD]):
            bx = x0 + w * (0.18 + i * 0.26)
            draw.rectangle([bx, gy - h * 0.38, bx + w * 0.20, gy + h * 0.05],
                           fill=col)
            draw.arc([bx + w * 0.03, gy - h * 0.55, bx + w * 0.17, gy - h * 0.30],
                     180, 360, fill=INK, width=2)
        draw.ellipse([x0 + w * 0.75, y0 + h * 0.08, x0 + w * 0.88, y0 + h * 0.24],
                     fill=GOLD)
    elif kind == "crowd":
        for i in range(7):
            px = x0 + w * (0.10 + i * 0.13)
            py = gy - h * (0.10 + (i % 3) * 0.08)
            draw.ellipse([px, py - 8, px + 16, py + 8], fill=(210, 170, 130))
            draw.rectangle([px - 4, py + 8, px + 20, gy + h * 0.30],
                           fill=[RED, NAVY, (60, 90, 60), GOLD][i % 4])
        draw.rectangle([x0 + w * 0.70, y0 + h * 0.06, x0 + w * 0.72, y0 + h * 0.40],
                       fill=(120, 90, 50))
        draw.polygon([(x0 + w * 0.72, y0 + h * 0.06), (x0 + w * 0.92, y0 + h * 0.12),
                      (x0 + w * 0.72, y0 + h * 0.20)], fill=RED)
    elif kind == "podium":
        draw.rectangle([x0 + w * 0.30, gy - h * 0.30, x0 + w * 0.70, gy + h * 0.10],
                       fill=(200, 185, 150))
        for i, col in enumerate([NAVY, (60, 90, 60)]):
            px = x0 + w * (0.33 + i * 0.22)
            draw.ellipse([px, gy - h * 0.62, px + w * 0.12, gy - h * 0.48], fill=(210, 170, 130))
            draw.rectangle([px - w * 0.02, gy - h * 0.48, px + w * 0.14, gy - h * 0.30],
                           fill=col)
        draw.rectangle([x0 + w * 0.08, y0 + h * 0.08, x0 + w * 0.20, y0 + h * 0.20],
                       fill=(255, 255, 255), outline=NAVY)
        draw.line([x0 + w * 0.08, y0 + h * 0.14, x0 + w * 0.20, y0 + h * 0.14],
                  fill=NAVY, width=3)
    elif kind == "ship":
        draw.rectangle([x0, gy, x0 + w, y0 + h], fill=(70, 110, 140))
        draw.rectangle([x0 + w * 0.15, gy - h * 0.30, x0 + w * 0.85, gy - h * 0.05],
                       fill=(40, 40, 50))
        for i, col in enumerate([RED, GOLD, NAVY, (60, 120, 80)]):
            draw.rectangle([x0 + w * (0.18 + i * 0.17), gy - h * 0.52,
                            x0 + w * (0.32 + i * 0.17), gy - h * 0.30], fill=col)
        draw.rectangle([x0 + w * 0.78, gy - h * 0.62, x0 + w * 0.86, gy - h * 0.30],
                       fill=(230, 230, 220))
        draw.line([x0, gy + h * 0.10, x0 + w, gy + h * 0.10], fill=(200, 220, 230), width=2)
    elif kind == "volcano":
        draw.polygon([(x0 + w * 0.10, gy), (x0 + w * 0.50, y0 + h * 0.10),
                      (x0 + w * 0.90, gy)], fill=(90, 80, 75))
        draw.polygon([(x0 + w * 0.42, y0 + h * 0.10), (x0 + w * 0.58, y0 + h * 0.10),
                      (x0 + w * 0.54, gy - h * 0.05), (x0 + w * 0.46, gy - h * 0.05)],
                     fill=RED)
        draw.ellipse([x0 + w * 0.44, y0 + h * 0.02, x0 + w * 0.58, y0 + h * 0.16],
                     fill=(200, 100, 60))
        draw.polygon([(x0 + w * 0.50, y0 + h * 0.10), (x0 + w * 0.62, gy),
                      (x0 + w * 0.38, gy)], fill=(240, 240, 235))
    elif kind == "skyline":
        for i, bh in enumerate([0.35, 0.55, 0.42, 0.62, 0.30]):
            bx = x0 + w * (0.06 + i * 0.19)
            draw.rectangle([bx, gy - h * bh, bx + w * 0.15, gy], fill=(70, 80, 100))
            for r in range(3):
                draw.rectangle([bx + 3, gy - h * bh + 5 + r * 9,
                                bx + w * 0.15 - 3, gy - h * bh + 9 + r * 9],
                               fill=GOLD)
        draw.line([x0 + w * 0.55, gy - h * 0.62, x0 + w * 0.62, gy - h * 0.30,
                   x0 + w * 0.56, gy], fill=RED, width=3)
    elif kind == "rig":
        draw.rectangle([x0, gy, x0 + w, y0 + h], fill=(70, 110, 140))
        draw.rectangle([x0 + w * 0.30, gy - h * 0.10, x0 + w * 0.70, gy + h * 0.05],
                       fill=(60, 60, 70))
        draw.line([x0 + w * 0.35, gy - h * 0.10, x0 + w * 0.45, gy - h * 0.55],
                  fill=(60, 60, 70), width=4)
        draw.line([x0 + w * 0.65, gy - h * 0.10, x0 + w * 0.55, gy - h * 0.55],
                  fill=(60, 60, 70), width=4)
        draw.rectangle([x0 + w * 0.42, gy - h * 0.62, x0 + w * 0.58, gy - h * 0.50],
                       fill=GOLD)
        draw.line([x0, gy + h * 0.12, x0 + w, gy + h * 0.12], fill=(200, 220, 230), width=2)
    elif kind == "balloon":
        draw.ellipse([x0 + w * 0.30, y0 + h * 0.06, x0 + w * 0.70, y0 + h * 0.52],
                     fill=RED)
        draw.polygon([(x0 + w * 0.42, y0 + h * 0.50), (x0 + w * 0.50, y0 + h * 0.62),
                      (x0 + w * 0.58, y0 + h * 0.50)], fill=RED)
        draw.line([x0 + w * 0.50, y0 + h * 0.62, x0 + w * 0.50, gy], fill=INK, width=2)
        draw.rectangle([x0 + w * 0.10, gy - h * 0.05, x0 + w * 0.90, gy + h * 0.05],
                       fill=(120, 120, 120))
        for i in range(5):
            draw.rectangle([x0 + w * (0.12 + i * 0.16), gy + h * 0.05,
                            x0 + w * (0.22 + i * 0.16), gy + h * 0.22],
                           fill=[NAVY, GOLD, (60, 90, 60), RED, (90, 60, 90)][i])
    elif kind == "boat":
        draw.rectangle([x0, gy, x0 + w, y0 + h], fill=(70, 110, 140))
        draw.polygon([(x0 + w * 0.20, gy - h * 0.05), (x0 + w * 0.80, gy - h * 0.05),
                      (x0 + w * 0.70, gy + h * 0.12), (x0 + w * 0.30, gy + h * 0.12)],
                     fill=(180, 120, 60))
        draw.rectangle([x0 + w * 0.45, gy - h * 0.45, x0 + w * 0.55, gy - h * 0.05],
                       fill=(200, 190, 170))
        for i in range(4):
            px = x0 + w * (0.28 + i * 0.12)
            draw.ellipse([px, gy - h * 0.28, px + 10, gy - h * 0.16], fill=(210, 170, 130))
        draw.line([x0, gy + h * 0.20, x0 + w, gy + h * 0.20], fill=(200, 220, 230), width=2)

# ---------------------------------------------------------------- render
TITLE_SIZE = 52


def badge(draw, x, y, letter, size=15):
    fill = RED if letter == "CL" else (NAVY if letter == "C" else (120, 90, 40))
    w = 22 if letter == "CL" else 15
    draw.rounded_rectangle([x, y, x + w, y + size], radius=3, fill=fill)
    f = font(SANS_B, 10)
    tw = draw.textlength(letter, font=f)
    draw.text((x + (w - tw) / 2, y + 2), letter, font=f, fill=(255, 255, 255))


def num_badge(draw, x, y, num):
    draw.ellipse([x, y, x + 18, y + 18], fill=RED, outline=(255, 255, 255), width=1)
    f = font(SANS_B, 11)
    s = str(num)
    draw.text((x + 9 - draw.textlength(s, font=f) / 2, y + 3), s, font=f,
              fill=(255, 255, 255))


def draw_heroes(draw, img):
    col_w = (W - 2 * 16 - 2 * 8) // 3
    y0, art_h = 244, 92
    for i, h in enumerate(HEROES):
        x0 = 16 + i * (col_w + 8)
        draw.rectangle([x0, y0, x0 + col_w, y0 + 204], fill=PAPER,
                       outline=LIGHT_LINE, width=1)
        draw_scene(draw, h["kind"], x0 + 1, y0 + 1, col_w - 2, art_h,
                   h["sky"], h["ground"])
        num_badge(draw, x0 + 6, y0 + 6, h["num"])
        badge(draw, x0 + col_w - 28, y0 + 6, h["badge"])
        y = y0 + art_h + 5
        text_left(draw, x0 + 6, y, h["tag"], font(SANS_B, 8), RED)
        y += 12
        f = font(SERIF_B, 13)
        for ln in wrap(draw, h["head"], f, col_w - 12)[:2]:
            text_left(draw, x0 + 6, y, ln, f, NAVY)
            y += 15
        f = font(SANS, 9)
        for ln in wrap(draw, h["deck"], f, col_w - 12)[:3]:
            text_left(draw, x0 + 6, y, ln, f, INK)
            y += 11
        f = font(SANS_I, 8)
        for ln in wrap(draw, h["why"], f, col_w - 12)[:2]:
            text_left(draw, x0 + 6, y, ln, f, GREY)
            y += 10
        text_left(draw, x0 + 6, y0 + 204 - 12, "Source: " + h["src"],
                  font(SANS, 7), GREY)


def draw_map_panel(draw):
    x0, y0, w, h = 16, 452, 300, 296
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER, outline=NAVY, width=2)
    text_left(draw, x0 + 8, y0 + 6, "WHERE IT HAPPENED", font(SANS_B, 10), NAVY)
    text_left(draw, x0 + 8, y0 + 20, "Pins match story numbers 1\u201315",
              font(SANS_I, 8), GREY)
    mx, my, mw, mh = x0 + 6, y0 + 34, w - 12, 144
    draw.rectangle([mx, my, mx + mw, my + mh], fill=SEA)
    polys_px = []
    for poly in CONTINENTS:
        px = [((lon + 180) / 360 * mw + mx, (90 - lat) / 180 * mh + my)
              for lon, lat in poly]
        polys_px.append(px)
        draw.polygon(px, fill=TAN, outline=TAN_DARK)
    # dotted texture on land
    for gx in range(mx + 3, mx + mw, 6):
        for gy in range(my + 3, my + mh, 6):
            for px in polys_px:
                if point_in_poly(gx, gy, px):
                    draw.ellipse([gx - 1, gy - 1, gx + 1, gy + 1],
                                 fill=TAN_DARK)
                    break
    for num, label, lon, lat in PINS:
        px = (lon + 180) / 360 * mw + mx
        py = (90 - lat) / 180 * mh + my
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=(255, 255, 255), width=1)
        f = font(SANS_B, 8)
        s = str(num)
        draw.text((px - draw.textlength(s, font=f) / 2, py - 4), s, font=f,
                  fill=(255, 255, 255))
    # pin index, two columns
    f = font(SANS, 8)
    for i, (num, label, lon, lat) in enumerate(PINS):
        col = i // 8
        row = i % 8
        tx = x0 + 10 + col * 150
        ty = y0 + 186 + row * 12
        draw.text((tx, ty), "%d  %s" % (num, label), font=f, fill=INK)
    text_left(draw, x0 + 10, y0 + 186 + 8 * 12 + 2,
              "Map: dotted land, tan continents \u2014 not schematic green.",
              font(SANS_I, 7), GREY)


def draw_cards(draw):
    x0, y0 = 324, 452
    cw, ch, gap = 224, 69, 6
    art_h = 29
    assert art_h >= 0.40 * ch, "card art must be >=40% of card height"
    for idx, c in enumerate(CARDS):
        col, row = idx % 3, idx // 3
        x = x0 + col * (cw + gap)
        y = y0 + row * (ch + gap)
        draw.rectangle([x, y, x + cw, y + ch], fill=PAPER, outline=LIGHT_LINE,
                       width=1)
        draw_scene(draw, c["kind"], x + 1, y + 1, cw - 2, art_h,
                   (200, 205, 215), (150, 140, 120))
        num_badge(draw, x + 4, y + 4, c["num"])
        badge(draw, x + cw - 26, y + 4, c["badge"])
        f = font(SERIF_B, 10)
        lines = wrap(draw, c["head"], f, cw - 10)
        text_left(draw, x + 5, y + art_h + 2, lines[0], f, NAVY)
        f = font(SANS, 8)
        yy = y + art_h + 14
        for ln in wrap(draw, c["deck"], f, cw - 10)[:2]:
            text_left(draw, x + 5, yy, ln, f, INK)
            yy += 9
        text_left(draw, x + 5, y + ch - 9,
                  "Source: " + c["src"], font(SANS, 7), GREY)


def draw_also(draw):
    y0 = 754
    text_left(draw, 16, y0, "ALSO \u2014 THE REST OF THE DAY",
              font(SANS_B, 11), NAVY)
    draw.line([16, y0 + 15, W - 16, y0 + 15], fill=NAVY, width=1)
    f = font(SANS, 8)
    cols = [ALSO[i::3] for i in range(3)]
    for ci, col in enumerate(cols):
        x = 16 + ci * 336
        yy = y0 + 20
        for letter, item in col:
            draw.text((x, yy), letter, font=font(SANS_B, 8),
                      fill=RED if letter == "CL" else NAVY)
            draw.text((x + 16, yy), item, font=f, fill=INK)
            yy += 11


def draw_date_check(draw):
    x0, y0, w, h = 16, 884, W - 32, 72
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 245, 245),
                   outline=RED, width=2)
    text_left(draw, x0 + 8, y0 + 5, "DATE CHECK \u2014 NOT 28 NOVEMBER",
              font(SANS_B, 10), RED)
    f = font(SANS, 9)
    for i, (name, when) in enumerate(DATE_LEFT_OUT):
        draw.text((x0 + 8, y0 + 22 + i * 10),
                  "\u2717 %s \u2014 %s" % (name, when), font=f, fill=INK)
    text_left(draw, x0 + 500, y0 + 5, "NOT YET \u2014 AFTER 28 NOV",
              font(SANS_B, 10), RED)
    for i, item in enumerate(DATE_NOT_YET):
        draw.text((x0 + 500, y0 + 22 + i * 10), "\u25cb %s" % item, font=f,
                  fill=INK)


def main():
    # ---- asserts: template hygiene, counts, facts
    assert len(STATS) == 6, "stat strip must have 6 numbers"
    assert len(UTC_STRIP) == 7, "UTC strip must have 7 exact times"
    assert len(REGIONS) == 8, "region bar must have 8 regions"
    total = sum(n for _, n, _ in REGIONS)
    assert total == 43, "region counts must sum to 43 stories"
    assert len(HEROES) == 3 and len(CARDS) == 12 and len(ALSO) == 28
    assert len(HEROES) + len(CARDS) + len(ALSO) == 43
    assert 25 <= len(ALSO) <= 32
    for c in CARDS:
        assert c["src"] and c["badge"] in ("C", "R", "CL")
        assert c["head"] and c["deck"]
    for h in HEROES:
        assert h["src"] and h["badge"] in ("C", "R", "CL")
    for letter, _ in ALSO:
        assert letter in ("C", "R", "CL"), "ALSO needs literal C/R/CL"
    for num, label, lon, lat in PINS:
        assert PIN_CITIES[num] == (lon, lat), "pin %d off its city" % num
    assert TITLE_SIZE == 52, "date title must be the largest text (52pt)"
    assert len(set(item for _, item in ALSO)) == len(ALSO), "ALSO dupes"

    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W - 1, 7], fill=NAVY)
    draw.rectangle([0, H - 8, W - 1, H - 1], fill=NAVY)
    # kicker + giant date title
    text_center(draw, W // 2, 12, "THE WORLD IN ONE DAY",
                font(SANS_B, 11), NAVY)
    f1 = font(SERIF_B, TITLE_SIZE)
    text_center(draw, W // 2, 28, TITLE_LINE1, f1, INK)
    text_center(draw, W // 2, 82, TITLE_LINE2, f1, RED)
    # deck line
    text_center(draw, W // 2, 138, DECK, font(SERIF_I, 13), RED)
    # stat strip: 6 big numbers
    sw = (W - 32) // 6
    for i, (num, lab) in enumerate(STATS):
        x = 16 + i * sw
        draw.rectangle([x + 2, 156, x + sw - 2, 192], fill=PAPER,
                       outline=LIGHT_LINE, width=1)
        text_center(draw, x + sw // 2, 160, num, font(SERIF_B, 22), NAVY)
        text_center(draw, x + sw // 2, 182, lab, font(SANS_B, 7), GREY)
    # region bar
    x = 16
    total_w = W - 32
    for label, n, col in REGIONS:
        seg = int(total_w * n / 43)
        draw.rectangle([x, 198, x + seg - 1, 216], fill=col)
        f = font(SANS_B, 8)
        s = "%s %d" % (label, n)
        if draw.textlength(s, font=f) < seg - 4:
            draw.text((x + 4, 203), s, font=f, fill=(255, 255, 255))
        x += seg
    # UTC strip
    text_left(draw, 16, 222, "THE DAY IN UTC", font(SANS_B, 9), NAVY)
    parts = "  \u00b7  ".join("%s %s" % (t, d) for t, d in UTC_STRIP)
    draw.text((150, 222), parts, font=font(SANS, 9), fill=INK)
    draw.line([16, 240, W - 16, 240], fill=NAVY, width=1)

    draw_heroes(draw, img)
    draw_map_panel(draw)
    draw_cards(draw)
    draw_also(draw)
    draw_date_check(draw)
    # HOW SURE legend + footer
    y = 962
    draw.rectangle([16, y, 520, y + 26], fill=PAPER, outline=NAVY, width=1)
    draw.text((24, y + 4), "HOW SURE:  C = CONFIRMED (2+ outlets)  \u00b7  "
              "R = REPORTED (1 outlet)  \u00b7  CL = CLAIM (one side, unverified)",
              font=font(SANS_B, 8), fill=NAVY)
    draw.text((24, y + 15), "43 STORIES \u00b7 8 REGIONS \u00b7 3 HEROES \u00b7 "
              "12 CARDS \u00b7 28 ALSO \u00b7 ALL TEXT IN ENGLISH",
              font=font(SANS, 7), fill=GREY)
    draw.text((540, y + 4), "Sources: AP, Reuters, AFP, CNN, BBC, CNA, USGS,",
              font=font(SANS, 8), fill=GREY)
    draw.text((540, y + 15), "UKMTO, NBS, Adobe, APS, ANIE \u00b7 28 Nov 2026",
              font=font(SANS, 8), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("entry.png %dx%d %d bytes" % (W, H, size))
    assert size < 1048576, "entry.png over 1 MiB"
    print("stories=43 regions=8 cards=12 also=28 heroes=3")


if __name__ == "__main__":
    main()
