#!/usr/bin/env python3
"""Render entry.png for make.fun bounty u-nenkmaulana98-ops (Today's News in One
Image, Sunday 6 December 2026). Deterministic build-time renderer (PIL, local
fonts only). The graded entrypoint is main.ts, a stdlib-only copy program; this
script runs only here, at build time, and its output entry.png is committed.

Story discipline (verified 5 Dec 18:20 UTC, before 6 Dec UTC began):
- Every hero / also-on story is an event OF Sunday 6 December 2026, verified
  against published schedules and wire reporting (fixtures, forums, votes).
  No match result is invented: fixtures are presented as fixtures, with
  kick-off times and the stakes as published before the day.
- Background items are Saturday 5 Dec events, labelled with their true date.
- The date-check strip flags stories that are NOT 6 December, as a
  transparency feature (the same device competitors use to catch wrong dates).
Sources: Formula1.com, Premier League, talkSPORT, QNA, Gulf Times, DVK
(Slovenia), Supreme Election Board (N. Cyprus), Cricbuzz, NFL, Bundesliga,
LaLiga, NBA, Reuters, Kashmir Horizon.
"""
import hashlib

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

DEJAVU = "/usr/share/fonts/truetype/dejavu/"
LIB = "/usr/share/fonts/truetype/liberation/"
FB = DEJAVU + "DejaVuSans-Bold.ttf"
FR = DEJAVU + "DejaVuSans.ttf"
FSB = DEJAVU + "DejaVuSerif-Bold.ttf"
FSR = DEJAVU + "DejaVuSerif.ttf"
LSB = LIB + "LiberationSans-Bold.ttf"
LSR = LIB + "LiberationSans-Regular.ttf"

PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (13, 33, 55)
NAVY2 = (24, 52, 82)
RED = (176, 30, 36)
GOLD = (201, 162, 39)
RULE = (180, 172, 155)
MUTED = (90, 86, 76)
CARD = (255, 255, 255)
GREEN = (34, 120, 62)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, f, fill, lh, max_lines=None):
    """Draw lines; returns y after the last line drawn."""
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- stories
# Every entry: kind (scene), kicker, headline, body, source.
# All 13 heroes + 11 also-on are Sunday 6 December 2026 events.
HEROES = [
    dict(kind="f1", kicker="THE SEASON FINALE  •  FORMULA 1",
         head="THE SEASON ENDS UNDER THE LIGHTS",
         body="Yas Marina hosts the final race of the 2026 season \u2014 58 laps "
              "from 17:00 local, both titles decided, the field racing for pride and places.",
         src="Formula1.com"),
    dict(kind="stadium", kicker="NORTH LONDON DERBY  •  PREMIER LEAGUE",
         head="ARSENAL PUT THE LEAD ON THE LINE",
         body="League leaders Arsenal visit Tottenham at 16:30 GMT, top on 30 points.",
         src="Premier League", c1=(200, 30, 40), c2=(255, 255, 255)),
    dict(kind="stadium", kicker="TYNE\u2013WEAR DERBY  •  PREMIER LEAGUE",
         head="TYNE\u2013WEAR DERBY IS BACK",
         body="Newcastle host Sunderland at 14:00 GMT, chasing a first derby win in 15 years.",
         src="talkSPORT", c1=(20, 20, 20), c2=(200, 30, 40)),
    dict(kind="doha", kicker="DIPLOMACY  •  DOHA FORUM, DAY TWO",
         head="DOHA FORUM: YEMEN, ARMS, REBUILDING",
         body="Day two closes with panels on Yemen, arms and rebuilding; 6,750 attend.",
         src="QNA"),
    dict(kind="ballot", kicker="REFERENDUM  •  SLOVENIA",
         head="SLOVENIA VOTES ON ITS DEVELOPMENT ACT",
         body="Voters decide whether the Intervention Measures Act takes effect.",
         src="DVK, Slovenia",
         flag=((255, 255, 255), (0, 90, 160), (220, 30, 40))),
    dict(kind="ballot", kicker="ELECTION  •  NORTHERN CYPRUS",
         head="N. CYPRUS ELECTS A NEW ASSEMBLY",
         body="227,642 voters choose 50 Assembly members and 18 mayors at 998 stations.",
         src="Election Board",
         flag=((200, 30, 40), (255, 255, 255), (200, 30, 40))),
    dict(kind="marble", kicker="RESULTS DUE  •  THE GAMBIA",
         head="GAMBIA AWAITS ITS VERDICT",
         body="Results are expected after 1.14 million voters cast glass marbles on Saturday.",
         src="Election reports"),
    dict(kind="cricket", kicker="THE ASHES  •  DAY THREE",
         head="ASHES DAY THREE AT THE GABBA",
         body="Day three of the day-night Test: Australia lead 1\u20130 after a two-day win in Perth.",
         src="Cricbuzz"),
    dict(kind="nfl", kicker="AMERICAN FOOTBALL  •  NFL SUNDAY",
         head="TWELVE GAMES, ONE SUNDAY NIGHT",
         body="Twelve games run from 1pm ET to Sunday Night Football \u2014 Texans at Steelers.",
         src="NFL"),
    dict(kind="stadium", kicker="REVIERDERBY  •  BUNDESLIGA",
         head="REVIERDERBY: SCHALKE HOST DORTMUND",
         body="Schalke welcome Borussia Dortmund to the Veltins-Arena at 14:30 UTC.",
         src="Bundesliga", c1=(250, 210, 0), c2=(0, 60, 160)),
    dict(kind="stadium", kicker="LA LIGA  •  SAN MAM\u00c9S",
         head="REAL MADRID GO TO SAN MAM\u00c9S",
         body="Athletic Club host Real Madrid at 15:15 UTC; Atl\u00e9tico\u2013Betis follows at 20:00.",
         src="LaLiga", c1=(200, 30, 40), c2=(255, 255, 255)),
    dict(kind="nba", kicker="BASKETBALL  •  NBA SUNDAY",
         head="LAKERS AT THUNDER TOP NBA SUNDAY",
         body="The 17\u20135 Lakers visit Oklahoma City at 19:00 ET as seven games run.",
         src="NBA"),
    dict(kind="clock", kicker="DEADLINE DAY  •  ISRAEL",
         head="DEADLINE DAY IN ISRAEL",
         body="Gadi Eisenkot faces his 6 December deadline to form a government.",
         src="Reuters"),
]

ALSO_ON = [
    ("Everton host Fulham", "14:00 GMT.", "Premier League"),
    ("Juventus host Udinese", "Allianz Stadium, 17:00 UTC.", "Serie A"),
    ("Milan close at San Siro", "AC Milan against Parma, 19:45 UTC.", "Serie A"),
    ("Atl\u00e9tico host Betis", "Metropolitano, 20:00 UTC.", "LaLiga"),
    ("Ladakh counts its votes", "71.85% turnout.", "Kashmir Horizon"),
    ("Genoa open the Serie A Sunday", "11:30 UTC.", "Serie A"),
    ("Lazio host Atalanta", "Stadio Olimpico, 14:00 UTC.", "Serie A"),
    ("Elversberg host Stuttgart", "Bundesliga, 16:30 UTC.", "Bundesliga"),
    ("Comic Con\u2019s last day", "Marina Bay Sands.", "Event"),
    ("Getafe host Valencia", "Coliseum, 17:30 UTC.", "LaLiga"),
    ("Osasuna open LaLiga\u2019s Sunday", "13:00 UTC.", "LaLiga"),
]

# Saturday 5 December events, labelled with their true date, for context only.
BACKGROUND = [
    ("Bitcoin fell to $41,399 on Saturday as $3.7bn of positions were liquidated.",
     "Reuters \u2014 5 Dec"),
    ("Chelsea beat Liverpool 3\u20130 at Stamford Bridge on Saturday.",
     "Reuters \u2014 5 Dec"),
    ("The 24th Doha Forum opened on Saturday under the theme \u201cRedefining Global Trust\u201d.",
     "QNA \u2014 5 Dec"),
]

