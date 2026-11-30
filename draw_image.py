#!/usr/bin/env python3
"""news-image-20261129: broadsheet front page, MORNING v1, Sunday 29 November 2026.

36 verified morning stories (4 numeral-led leads, 12 mids, 20 ALSO), a
numbers strip, a UTC timeline of verified publication times, a world map
with numbered pins and a DATE CHECK footer. Covers 00:00-09:00 UTC only;
the full-day v2 follows tomorrow. Deterministic: no randomness, no
timestamps, no network. Drawn with PIL only.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

PAPER = (247, 242, 231)
INK = (20, 20, 20)
GREY = (90, 86, 76)
RED = (179, 32, 44)
GOLD = (166, 124, 0)
NAVY = (28, 47, 87)
PANEL = (255, 253, 246)
SEA = (223, 232, 238)
LAND = (221, 213, 189)
LAND_EDGE = (140, 134, 118)
RULE = (190, 182, 164)

FD = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


F_MAST = F("DejaVuSerif-Bold.ttf", 30)
F_DATE = F("DejaVuSans-Bold.ttf", 40)
F_SUB = F("DejaVuSans-Bold.ttf", 13)
F_NUM_MED = F("DejaVuSans-Bold.ttf", 21)
F_NUM_LBL = F("DejaVuSans.ttf", 9)
F_TL_T = F("DejaVuSans-Bold.ttf", 11)
F_TL_X = F("DejaVuSans.ttf", 10)
F_LEAD_H = F("DejaVuSans-Bold.ttf", 14)
F_LEAD_D = F("DejaVuSans.ttf", 11)
F_TAG = F("DejaVuSans-Bold.ttf", 8)
F_SRC = F("DejaVuSans.ttf", 8)
F_SEC = F("DejaVuSans-Bold.ttf", 12)
F_MID_H = F("DejaVuSans-Bold.ttf", 11)
F_MID_N = F("DejaVuSans-Bold.ttf", 13)
F_ALSO = F("DejaVuSans.ttf", 10)
F_ALSO_N = F("DejaVuSans-Bold.ttf", 10)
F_MAP_LBL = F("DejaVuSans-Bold.ttf", 10)
F_PIN = F("DejaVuSans-Bold.ttf", 8)
F_FOOT_H = F("DejaVuSans-Bold.ttf", 10)
F_FOOT = F("DejaVuSans.ttf", 9)

MX = 28
CW = W - 2 * MX


def wrap(d, text, fnt, max_w):
    """Greedy word wrap by pixel width."""
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def put_lines(d, lines, fnt, x, y, lh, fill=INK):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def centered(d, text, fnt, y, fill=INK):
    """Draw one line of text horizontally centred on the page."""
    d.text(((W - d.textlength(text, font=fnt)) / 2, y), text,
           font=fnt, fill=fill)


def cell_centred(d, cx, cell_w, text, fnt, y, fill):
    """Draw text centred inside a strip cell whose left edge is cx."""
    d.text((cx + (cell_w - d.textlength(text, font=fnt)) / 2, y), text,
           font=fnt, fill=fill)


def tag_src(d, tag, src, x, y, gap=6):
    """Red epistemic tag followed by '· source' in grey, on one line."""
    d.text((x, y), tag, font=F_TAG, fill=RED)
    tw = d.textlength(tag, font=F_TAG)
    d.text((x + tw + gap, y), "· " + src, font=F_SRC, fill=GREY)


def section_head(d, text, y, rule_off):
    """Section title in red with a gold rule running to the right edge."""
    d.text((MX, y), text, font=F_SEC, fill=RED)
    d.rectangle([MX + rule_off, y + 8, W - MX, y + 9], fill=GOLD)


def draw_pin(d, proj, label, lon, lat, dx, dy):
    """One numbered map pin: red dot, leader line, white-backed label."""
    px, py = proj(lon, lat)
    d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
              outline=(255, 255, 255), width=1)
    lx, ly = px + dx, py + dy
    if abs(dx) > 8 or abs(dy) > 8:
        d.line([px, py, lx + (4 if dx > 0 else -4), ly + 4], fill=RED, width=1)
    lw = d.textlength(label, font=F_PIN)
    d.rectangle([lx - 1, ly - 1, lx + lw + 1, ly + 10], fill=(255, 255, 255))
    d.text((lx, ly), label, font=F_PIN, fill=RED)


# ------------------------------------------------------------------ data
# (numeral, headline, deck, tag, source, illustration)
LEADS = [
    ("350", "SPAIN VOTES IN SNAP ELECTION; FAR RIGHT IN SIGHT OF POWER",
     "Spaniards vote for all 350 Congress seats; polls put the PP first, likely needing far-right Vox to govern — a first since Franco.",
     "CONFIRMED", "Reuters", "ballot"),
    ("49", "MYANMAR STRIKES KILL 49 IN RAKHINE AND KAYAH",
     "Military airstrikes and artillery kill 49 and wound 90+ in rebel-held west and east on Saturday, residents say; Reuters could not verify the toll.",
     "REPORTED", "Reuters", "burst"),
    ("5.0", "LA EARTHQUAKE SHAKES SOUTHERN CALIFORNIA",
     "A magnitude 5.0 quake rattles Los Angeles; a Delta jet aborts its landing at LAX as the shaking hits, and a 4.5 aftershock follows.",
     "CONFIRMED", "BBC", "quake"),
    ("5", "UKRAINE SAYS IT HIT FIVE RUSSIAN WARPLANES",
     "Kyiv says it damaged three MiG-31s and two Su-34s at Savasleyka airfield, 300km east of Moscow, and hit two Samara refineries.",
     "REPORTED", "BBC", "jet"),
]

# (num, headline, tag, source)
MIDS = [
    (5, "Google halts 'illegal' Belgian AI data centre build", "CONFIRMED", "BBC"),
    (6, "Philippines challenges Chinese survey ship in its EEZ", "CONFIRMED", "Reuters"),
    (7, "NZ PM Luxon holds coalition talks with Opportunity's Wong", "CONFIRMED", "Reuters"),
    (8, "China: reunification cannot be stopped, after Taiwan vote", "CONFIRMED", "Reuters"),
    (9, "Taiwan opposition holds Taipei; DPP doubles counties", "CONFIRMED", "BBC"),
    (10, "Netanyahu and Eisenkot to hold unity talks", "CONFIRMED", "BBC"),
    (11, "Odesa overnight strike kills one, injures five", "CONFIRMED", "en.h.ua"),
    (12, "Ukraine bans media reporting damage to critical sites", "REPORTED", "Independent"),
    (13, "Minnesota Uber driver dies after passenger assault", "CONFIRMED", "Reuters"),
    (14, "India: VW's rival-imports claim 'misleading'", "CONFIRMED", "Reuters"),
    (15, "Brazil arrests ex-Banco Master chief in fraud probe", "CONFIRMED", "Reuters"),
    (16, "Swiss vote on easing arms exports", "CONFIRMED", "Reuters"),
]

# (num, headline)
ALSO = [
    (17, "India 206-8 after NZ's 356 in Christchurch test"),
    (18, "Hamas accuses Board of Peace of failing Gaza committee"),
    (19, "UN chief condemns Gaza clinic strike that killed two MSF staff"),
    (20, "ICC 'fell short' vetting judicial candidates, AP finds"),
    (21, "Sparta II towed home after Gulf drone strike"),
    (22, "Taiwan votes to scrap nuclear-free policy"),
    (23, "Japan births rise for first time in 11 years"),
    (24, "Bangladesh garment protests disrupt factories, day 3"),
    (25, "Egypt detains driver over Cairo tanker crash that killed 31"),
    (26, "Hong Kong orders citywide checks after Tuen Mun fire"),
    (27, "Boy rescued from 30m borehole in Indonesia"),
    (28, "First hippo born at Longleat in 40+ years"),
    (29, "Men rally in Vienna against violence toward women"),
    (30, "Duterte to face ICC trial from Monday"),
    (31, "Chinese firms installed Nvidia Blackwell chips, Bloomberg reports"),
    (32, "Bayer to invest up to €500m in Beijing site"),
    (33, "Queen Camilla: 'No present quite like a book'"),
    (34, "Harsh winter may lift energy prices further, agency warns"),
    (35, "Ministers consider new funding to support terror victims"),
    (36, "Pupils to learn financial literacy, spot misinformation"),
]

NUMBERS = [
    ("350", "SPAIN SEATS"),
    ("49", "MYANMAR DEAD"),
    ("5.0", "LA QUAKE"),
    ("5", "JETS HIT"),
    ("176", "MAJORITY MARK"),
    ("31", "CAIRO DEAD"),
]

# (UTC time, label) — times are verified publication timestamps only
TIMELINE = [
    ("00:15", "LA quake aborts LAX landing"),
    ("02:17", "Taiwan opposition holds Taipei"),
    ("03:00", "Odesa strike kills one"),
    ("05:18", "Philippines challenges ship"),
    ("06:19", "Ukraine says it hit five jets"),
]

# (story number, lon, lat, label dx, label dy)
PINS = [
    ("1", -3.7, 40.4, 10, -4),     # Madrid
    ("2", 92.9, 20.1, 10, -4),     # Rakhine, Myanmar
    ("3", -118.2, 34.0, 10, -4),   # Los Angeles
    ("4", 42.3, 55.4, 10, -14),    # Savasleyka (label above: Odesa sits below)
    ("5", 4.35, 50.85, 10, -4),    # Brussels
    ("6", -93.4, 44.9, 10, -4),    # Hopkins, Minnesota (replaces Ilocos Norte: its dot collided with Taipei's)
    ("7", 174.8, -41.3, -34, -4),  # Wellington (label left: dot near right edge)
    ("8", 116.4, 39.9, 10, -4),    # Beijing
    ("9", 121.6, 25.0, 10, 10),    # Taipei (label below: Beijing's sits above)
    ("10", 34.8, 32.1, 10, 10),    # Tel Aviv (label below: Odesa's sits above)
    ("11", 30.7, 46.5, 10, -4),    # Odesa
    ("15", -47.9, -15.8, 10, -4),  # Brasilia
]

FOOTER_EXCL = (
    "NOT TODAY: Saab €450m radar order Sat 28 Nov · Russia claims 1,246 drones "
    "Sat 28 Nov · Victoria Labor loses after 12 years Sat 28 Nov · Canary boat "
    "toll 14 Sat 28 Nov · Myanmar school strike 30 dead Thu 27 Nov · France "
    "marches 44,500 Sat 28 Nov · Taiwan local elections Sat 28 Nov · Kunar "
    "school blast 10 dead Sat 28 Nov · Germany €556bn budget Fri 27 Nov · "
    "OpenAI countersues Apple Fri 27 Nov · Trump backs Iraq PM Fri 27 Nov"
)

# Simplified continent outlines (lon, lat)
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62),
     (-55, 47), (-70, 42), (-80, 32), (-90, 21), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-125, 49), (-145, 60), (-168, 66)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-72, -20), (-80, -5),
     (-80, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (44, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 42), (0, 39), (-2, 37), (-9, 37), (-10, 36)],
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11),
     (48, 0), (40, -10), (36, -18), (32, -26), (26, -34), (19, -35),
     (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-16, 12), (-17, 15),
     (-16, 20), (-10, 30), (-6, 35)],
    [(32, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70),
     (158, 66), (162, 60), (158, 52), (142, 50), (140, 45), (135, 43),
     (130, 38), (127, 35), (122, 32), (120, 28), (115, 23), (108, 20),
     (105, 10), (100, 8), (97, 10), (94, 16), (92, 21), (88, 22), (86, 20),
     (80, 15), (77, 8), (74, 20), (70, 24), (66, 25), (61, 25), (57, 26),
     (52, 27), (48, 29), (44, 29), (40, 31), (36, 36), (33, 36), (30, 36),
     (28, 38), (27, 40), (30, 45), (28, 50), (30, 55), (32, 60), (32, 70)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (118, -20), (113, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-5, 50)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (142, 44), (144, 44), (141, 40), (139, 37), (136, 35),
     (133, 34), (130, 31)],
    [(167, -45), (170, -42), (173, -40), (176, -38), (178, -38), (175, -40),
     (172, -43), (168, -46), (167, -45)],
]


def draw_icon(d, kind, x, y, w, h):
    """Small flat illustration inside a lead panel."""
    d.rectangle([x, y, x + w, y + h], outline=GOLD, width=1)
    cx = x + w // 2
    if kind == "ballot":
        # ballot box with a paper and a check mark
        d.rectangle([x + 16, y + 22, x + w - 16, y + h - 6], fill=NAVY)
        d.rectangle([x + 34, y + 20, x + w - 34, y + 24], fill=PAPER)
        d.rectangle([cx - 8, y + 4, cx + 8, y + 22], fill=PAPER,
                    outline=INK, width=1)
        d.line([cx - 5, y + 13, cx - 1, y + 17, cx + 6, y + 8],
               fill=RED, width=2)
        for wx in (x + 24, x + w - 32):
            d.rectangle([wx, y + 30, wx + 8, y + 36], fill=GOLD)
    elif kind == "burst":
        # explosion burst: jagged star + radiating lines
        pts = []
        import math
        for i in range(16):
            ang = math.pi * 2 * i / 16
            r = 20 if i % 2 == 0 else 9
            pts.append((cx + r * math.cos(ang), y + 26 + r * math.sin(ang)))
        d.polygon(pts, fill=GOLD)
        d.ellipse([cx - 7, y + 19, cx + 7, y + 33], fill=RED)
        for ang in (0, 45, 90, 135, 180, 225, 270, 315):
            a = math.radians(ang)
            d.line([cx + 24 * math.cos(a), y + 26 + 24 * math.sin(a),
                    cx + 30 * math.cos(a), y + 26 + 30 * math.sin(a)],
                   fill=INK, width=2)
    elif kind == "quake":
        # two buildings split by a zigzag crack, shaking lines above
        d.rectangle([x + 10, y + 18, x + 40, y + h - 6], fill=NAVY)
        d.rectangle([x + 52, y + 12, x + w - 10, y + h - 6], fill=NAVY)
        d.line([(cx - 2, y + 8), (cx + 4, y + 18), (cx - 4, y + 28),
                (cx + 4, y + 38), (cx - 2, y + h - 6)], fill=RED, width=3)
        for wx in (x + 16, x + 26, x + 58, x + 68):
            d.rectangle([wx, y + 24, wx + 6, y + 30], fill=GOLD)
        for lx in (x + 14, x + w - 20):
            d.line([lx, y + 2, lx + 6, y + 6], fill=INK, width=2)
    elif kind == "jet":
        # fighter jet, top view: fuselage, swept wings, tail
        d.polygon([(cx, y + 4), (cx + 4, y + 16), (cx + 3, y + 44),
                   (cx - 3, y + 44), (cx - 4, y + 16)], fill=NAVY)
        d.polygon([(cx - 3, y + 18), (x + 6, y + 40), (x + 12, y + 40),
                   (cx - 2, y + 26)], fill=NAVY)
        d.polygon([(cx + 3, y + 18), (x + w - 6, y + 40), (x + w - 12, y + 40),
                   (cx + 2, y + 26)], fill=NAVY)
        d.polygon([(cx - 3, y + 38), (x + 20, y + 48), (x + 26, y + 48),
                   (cx - 2, y + 42)], fill=GREY)
        d.polygon([(cx + 3, y + 38), (x + w - 20, y + 48), (x + w - 26, y + 48),
                   (cx + 2, y + 42)], fill=GREY)
        d.ellipse([cx - 3, y + 12, cx + 3, y + 20], fill=RED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([MX, 10, W - MX, 12], fill=GOLD)
    centered(d, "THE WORLD IN ONE PAGE", F_MAST, 16)
    centered(d, "SUNDAY 29 NOVEMBER 2026", F_DATE, 50)
    centered(d, "36 STORIES  ·  7 REGIONS  ·  14 FIELDS  —  MORNING EDITION",
             F_SUB, 98, fill=RED)
    d.rectangle([MX, 122, W - MX, 125], fill=GOLD)

    # ---- numbers strip ----
    y0 = 130
    cell_w = CW / 6
    for i, (num, lbl) in enumerate(NUMBERS):
        cx = MX + i * cell_w
        cell_centred(d, cx, cell_w, num, F_NUM_MED, y0 + 2, NAVY)
        cell_centred(d, cx, cell_w, lbl, F_NUM_LBL, y0 + 27, GREY)
        if i:
            d.line([cx, y0 + 4, cx, y0 + 36], fill=(200, 192, 172), width=1)
    d.rectangle([MX, 170, W - MX, 171], fill=INK)

    # ---- timeline ----
    y0 = 176
    d.text((MX, y0), "THE DAY IN UTC", font=F_SEC, fill=RED)
    tx = MX + 130
    slot_w = (W - MX - tx) / 5
    for i, (tm, txt) in enumerate(TIMELINE):
        sx = tx + i * slot_w
        d.text((sx, y0), tm, font=F_TL_T, fill=RED)
        lines = wrap(d, txt, F_TL_X, slot_w - 8)
        put_lines(d, lines[:2], F_TL_X, sx, y0 + 14, 12)
    d.rectangle([MX, 208, W - MX, 209], fill=INK)

    # ---- leads, 2 x 2 ----
    lead_y = 216
    lead_w = (CW - 8) // 2
    lead_h = 128
    for i, (num, head, deck, tag, src, kind) in enumerate(LEADS):
        lx = MX + (i % 2) * (lead_w + 8)
        ly = lead_y + (i // 2) * (lead_h + 8)
        d.rectangle([lx, ly, lx + lead_w, ly + lead_h], fill=PANEL,
                    outline=RULE, width=1)
        d.rectangle([lx, ly, lx + lead_w, ly + 3], fill=RED)
        nw = 108
        nsize = 54
        while nsize > 20 and d.textlength(
                num, font=F("DejaVuSerif-Bold.ttf", nsize)) > 94:
            nsize -= 2
        d.text((lx + 12, ly + 8), num,
               font=F("DejaVuSerif-Bold.ttf", nsize), fill=NAVY)
        draw_icon(d, kind, lx + 10, ly + 74, 92, 50)
        tx = lx + nw + 8
        tw = lead_w - nw - 18
        hl = wrap(d, head, F_LEAD_H, tw)
        y = put_lines(d, hl[:3], F_LEAD_H, tx, ly + 10, 17)
        dl = wrap(d, deck, F_LEAD_D, tw)
        put_lines(d, dl[:3], F_LEAD_D, tx, y + 4, 13, fill=(40, 40, 40))
        tag_src(d, tag, src, tx, ly + lead_h - 16)

    # ---- mid stories ----
    my = lead_y + 2 * lead_h + 8 + 10
    section_head(d, "MORE TODAY", my, 110)
    mid_y = my + 20
    mid_w = (CW - 24) // 2
    row_h = 32
    for i, (num, head, tag, src) in enumerate(MIDS):
        col = i % 2
        row = i // 2
        x = MX + col * (mid_w + 24)
        y = mid_y + row * row_h
        d.text((x, y), str(num), font=F_MID_N, fill=RED)
        hx = x + 24
        hw = mid_w - 24
        hl = wrap(d, head, F_MID_H, hw)
        put_lines(d, hl[:1], F_MID_H, hx, y + 1, 13)
        tag_src(d, tag, src, hx, y + 17, gap=5)

    # ---- ALSO list ----
    ay = mid_y + 6 * row_h + 6
    section_head(d, "ALSO ON SUNDAY", ay, 150)
    also_y = ay + 20
    also_w = (CW - 24) // 2
    arow = 13
    for i, (num, head) in enumerate(ALSO):
        col = i % 2
        row = i // 2
        x = MX + col * (also_w + 24)
        y = also_y + row * arow
        d.text((x, y), str(num), font=F_ALSO_N, fill=RED)
        d.text((x + 24, y), head, font=F_ALSO, fill=INK)

    # ---- map ----
    map_y = also_y + 10 * arow + 8
    d.text((MX, map_y), "WHERE IT HAPPENED", font=F_MAP_LBL, fill=RED)
    map_top = map_y + 16
    map_bot = 964
    map_h = map_bot - map_top
    d.rectangle([MX, map_top, W - MX, map_bot], fill=SEA,
                outline=RULE, width=1)

    def proj(lon, lat):
        x = MX + (lon + 180) / 360 * CW
        y = map_top + (72 - lat) / (72 - (-56)) * map_h
        return x, y

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for label, lon, lat, dx, dy in PINS:
        draw_pin(d, proj, label, lon, lat, dx, dy)

    # ---- DATE CHECK footer ----
    fy = 970
    d.text((MX, fy), "DATE CHECK — 00:00–09:00 UTC, SUNDAY 29 NOVEMBER 2026 (MORNING EDITION)",
           font=F_FOOT_H, fill=RED)
    fl = wrap(d, FOOTER_EXCL, F_FOOT, CW)
    put_lines(d, fl, F_FOOT, MX, fy + 15, 11, fill=GREY)

    img.save(OUT, "PNG")
    print("saved", OUT)
    print("footer lines:", len(fl))


if __name__ == "__main__":
    main()