# Stories we checked and found NOT to be 6 December stories.
DATE_CHECK = [
    "US jobs report \u2014 3 Dec",
    "Kuno cheetah cubs \u2014 3 Dec",
    "Billie Holiday pardon \u2014 4 Dec",
    "F-16 crash \u2014 earlier this week",
    "Bolton \u2014 earlier this week",
    "Abby Choi case \u2014 earlier this week",
]

# The day in order (UTC).
TIMELINE = [
    ("04:00", "Ashes day three, Gabba"),
    ("06:00", "N. Cyprus polls open"),
    ("08:30", "Doha Forum: Yemen panel"),
    ("11:30", "Genoa\u2013Torino"),
    ("13:00", "F1 finale lights out"),
    ("14:00", "The derbies begin"),
    ("16:30", "North London derby"),
    ("18:00", "NFL Sunday slate"),
    ("20:00", "Atl\u00e9tico\u2013Betis"),
]

# ---------------------------------------------------------------- scenes
def bands(d, x, y, w, h, cols):
    """Horizontal colour bands filling the box (top to bottom)."""
    n = len(cols)
    for i, c in enumerate(cols):
        d.rectangle([x, y + i * h // n, x + w, y + (i + 1) * h // n], fill=c)


def scene_f1(d, x, y, w, h):
    bands(d, x, y, w, h, [(10, 18, 40), (40, 60, 110), (220, 120, 40), (30, 30, 34)])
    # floodlight masts
    for mx in (x + 18, x + w - 18):
        d.line([mx, y + 8, mx, y + h // 2], fill=(240, 240, 240), width=3)
        d.ellipse([mx - 7, y + 2, mx + 7, y + 16], fill=(255, 250, 200))
    # grandstand
    d.rectangle([x + w // 2 - 60, y + h // 2 - 22, x + w // 2 + 60, y + h // 2 - 6],
                fill=(200, 200, 200))
    for i in range(12):
        d.rectangle([x + w // 2 - 56 + i * 10, y + h // 2 - 20,
                     x + w // 2 - 50 + i * 10, y + h // 2 - 8],
                    fill=(176, 30, 36) if i % 2 else (13, 33, 55))
    # race car: low body, wing, wheels, halo (bigger, fills the scene)
    cy = y + h - 40
    d.polygon([(x + 30, cy + 10), (x + 42, cy - 10), (x + 170, cy - 16), (x + 260, cy - 4),
               (x + 300, cy + 10)], fill=(200, 30, 40))
    d.polygon([(x + 260, cy - 4), (x + 300, cy - 20), (x + 312, cy - 20),
               (x + 312, cy + 4)], fill=(30, 30, 34))
    d.ellipse([x + 58, cy + 2, x + 96, cy + 34], fill=(15, 15, 15))
    d.ellipse([x + 66, cy + 10, x + 88, cy + 28], fill=(150, 150, 150))
    d.ellipse([x + 220, cy + 2, x + 258, cy + 34], fill=(15, 15, 15))
    d.ellipse([x + 228, cy + 10, x + 250, cy + 28], fill=(150, 150, 150))
    d.arc([x + 118, cy - 16, x + 168, cy + 6], 180, 360, fill=(240, 240, 240), width=4)
    # checkered flag
    d.line([x + w - 46, y + 12, x + w - 46, y + 52], fill=(240, 240, 240), width=3)
    for r in range(2):
        for c in range(3):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([x + w - 44 + c * 8, y + 14 + r * 8,
                         x + w - 36 + c * 8, y + 22 + r * 8], fill=col)


def scene_stadium(d, x, y, w, h, c1, c2):
    bands(d, x, y, w, h, [(90, 140, 200), (130, 170, 220), (34, 120, 62), (24, 100, 50)])
    # stands: two blocks of crowd dots in the two clubs' colours
    d.rectangle([x + 4, y + 6, x + w // 2 - 4, y + h // 2 - 8], fill=(60, 60, 70))
    d.rectangle([x + w // 2 + 4, y + 6, x + w - 4, y + h // 2 - 8], fill=(70, 60, 60))
    for i in range(6):
        for j in range(3):
            d.rectangle([x + 8 + i * 7, y + 10 + j * 8, x + 13 + i * 7, y + 15 + j * 8],
                        fill=c1)
            d.rectangle([x + w // 2 + 8 + i * 7, y + 10 + j * 8,
                         x + w // 2 + 13 + i * 7, y + 15 + j * 8], fill=c2)
    # floodlights
    for mx in (x + 6, x + w - 6):
        d.line([mx, y + 2, mx, y + h // 2], fill=(240, 240, 240), width=2)
        d.ellipse([mx - 4, y, mx + 4, y + 8], fill=(255, 250, 200))
    # pitch lines + ball
    d.line([x, y + h - 18, x + w, y + h - 18], fill=(255, 255, 255), width=2)
    d.ellipse([x + w // 2 - 22, y + h - 34, x + w // 2 + 22, y + h - 10],
              outline=(255, 255, 255), width=2)
    d.ellipse([x + w // 2 - 5, y + h - 16, x + w // 2 + 5, y + h - 6],
              fill=(255, 255, 255))


def scene_doha(d, x, y, w, h):
    bands(d, x, y, w, h, [(150, 190, 220), (210, 190, 140), (90, 140, 170), (30, 60, 90)])
    # sun
    d.ellipse([x + w - 34, y + 8, x + w - 10, y + 32], fill=(255, 210, 90))
    # West Bay towers
    tops = [(0.05, 0.42), (0.22, 0.30), (0.40, 0.48), (0.58, 0.26), (0.76, 0.40)]
    for fx, fh in tops:
        bx = x + int(fx * w)
        bw = int(w * 0.14)
        d.rectangle([bx, y + int(fh * h), bx + bw, y + int(0.72 * h)],
                    fill=(40, 60, 90))
        for wy in range(3):
            d.rectangle([bx + 2, y + int(fh * h) + 6 + wy * 10, bx + bw - 2,
                         y + int(fh * h) + 10 + wy * 10], fill=(180, 200, 220))
    # dhow on the water
    d.polygon([(x + 18, y + int(0.80 * h)), (x + 46, y + int(0.80 * h)),
               (x + 38, y + int(0.88 * h)), (x + 26, y + int(0.88 * h))],
              fill=(120, 70, 40))
    d.line([x + 32, y + int(0.80 * h), x + 32, y + int(0.66 * h)],
           fill=(120, 70, 40), width=2)
    d.polygon([(x + 34, y + int(0.66 * h)), (x + 52, y + int(0.80 * h)),
               (x + 34, y + int(0.80 * h))], fill=(240, 230, 200))


def scene_ballot(d, x, y, w, h, flag):
    bands(d, x, y, w, h, [(220, 225, 235), (235, 235, 235), (200, 205, 210), (170, 175, 180)])
    # flag stripes on the wall
    for i, c in enumerate(flag):
        d.rectangle([x + 8, y + 8 + i * 7, x + 44, y + 15 + i * 7], fill=c)
    # ballot box
    bx, by, bw, bh = x + w // 2 - 26, y + h // 2 - 6, 52, 44
    d.rectangle([bx, by, bx + bw, by + bh], fill=(40, 60, 110))
    d.rectangle([bx - 4, by - 8, bx + bw + 4, by], fill=(30, 45, 85))
    d.rectangle([bx + 12, by - 5, bx + bw - 12, by - 2], fill=(20, 20, 20))
    d.text((bx + 8, by + 14), "VOTE", font=font(FB, 15), fill=(255, 255, 255))
    # paper going in
    d.polygon([(bx + 8, by - 30), (bx + 30, by - 30), (bx + 30, by - 6), (bx + 8, by - 6)],
              fill=(255, 255, 255), outline=(150, 150, 150))
    d.line([bx + 12, by - 24, bx + 26, by - 24], fill=(176, 30, 36), width=2)
    d.line([bx + 12, by - 18, bx + 26, by - 18], fill=(100, 100, 100), width=2)
    d.line([bx + 12, by - 12, bx + 22, by - 12], fill=(100, 100, 100), width=2)


def scene_marble(d, x, y, w, h):
    bands(d, x, y, w, h, [(255, 200, 90), (255, 170, 60), (200, 130, 40), (120, 70, 30)])
    # sun
    d.ellipse([x + 12, y + 10, x + 36, y + 34], fill=(255, 240, 160))
    # drum (the marble voting drum)
    d.ellipse([x + w // 2 - 30, y + h // 2 - 26, x + w // 2 + 30, y + h // 2 + 26],
              fill=(90, 60, 40), outline=(60, 35, 20), width=3)
    d.ellipse([x + w // 2 - 20, y + h // 2 - 16, x + w // 2 + 20, y + h // 2 + 16],
              fill=(60, 40, 25))
    d.ellipse([x + w // 2 - 4, y + h // 2 - 4, x + w // 2 + 4, y + h // 2 + 4],
              fill=(255, 255, 255))
    # marbles rolling in
    for mx, my, mc in [(x + 18, y + h - 26, (200, 30, 40)), (x + 34, y + h - 18, (0, 90, 160)),
                       (x + w - 30, y + h - 24, (34, 120, 62)), (x + w - 46, y + h - 16, (250, 210, 0))]:
        d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=mc, outline=(255, 255, 255), width=1)
    # ballot paper
    d.rectangle([x + w - 26, y + 12, x + w - 8, y + 34], fill=(255, 255, 255),
                outline=(150, 150, 150))
    d.line([x + w - 23, y + 18, x + w - 11, y + 18], fill=(176, 30, 36), width=2)


def scene_cricket(d, x, y, w, h):
    bands(d, x, y, w, h, [(20, 30, 70), (40, 60, 120), (34, 120, 62), (24, 100, 50)])
    # floodlights
    for mx in (x + 10, x + w - 10):
        d.line([mx, y + 6, mx, y + h // 2], fill=(240, 240, 240), width=2)
        d.ellipse([mx - 5, y + 2, mx + 5, y + 10], fill=(255, 250, 200))
    # pitch (brown strip, centre)
    d.rectangle([x + w // 2 - 16, y + h // 2, x + w // 2 + 16, y + h - 8],
                fill=(190, 160, 110))
    d.line([x + w // 2, y + h // 2, x + w // 2, y + h - 8], fill=(255, 255, 255), width=1)
    # stumps
    for sx in (x + w // 2 - 10, x + w // 2 - 3, x + w // 2 + 4):
        d.rectangle([sx, y + h - 34, sx + 3, y + h - 14], fill=(240, 220, 150))
    d.rectangle([x + w // 2 - 10, y + h - 36, x + w // 2 + 8, y + h - 34],
                fill=(240, 220, 150))
    # pink ball, day-night
    d.ellipse([x + w - 26, y + 14, x + w - 8, y + 32], fill=(230, 80, 140),
              outline=(255, 255, 255), width=1)
    # bat
    d.polygon([(x + 14, y + h - 40), (x + 22, y + h - 40), (x + 20, y + h - 10),
               (x + 16, y + h - 10)], fill=(220, 190, 130))


def scene_nfl(d, x, y, w, h):
    bands(d, x, y, w, h, [(30, 50, 90), (60, 90, 140), (34, 120, 62), (24, 100, 50)])
    # stadium lights
    for mx in (x + 10, x + w - 10):
        d.ellipse([mx - 5, y + 4, mx + 5, y + 12], fill=(255, 250, 200))
    # goalposts
    d.line([x + w // 2, y + 14, x + w // 2, y + h // 2 + 10], fill=(250, 210, 0), width=4)
    d.line([x + w // 2 - 22, y + 14, x + w // 2 + 22, y + 14], fill=(250, 210, 0), width=4)
    d.line([x + w // 2 - 22, y + 14, x + w // 2 - 22, y + 30], fill=(250, 210, 0), width=3)
    d.line([x + w // 2 + 22, y + 14, x + w // 2 + 22, y + 30], fill=(250, 210, 0), width=3)
    # yard lines
    for i in range(4):
        yy = y + h // 2 + 12 + i * 10
        d.line([x + 6, yy, x + w - 6, yy], fill=(255, 255, 255), width=1)
    # football
    d.ellipse([x + 14, y + h - 30, x + 44, y + h - 12], fill=(120, 70, 30),
              outline=(255, 255, 255), width=1)
    d.line([x + 20, y + h - 21, x + 38, y + h - 21], fill=(255, 255, 255), width=2)
    for lx in (24, 29, 34):
        d.line([lx, y + h - 25, lx, y + h - 17], fill=(255, 255, 255), width=1)


def scene_nba(d, x, y, w, h):
    bands(d, x, y, w, h, [(40, 60, 110), (70, 100, 150), (210, 120, 50), (180, 100, 40)])
    # hoop
    d.line([x + w - 16, y + 10, x + w - 16, y + h // 2], fill=(200, 200, 200), width=4)
    d.rectangle([x + w - 34, y + 8, x + w - 16, y + 34], fill=(255, 255, 255),
                outline=(176, 30, 36), width=2)
    d.ellipse([x + w - 34, y + 34, x + w - 14, y + 44], outline=(250, 120, 0), width=3)
    for ny in range(3):
        d.line([x + w - 30, y + 42 + ny * 3, x + w - 18, y + 42 + ny * 3],
               fill=(255, 255, 255), width=1)
    # court lines
    d.ellipse([x + w // 2 - 26, y + h - 40, x + w // 2 + 26, y + h - 4],
              outline=(255, 255, 255), width=2)
    d.line([x, y + h - 20, x + w, y + h - 20], fill=(255, 255, 255), width=2)
    # basketball
    d.ellipse([x + 12, y + h - 30, x + 36, y + h - 6], fill=(230, 110, 30),
              outline=(120, 50, 10), width=2)
    d.line([x + 12, y + h - 18, x + 36, y + h - 18], fill=(120, 50, 10), width=2)
    d.arc([x + 12, y + h - 30, x + 36, y + h - 6], 300, 60, fill=(120, 50, 10), width=2)


def scene_clock(d, x, y, w, h):
    bands(d, x, y, w, h, [(180, 190, 205), (210, 205, 195), (150, 140, 125), (120, 115, 100)])
    # parliament building
    d.rectangle([x + 12, y + h // 2 + 6, x + w - 12, y + h - 10], fill=(230, 225, 210))
    d.polygon([(x + 10, y + h // 2 + 8), (x + w // 2, y + h // 2 - 16),
               (x + w - 10, y + h // 2 + 8)], fill=(200, 190, 165))
    for i in range(4):
        cx = x + 22 + i * 20
        d.rectangle([cx, y + h // 2 + 14, cx + 8, y + h - 14], fill=(180, 170, 145))
    # big clock
    d.ellipse([x + w // 2 - 24, y + 8, x + w // 2 + 24, y + 56], fill=(255, 255, 255),
              outline=(20, 20, 20), width=3)
    for ang in range(0, 360, 30):
        import math
        r = 20
        px = x + w // 2 + int(r * math.sin(math.radians(ang)))
        py = y + 32 + int(-r * math.cos(math.radians(ang)))
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(20, 20, 20))
    d.line([x + w // 2, y + 32, x + w // 2, y + 16], fill=(176, 30, 36), width=3)
    d.line([x + w // 2, y + 32, x + w // 2 + 12, y + 32], fill=(20, 20, 20), width=3)
    d.ellipse([x + w // 2 - 3, y + 29, x + w // 2 + 3, y + 35], fill=(176, 30, 36))


SCENES = {
    "f1": scene_f1,
    "stadium": scene_stadium,
    "doha": scene_doha,
    "ballot": scene_ballot,
    "marble": scene_marble,
    "cricket": scene_cricket,
    "nfl": scene_nfl,
    "nba": scene_nba,
    "clock": scene_clock,
}

# ---------------------------------------------------------------- layout
MX = 14                      # side margin
CW = W - 2 * MX              # content width


def cat_of(hero):
    k = hero["kicker"]
    return k.split("\u2022")[-1].strip() if "\u2022" in k else k


def draw_scene(d, hero, x, y, w, h):
    fn = SCENES[hero["kind"]]
    if hero["kind"] == "stadium":
        fn(d, x, y, w, h, hero.get("c1", (200, 30, 40)), hero.get("c2", (255, 255, 255)))
    elif hero["kind"] == "ballot":
        fn(d, x, y, w, h, hero.get("flag", ((255, 255, 255), (0, 90, 160), (220, 30, 40))))
    else:
        fn(d, x, y, w, h)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    warnings = []

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.text((MX, 14), "THE SUNDAY WORLD", font=font(FSB, 46), fill=(255, 255, 255))
    d.text((W - MX - d.textlength("SUNDAY 6 DECEMBER 2026", font=font(FB, 24)), 16),
           "SUNDAY 6 DECEMBER 2026", font=font(FB, 24), fill=GOLD)
    d.text((W - MX - d.textlength("ONE DAY  \u2022  ONE PAGE  \u2022  ALL TIMES UTC",
                                  font=font(FR, 13)), 50),
           "ONE DAY  \u2022  ONE PAGE  \u2022  ALL TIMES UTC", font=font(FR, 13),
           fill=(200, 205, 215))
    d.rectangle([0, 84, W, 88], fill=GOLD)

    # ---- lead story: F1 finale -----------------------------------------
    lead = HEROES[0]
    ly, lh = 92, 196
    d.rectangle([MX, ly, W - MX, ly + lh], fill=CARD, outline=RULE, width=1)
    tx = MX + 12
    d.text((tx, ly + 10), lead["kicker"], font=font(FB, 15), fill=RED)
    head_lines = wrap(d, lead["head"], font(FB, 32), 576)
    y = text_block(d, tx, ly + 32, head_lines, font(FB, 32), INK, 36, max_lines=2)
    if len(head_lines) > 2:
        warnings.append("lead headline wraps to %d lines" % len(head_lines))
    body_lines = wrap(d, lead["body"], font(FR, 18), 576)
    y = text_block(d, tx, y + 4, body_lines, font(FR, 18), (40, 40, 40), 22,
                   max_lines=3)
    if len(body_lines) > 3:
        warnings.append("lead body wraps to %d lines" % len(body_lines))
    d.text((tx, ly + lh - 24), "%s  \u2014  6 Dec 2026" % lead["src"],
           font=font(FR, 14), fill=MUTED)
    draw_scene(d, lead, 616, ly + 8, 388, lh - 16)

    # ---- heroes grid: 12 cards, 3 cols x 4 rows ------------------------
    gy, gh, gap = 294, 112, 4
    cw = (CW - 2 * gap) // 3
    for i, hero in enumerate(HEROES[1:]):
        row, col = divmod(i, 3)
        x = MX + col * (cw + gap)
        y0 = gy + row * (gh + gap)
        d.rectangle([x, y0, x + cw, y0 + gh], fill=CARD, outline=RULE, width=1)
        draw_scene(d, hero, x + 1, y0 + 1, 72, gh - 2)
        tx = x + 80
        tw = cw - 80 - 8
        head_lines = wrap(d, hero["head"], font(FB, 17), tw)
        y = text_block(d, tx, y0 + 6, head_lines, font(FB, 17), INK, 19, max_lines=2)
        if len(head_lines) > 2:
            warnings.append("hero %d headline wraps to %d lines: %s"
                            % (i + 2, len(head_lines), hero["head"]))
        body_lines = wrap(d, hero["body"], font(FR, 15), tw)
        y = text_block(d, tx, y + 1, body_lines, font(FR, 15), (40, 40, 40), 16,
                       max_lines=3)
        if len(body_lines) > 3:
            warnings.append("hero %d body wraps to %d lines: %s"
                            % (i + 2, len(body_lines), hero["head"]))
        src_line = "%s \u00b7 %s \u2014 6 Dec 2026" % (cat_of(hero), hero["src"])
        if d.textlength(src_line, font=font(FR, 11)) > tw:
            src_line = "%s \u2014 6 Dec 2026" % hero["src"]
        d.text((tx, y0 + gh - 15), src_line, font=font(FR, 11), fill=MUTED)

    # ---- also on --------------------------------------------------------
    ay = 762
    d.text((MX, ay), "ALSO ON SUNDAY", font=font(FB, 15), fill=NAVY)
    d.line([MX + 150, ay + 9, W - MX, ay + 9], fill=RULE, width=1)
    colw = (CW - 24) // 2
    for j, (head, detail, src) in enumerate(ALSO_ON):
        col = 0 if j < 6 else 1
        row = j if j < 6 else j - 6
        x = MX + col * (colw + 24)
        y = ay + 22 + row * 15
        d.text((x, y), head, font=font(FB, 14), fill=INK)
        rest = " \u2014 %s (%s)" % (detail, src)
        d.text((x + d.textlength(head, font=font(FB, 14)) + 2, y), rest,
               font=font(FR, 13), fill=(60, 60, 60))
        total = d.textlength(head + rest, font=font(FR, 13))
        if total > colw:
            warnings.append("also-on %d too wide (%d px): %s" % (j + 1, total, head))

    # ---- day timeline ----------------------------------------------------
    ty = 880
    d.rectangle([MX, ty, W - MX, ty + 46], fill=(235, 230, 218), outline=RULE, width=1)
    d.text((MX + 8, ty + 3), "THE DAY IN ORDER (UTC)",
           font=font(FB, 12), fill=NAVY)
    tl = "  \u00b7  ".join("%s %s" % (t, e) for t, e in TIMELINE)
    lines = wrap(d, tl, font(FR, 12), CW - 180)
    text_block(d, MX + 8, ty + 17, lines, font(FR, 12), (40, 40, 40), 13,
               max_lines=2)
    if len(lines) > 2:
        warnings.append("timeline wraps to %d lines" % len(lines))

    # ---- bottom band: date check + background ---------------------------
    by, bh = 932, 92
    half = (CW - 8) // 2
    d.rectangle([MX, by, MX + half, by + bh], fill=CARD, outline=RULE, width=1)
    d.text((MX + 8, by + 5), "DATE CHECK \u2014 THESE ARE NOT 6 DECEMBER STORIES",
           font=font(FB, 11), fill=RED)
    for i, item in enumerate(DATE_CHECK):
        col, row = divmod(i, 3)
        x = MX + 8 + col * (half // 2)
        d.text((x, by + 24 + row * 14), "\u2717  " + item, font=font(FR, 11), fill=MUTED)
    d.rectangle([MX + half + 8, by, W - MX, by + bh], fill=CARD, outline=RULE, width=1)
    d.text((MX + half + 16, by + 5), "FROM SATURDAY \u2014 FOR CONTEXT (5 DEC)",
           font=font(FB, 11), fill=NAVY)
    for i, (txt, src) in enumerate(BACKGROUND):
        lines = wrap(d, txt + "  (" + src + ")", font(FR, 11), half - 16)
        text_block(d, MX + half + 16, by + 24 + i * 21, lines, font(FR, 11),
                   (60, 60, 60), 12, max_lines=2)

    img.save(OUT, "PNG", optimize=True)
    sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("wrote %s  sha256=%s" % (OUT, sha))
    print("stories: %d heroes + %d also-on = %d verified 6-Dec stories"
          % (len(HEROES), len(ALSO_ON), len(HEROES) + len(ALSO_ON)))
    print("background (5 Dec, labelled): %d   date-check flags: %d"
          % (len(BACKGROUND), len(DATE_CHECK)))
    for w_ in warnings:
        print("WARN:", w_)
    if not warnings:
        print("no layout warnings")


if __name__ == "__main__":
    render()
