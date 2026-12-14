#!/usr/bin/env python3
"""Erzeugt die WorkAdventure-Karte „Anita Weihnachtsfeier 2026" in Anita-CI.

Ausgabe in docs/: map.json (Tiled-JSON), tiles_below.png, tiles_above.png,
marker.png, preview.png. Alle Farben sind CI-Token (anita-ci Skill), Radien 0.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
DIST = os.path.join(HERE, "docs")
FONTS = os.path.expanduser("~/Library/Fonts")

# --- CI-Farben -------------------------------------------------------------
NAVY = "#001935"
NAVY110 = "#010E1C"
NAVY90 = "#20344C"
NAVY80 = "#3F4F62"
NAVY60 = "#8A9199"
NAVY40 = "#C9CFD3"
NAVY30 = "#E6E8EA"
ORANGE = "#ff4f17"
ORANGE80 = "#FF7847"
ORANGE40 = "#FEDAC5"
ORANGE20 = "#FEF0E8"
SHELL = "#F4F4F4"
SKY = "#005cff"
WARM20 = "#FAF8F3"
WARM40 = "#F2EFE8"
WARM60 = "#E3DED4"
WARM80 = "#C9C2B5"
WARM100 = "#A8A096"
CLEAR = (0, 0, 0, 0)

T = 32            # Tile-Kante in px
W, H = 48, 34     # Karte in Tiles

below = Image.new("RGBA", (W * T, H * T), CLEAR)
above = Image.new("RGBA", (W * T, H * T), CLEAR)
db = ImageDraw.Draw(below)
da = ImageDraw.Draw(above)
collide = [[False] * W for _ in range(H)]


# --- Helfer -----------------------------------------------------------------
def R(d, x0, y0, x1, y1, fill, outline=None, width=1):
    """Rechteck in Pixeln, x1/y1 exklusiv."""
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=fill, outline=outline, width=width)


def tile_rect(d, tx0, ty0, tx1, ty1, fill, outline=None):
    """Rechteck in Tiles, tx1/ty1 exklusiv."""
    R(d, tx0 * T, ty0 * T, tx1 * T, ty1 * T, fill, outline)


def block(tx0, ty0, tx1, ty1, value=True):
    for ty in range(ty0, ty1):
        for tx in range(tx0, tx1):
            collide[ty][tx] = value


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def logo_rgba(path, color, height):
    """qlmanage rendert nur auf Weiß: Weiß freistellen, auf CI-Farbe einfärben."""
    im = Image.open(path).convert("RGB")
    mask = im.convert("L").point(lambda v: 255 if v < 200 else 0)
    bbox = mask.getbbox()
    im = im.crop(bbox)
    # Alpha aus dem Rotkanal: 255 = Weiß = transparent, 0 = Navy = deckend
    r = im.split()[0]
    alpha = r.point(lambda v: 255 - v)
    out = Image.new("RGBA", im.size, color)
    out.putalpha(alpha)
    scale = height / out.height
    return out.resize((round(out.width * scale), height), Image.LANCZOS)


# --- Außenbereich: Schnee ----------------------------------------------------
R(db, 0, 0, W * T, H * T, NAVY30)
import random
rnd = random.Random(2026)
for _ in range(900):
    x, y = rnd.randrange(0, W * T), rnd.randrange(0, H * T)
    R(db, x, y, x + 2, y + 2, SHELL)
block(0, 0, W, H)  # außen ist nicht begehbar


def pine(d, px, py, h=64, col=NAVY90):
    """Stilisierte Tanne, px/py = Spitze."""
    d.polygon([(px, py), (px - 14, py + h * 0.45), (px + 14, py + h * 0.45)], fill=col)
    d.polygon([(px, py + h * 0.25), (px - 20, py + h * 0.75), (px + 20, py + h * 0.75)], fill=col)
    d.polygon([(px, py + h * 0.5), (px - 26, py + h), (px + 26, py + h)], fill=col)
    R(d, px - 4, py + h, px + 4, py + h + 10, WARM100)
    # Schnee auf den Ästen
    R(d, px - 6, py + h * 0.45 - 2, px + 6, py + h * 0.45, SHELL)
    R(d, px - 10, py + h * 0.75 - 2, px + 10, py + h * 0.75, SHELL)


for (tx, ty) in [(1, 1), (46, 1), (1, 9), (46, 9), (1, 17), (46, 17), (1, 25), (46, 25), (9, 31), (37, 31), (20, 0.5), (27, 0.5)]:
    pine(db, int(tx * T + 16), int(ty * T + 4))


def snowman(d, px, py):
    R(d, px - 10, py + 20, px + 10, py + 40, SHELL, outline=NAVY40)
    R(d, px - 7, py + 6, px + 7, py + 20, SHELL, outline=NAVY40)
    R(d, px - 4, py + 10, px - 2, py + 12, NAVY)
    R(d, px + 2, py + 10, px + 4, py + 12, NAVY)
    R(d, px - 1, py + 13, px + 5, py + 15, ORANGE)  # Möhre
    R(d, px - 8, py + 2, px + 8, py + 6, NAVY)       # Hut
    R(d, px - 5, py - 4, px + 5, py + 2, NAVY)
    for i in range(3):
        R(d, px - 1, py + 24 + i * 5, px + 1, py + 26 + i * 5, NAVY)


snowman(db, 14 * T + 16, 31 * T + 2)
snowman(db, 33 * T + 16, 31 * T + 2)


def lamp(px, py):
    """Laterne mit orangem Lichtschein (Mast unten, Licht oben → above)."""
    R(db, px - 1, py + 8, px + 1, py + 40, NAVY)
    R(da, px - 5, py, px + 5, py + 8, ORANGE)
    R(da, px - 3, py + 2, px + 3, py + 6, ORANGE40)


for (tx, ty) in [(2, 5), (45, 5), (2, 21), (45, 21), (18, 31), (29, 31)]:
    lamp(tx * T + 16, ty * T + 4)

# --- Gebäude ------------------------------------------------------------------
BX0, BY0, BX1, BY1 = 3, 3, 45, 31        # Außenmauer inkl. (Tiles, exklusiv rechts/unten)
IX0, IY0, IX1, IY1 = 4, 7, 44, 30        # Innenraum
tile_rect(db, BX0, BY0, BX1, BY1, NAVY)
block(BX0, BY0, BX1, BY1)
tile_rect(db, IX0, IY0, IX1, IY1, SHELL)
block(IX0, IY0, IX1, IY1, False)
# Bodenraster: dezente Punkte an den Tile-Ecken (Navy 30)
for ty in range(IY0, IY1 + 1):
    for tx in range(IX0, IX1 + 1):
        R(db, tx * T - 1, ty * T - 1, tx * T + 1, ty * T + 1, NAVY30)
# Innenkante der Mauer: 2px Navy 90 als Lichtkante
R(db, IX0 * T, IY0 * T - 2, IX1 * T, IY0 * T, NAVY90)

# Kopfband (Tiles y 3..6): Wortmarke + Headline
logo = logo_rgba(os.path.join(ASSETS, "Anita_Logo-Blue.svg.png"), SHELL, 70)
below.alpha_composite(logo, (5 * T + 4, 3 * T + 26))
head = font("IvyOraDisplay-Regular.ttf", 46)
db.text((13 * T + 8, 3 * T + 30), "Weihnachtsfeier 2026", font=head, fill=ORANGE)
sub = font("WorkSans-Medium.ttf", 15)
db.text((13 * T + 12, 3 * T + 86), "Team-Weihnachtsfeier online · Anita Legal", font=sub, fill=NAVY40)
# Bildmarke rechts im Kopfband
sym = logo_rgba(os.path.join(ASSETS, "Anita_Symbol-Blue.svg.png"), ORANGE, 84)
below.alpha_composite(sym, (41 * T + 10, 3 * T + 22))

# Lichterkette unter dem Kopfband
for i, x in enumerate(range(IX0 * T + 8, IX1 * T, 16)):
    R(db, x, IY0 * T, x + 1, IY0 * T + 5, NAVY90)
    R(db, x - 2, IY0 * T + 5, x + 3, IY0 * T + 10, ORANGE if i % 2 == 0 else SHELL,
      outline=NAVY40 if i % 2 else None)

# Fenster in Seitenwänden (Nacht + Stern)
for (tx, ty) in [(3, 10), (3, 18), (3, 24), (44, 10), (44, 18), (44, 24)]:
    R(db, tx * T + 6, ty * T + 4, tx * T + 26, ty * T + 60, NAVY110, outline=SKY, width=2)
    R(db, tx * T + 12, ty * T + 14, tx * T + 14, ty * T + 16, SHELL)
    R(db, tx * T + 19, ty * T + 30, tx * T + 21, ty * T + 32, SHELL)
    R(db, tx * T + 10, ty * T + 44, tx * T + 12, ty * T + 46, SHELL)

# Tür unten (Tiles x 23..24, y 30)
tile_rect(db, 23, 30, 25, 31, WARM60)
R(db, 23 * T + 2, 30 * T, 25 * T - 2, 31 * T, WARM80, outline=NAVY, width=2)
R(db, 24 * T - 1, 30 * T + 8, 24 * T + 1, 31 * T, NAVY)
R(db, 23 * T + 22, 30 * T + 16, 23 * T + 26, 30 * T + 20, ORANGE)
R(db, 24 * T + 6, 30 * T + 16, 24 * T + 10, 30 * T + 20, ORANGE)
# Fußmatte
tile_rect(db, 22, 27, 26, 30, WARM40)
R(db, 22 * T + 4, 27 * T + 4, 26 * T - 4, 30 * T - 4, WARM60, outline=WARM80)


# --- Beschriftungen ------------------------------------------------------------
LABEL_FONT = font("WorkSans-SemiBold.ttf", 14)
SMALL_FONT = font("WorkSans-Regular.ttf", 12)


def sign(px, py, text, hint=None, w=None, dark=False):
    """Bodenschild: Shell-White-Platte, 1px Navy-Rahmen, 4px oranger Balken links."""
    tw = int(db.textlength(text, font=LABEL_FONT))
    hw = int(db.textlength(hint, font=SMALL_FONT)) if hint else 0
    w = w or max(tw, hw) + 22
    h = 24 if not hint else 42
    bg, fg = (NAVY, SHELL) if dark else (SHELL, NAVY)
    R(db, px, py, px + w, py + h, bg, outline=NAVY)
    R(db, px, py, px + 4, py + h, ORANGE)
    db.text((px + 12, py + 4), text, font=LABEL_FONT, fill=fg)
    if hint:
        db.text((px + 12, py + 23), hint, font=SMALL_FONT, fill=NAVY60 if not dark else NAVY40)


# --- Möbel ----------------------------------------------------------------------
def stage(tx0, ty0, tx1, ty1):
    tile_rect(db, tx0, ty0, tx1, ty1, WARM60)
    R(db, tx0 * T, ty1 * T - 4, tx1 * T, ty1 * T, WARM80)
    R(db, tx0 * T, ty0 * T, tx1 * T, ty0 * T + 2, WARM40)
    # Leinwand oben (an der Wand)
    sx0, sx1 = tx0 * T + 24, tx1 * T - 24
    R(db, sx0, ty0 * T - 2, sx1, ty0 * T + 2, NAVY)
    R(da, sx0 + 8, ty0 * T - 2, sx1 - 8, ty0 * T + 30, SHELL, outline=NAVY, width=2)
    f = font("IvyOraDisplay-Regular.ttf", 20)
    da.text((sx0 + 20, ty0 * T + 2), "Rückblick 2026", font=f, fill=NAVY)
    R(da, sx1 - 44, ty0 * T + 8, sx1 - 24, ty0 * T + 22, ORANGE)


def counter(tx0, ty, tx1):
    """Bartresen, 1 Tile hoch."""
    tile_rect(db, tx0, ty, tx1, ty + 1, WARM80)
    R(db, tx0 * T, ty * T, tx1 * T, ty * T + 6, WARM100)
    R(db, tx0 * T, ty * T + 6, tx1 * T, ty * T + 8, NAVY)
    block(tx0, ty, tx1, ty + 1)


def mug(px, py):
    R(db, px, py, px + 10, py + 12, ORANGE)
    R(db, px + 2, py - 2, px + 8, py, NAVY90)
    R(db, px + 10, py + 3, px + 13, py + 9, ORANGE, outline=NAVY90)


def bottle(px, py, col):
    R(db, px + 3, py, px + 7, py + 6, NAVY90)
    R(db, px, py + 6, px + 10, py + 22, col)
    R(db, px + 2, py + 10, px + 8, py + 16, SHELL)


def shelf(tx0, ty, tx1):
    tile_rect(db, tx0, ty, tx1, ty + 1, NAVY90)
    R(db, tx0 * T, ty * T + 26, tx1 * T, ty * T + 30, WARM100)
    x = tx0 * T + 6
    i = 0
    while x < tx1 * T - 12:
        bottle(x, ty * T + 4, [ORANGE, SKY, NAVY60, ORANGE80][i % 4])
        x += 16
        i += 1
    block(tx0, ty, tx1, ty + 1)


def stool(px, py):
    R(db, px, py, px + 16, py + 16, NAVY, outline=NAVY90)
    R(db, px + 4, py + 4, px + 12, py + 12, NAVY90)


def round_table(tx, ty, rug=True):
    """2x2-Tisch mit vier Stühlen; Stühle in den Nachbar-Tiles."""
    if rug:
        tile_rect(db, tx - 1, ty - 1, tx + 3, ty + 3, WARM40)
        R(db, (tx - 1) * T + 4, (ty - 1) * T + 4, (tx + 3) * T - 4, (ty + 3) * T - 4, WARM40, outline=WARM80)
    cx, cy = tx * T + T, ty * T + T
    db.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=WARM100)
    db.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=WARM80)
    # Kerze + Tannenzweig
    R(db, cx - 2, cy - 10, cx + 2, cy + 2, SHELL)
    R(db, cx - 2, cy - 14, cx + 2, cy - 10, ORANGE)
    R(db, cx - 14, cy + 4, cx + 14, cy + 8, NAVY90)
    R(db, cx - 10, cy + 2, cx - 6, cy + 4, ORANGE)
    R(db, cx + 6, cy + 2, cx + 10, cy + 4, ORANGE)
    block(tx, ty, tx + 2, ty + 2)
    for (sx, sy) in [(cx - 8, ty * T - 20), (cx - 8, (ty + 2) * T + 4), (tx * T - 20, cy - 8), ((tx + 2) * T + 4, cy - 8)]:
        stool(sx, sy)


def sofa(tx, ty, w=3):
    tile_rect(db, tx, ty, tx + w, ty + 1, NAVY)
    R(db, tx * T + 4, ty * T + 10, (tx + w) * T - 4, ty * T + 28, NAVY90)
    for i in range(w):
        R(db, tx * T + i * T + 8, ty * T + 12, tx * T + i * T + 24, ty * T + 24, NAVY80)
    R(db, tx * T + 10, ty * T + 14, tx * T + 22, ty * T + 22, ORANGE)  # Kissen
    block(tx, ty, tx + w, ty + 1)


def bookshelf(tx, ty, w=2):
    tile_rect(db, tx, ty, tx + w, ty + 1, WARM100)
    for row in range(2):
        y = ty * T + 4 + row * 14
        x = tx * T + 4
        i = 0
        while x < (tx + w) * T - 6:
            R(db, x, y, x + 5, y + 11, [NAVY, ORANGE, NAVY90, SKY, NAVY60][i % 5])
            x += 7
            i += 1
    block(tx, ty, tx + w, ty + 1)


def plant(tx, ty):
    R(db, tx * T + 10, ty * T + 18, tx * T + 22, ty * T + 30, WARM100)
    R(db, tx * T + 8, ty * T + 16, tx * T + 24, ty * T + 19, NAVY)
    R(da, tx * T + 6, ty * T + 2, tx * T + 26, ty * T + 18, NAVY90)
    R(da, tx * T + 12, ty * T - 4, tx * T + 20, ty * T + 4, NAVY90)
    block(tx, ty, tx + 1, ty + 1)


def christmas_tree(tx, ty):
    """3 Tiles breit, 5 Tiles hoch; die oberen zwei Tiles liegen über der Figur."""
    # Einfacher Weg: Baum komplett zeichnen, oberer Teil nach above, unterer nach below
    tree = Image.new("RGBA", (3 * T, 5 * T), CLEAR)
    dt = ImageDraw.Draw(tree)
    lcx = T + T // 2
    for (y0, frac) in [(6, 0.34), (38, 0.62), (70, 0.9)]:
        half = int(frac * 1.5 * T)
        dt.polygon([(lcx, y0), (lcx - half, y0 + 52), (lcx + half, y0 + 52)], fill=NAVY90)
        dt.polygon([(lcx, y0 + 6), (lcx - half + 10, y0 + 44), (lcx + half - 10, y0 + 44)], fill=NAVY80)
        R(dt, lcx - half + 4, y0 + 50, lcx + half - 4, y0 + 52, SHELL)  # Schnee
    R(dt, lcx - 6, 122, lcx + 6, 140, WARM100)                           # Stamm
    # Kugeln (orange) und Lichter (shell)
    for (x, y) in [(lcx - 10, 30), (lcx + 12, 44), (lcx - 20, 70), (lcx + 4, 78), (lcx + 24, 96), (lcx - 28, 104), (lcx - 2, 110), (lcx + 14, 118)]:
        R(dt, x - 3, y - 3, x + 3, y + 3, ORANGE)
    for (x, y) in [(lcx + 2, 24), (lcx - 14, 52), (lcx + 20, 64), (lcx - 8, 90), (lcx + 30, 112), (lcx - 24, 126)]:
        R(dt, x - 2, y - 2, x + 2, y + 2, SHELL)
    # Stern
    dt.polygon([(lcx, 0), (lcx + 4, 7), (lcx + 11, 7), (lcx + 5, 11), (lcx + 8, 18), (lcx, 14), (lcx - 8, 18), (lcx - 5, 11), (lcx - 11, 7), (lcx - 4, 7)], fill=ORANGE)
    cut = 2 * T + 8
    above.alpha_composite(tree.crop((0, 0, 3 * T, cut)), (tx * T, ty * T))
    below.alpha_composite(tree.crop((0, cut, 3 * T, 5 * T)), (tx * T, ty * T + cut))
    block(tx, ty + 2, tx + 3, ty + 5)


def gift(px, py, col=ORANGE, ribbon=NAVY, size=18):
    R(db, px, py, px + size, py + size, col)
    R(db, px + size // 2 - 2, py, px + size // 2 + 2, py + size, ribbon)
    R(db, px, py + size // 2 - 2, px + size, py + size // 2 + 2, ribbon)
    R(db, px + size // 2 - 4, py - 4, px + size // 2 + 4, py, ribbon)


def game_table(tx, ty, label):
    """Spieltisch 2x2 mit Bildschirm."""
    tile_rect(db, tx, ty, tx + 2, ty + 2, WARM80)
    R(db, tx * T + 6, ty * T + 6, (tx + 2) * T - 6, (ty + 2) * T - 10, NAVY)
    R(db, tx * T + 10, ty * T + 10, (tx + 2) * T - 10, (ty + 2) * T - 22, SKY)
    R(db, tx * T + 14, ty * T + 14, tx * T + 30, ty * T + 20, SHELL)
    R(db, tx * T + 34, ty * T + 14, tx * T + 50, ty * T + 20, ORANGE)
    R(db, tx * T + 14, ty * T + 24, tx * T + 50, ty * T + 30, NAVY40)
    # Controller-Knöpfe
    R(db, tx * T + 20, (ty + 2) * T - 18, tx * T + 26, (ty + 2) * T - 12, ORANGE)
    R(db, tx * T + 40, (ty + 2) * T - 18, tx * T + 46, (ty + 2) * T - 12, SHELL)
    block(tx, ty, tx + 2, ty + 2)


def jukebox(tx, ty):
    tile_rect(db, tx, ty, tx + 2, ty + 2, NAVY)
    R(db, tx * T + 4, ty * T + 4, (tx + 2) * T - 4, (ty + 2) * T - 4, NAVY90)
    db.ellipse([tx * T + 14, ty * T + 10, tx * T + 50, ty * T + 46], fill=NAVY, outline=ORANGE, width=3)
    db.ellipse([tx * T + 28, ty * T + 24, tx * T + 36, ty * T + 32], fill=ORANGE)
    for i in range(4):
        R(db, tx * T + 10 + i * 12, (ty + 2) * T - 12, tx * T + 18 + i * 12, (ty + 2) * T - 8, ORANGE if i % 2 == 0 else SHELL)
    block(tx, ty, tx + 2, ty + 2)


# --- Zonen -----------------------------------------------------------------------
# Bühne / Plenum oben links
stage(5, 8, 19, 11)
sign(5 * T + 8, 12 * T + 6, "Bühne · alle zusammen", "Videokonferenz für die ganze Runde", w=260)

# Baum oben mitte, Geschenke drumherum
christmas_tree(21, 7)
gift(20 * T + 6, 12 * T + 8, ORANGE, NAVY)
gift(24 * T + 4, 12 * T + 10, NAVY, ORANGE, 16)
gift(21 * T + 14, 12 * T + 14, SKY, SHELL, 14)
sign(19 * T + 10, 13 * T + 6, "Wunschzettel 2027", "Leertaste: ein Wunsch fürs Team aufs Board", w=300)

# Glühweinbar oben rechts
shelf(30, 7, 43)
counter(30, 9, 43)
for i in range(5):
    mug(31 * T + 6 + i * 36, 9 * T + 12)
for i in range(6):
    stool(31 * T + 8 + i * 64, 10 * T + 10)
sign(30 * T + 4, 12 * T + 6, "Glühweinbar", "Kleine Runden: Nähe = Gespräch", w=230)
plant(29, 7)

# Lounge in der Mitte
for tx in (9, 20, 31):
    round_table(tx, 17)
sign(5 * T + 8, 14 * T + 6, "Lounge", "Tische für Gespräche in Kleingruppen", w=250)
plant(4, 23)

# Spiele unten links
game_table(6, 25, "Montagsmaler")
game_table(11, 25, "Codenames")
sign(5 * T + 4, 23 * T + 4, "Spiele-Ecke", "Leertaste am Tisch: Spiel öffnet sich", w=250)
sign(6 * T + 2, 27 * T + 8, "Montagsmaler")
sign(11 * T + 2, 27 * T + 8, "Codenames")

# Musik unten rechts
jukebox(41, 24)
sign(34 * T + 8, 23 * T + 4, "Musik", "Leertaste an der Jukebox", w=200)

# Ruhe-Ecke unten rechts (stumm)
tile_rect(db, 30, 26, 38, 30, WARM40)
R(db, 30 * T + 4, 26 * T + 4, 38 * T - 4, 30 * T - 4, WARM40, outline=WARM80)
sofa(31, 27, 3)
sofa(34, 27, 3)
bookshelf(30, 29, 2)
bookshelf(36, 29, 2)
sign(30 * T + 8, 25 * T + 10, "Ruhe-Ecke", "Ohne Mikrofon – kurz durchatmen", w=220)

# Tanzfläche rechts
for ty in range(15, 22):
    for tx in range(37, 44):
        tile_rect(db, tx, ty, tx + 1, ty + 1, NAVY30 if (tx + ty) % 2 else SHELL)
R(db, 37 * T, 15 * T, 44 * T, 22 * T, None, outline=NAVY, width=2)
for (tx, ty) in [(37, 15), (43, 15), (37, 21), (43, 21)]:
    R(db, tx * T + 10, ty * T + 10, tx * T + 22, ty * T + 22, ORANGE)
sign(37 * T + 4, 14 * T + 6, "Tanzfläche", "Musik läuft über die Jukebox", w=200)

# Willkommen am Eingang
sign(21 * T + 6, 25 * T + 10, "Willkommen", "Pfeiltasten oder WASD zum Bewegen", w=262)

# --- Start-Positionen -----------------------------------------------------------
start_tiles = [(tx, ty) for tx in range(22, 26) for ty in range(28, 30)]

# --- Area-Objekte (WorkAdventure) --------------------------------------------------
YT = "https://www.youtube.com/embed/zolDDUCSY-8?autoplay=1"
# Gemeinsames Excalidraw-Board (Live-Sitzung, am 14.12.2026 angelegt)
RUECKBLICK = "https://lefrido.github.io/anita-weihnachtsfeier-2026/rueckblick-2026.html"
BOARD = "https://excalidraw.com/#room=9f58dc64a1f61de89fc1,YIPyt3R9ArgXwRn3j4TLuw"


def prop(name, value, typ=None):
    if typ is None:
        typ = {bool: "bool", int: "int", float: "float"}.get(type(value), "string")
    return {"name": name, "type": typ, "value": value}


def area(oid, name, tx0, ty0, tx1, ty1, props):
    return {
        "class": "area", "type": "area", "id": oid, "name": name, "rotation": 0, "visible": True,
        "x": tx0 * T, "y": ty0 * T, "width": (tx1 - tx0) * T, "height": (ty1 - ty0) * T,
        "properties": props,
    }


areas = [
    area(1, "buehne", 4, 9, 20, 14, [
        prop("jitsiRoom", "anita-weihnachtsfeier-2026-buehne"),
        prop("jitsiTrigger", "onaction"),
        prop("jitsiTriggerMessage", "Leertaste: Bühne betreten – Videorunde mit allen"),
        prop("jitsiWidth", 60, "int"),
    ]),
    area(2, "montagsmaler", 6, 25, 8, 28, [
        prop("openWebsite", "https://skribbl.io"),
        prop("openWebsiteTrigger", "onaction"),
        prop("openWebsiteTriggerMessage", "Leertaste: Montagsmaler (skribbl.io) öffnen"),
        prop("openWebsiteWidth", 55, "int"),
        prop("openWebsitePolicy", "fullscreen"),
    ]),
    area(3, "codenames", 11, 25, 13, 28, [
        prop("openWebsite", "https://codenames.game"),
        prop("openWebsiteTrigger", "onaction"),
        prop("openWebsiteTriggerMessage", "Leertaste: Codenames öffnen"),
        prop("openWebsiteWidth", 55, "int"),
        prop("openWebsitePolicy", "fullscreen"),
    ]),
    area(4, "musik", 39, 23, 44, 27, [
        prop("openWebsite", YT),
        prop("openWebsiteTrigger", "onaction"),
        prop("openWebsiteTriggerMessage", "Leertaste: Weihnachts-Jazz einschalten"),
        prop("openWebsiteWidth", 35, "int"),
        prop("openWebsitePolicy", "autoplay; fullscreen"),
    ]),
    area(5, "ruhe-ecke", 30, 26, 38, 30, [prop("silent", True)]),
    area(7, "rueckblick", 5, 7, 19, 9, [
        prop("openWebsite", RUECKBLICK),
        prop("openWebsiteTrigger", "onaction"),
        prop("openWebsiteTriggerMessage", "Leertaste: Rückblick 2026 auf der Leinwand öffnen"),
        prop("openWebsiteWidth", 70, "int"),
        prop("openWebsitePolicy", "fullscreen"),
    ]),
    area(6, "wunschzettel", 19, 12, 26, 15, [
        prop("openWebsite", BOARD),
        prop("openWebsiteTrigger", "onaction"),
        prop("openWebsiteTriggerMessage", "Leertaste: Wunschzettel 2027 öffnen – ein Wunsch pro Person"),
        prop("openWebsiteWidth", 60, "int"),
    ]),
]

# --- Tilesets bauen -------------------------------------------------------------
os.makedirs(DIST, exist_ok=True)


def build_tileset(img, name, firstgid, columns=24):
    """Zerlegt das Bild in 32px-Tiles, dedupliziert und schreibt Tileset + Layer-Daten."""
    tiles, index, data = [], {}, []
    for ty in range(H):
        for tx in range(W):
            t = img.crop((tx * T, ty * T, (tx + 1) * T, (ty + 1) * T))
            if not t.getbbox():       # komplett transparent
                data.append(0)
                continue
            key = t.tobytes()
            if key not in index:
                index[key] = len(tiles)
                tiles.append(t)
            data.append(firstgid + index[key])
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGBA", (columns * T, max(rows, 1) * T), CLEAR)
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % columns) * T, (i // columns) * T))
    sheet.save(os.path.join(DIST, f"{name}.png"))
    ts = {
        "columns": columns, "firstgid": firstgid, "image": f"{name}.png",
        "imagewidth": sheet.width, "imageheight": sheet.height, "margin": 0, "spacing": 0,
        "name": name, "tilecount": len(tiles), "tileheight": T, "tilewidth": T,
        "properties": [prop("tilesetCopyright", "Anita Legal GmbH – erstellt für die Team-Weihnachtsfeier 2026")],
    }
    return ts, data


ts_below, data_below = build_tileset(below, "tiles_below", 1)
ts_above, data_above = build_tileset(above, "tiles_above", 1 + ts_below["tilecount"])

# Marker-Tileset: ein transparentes Tile (Kollision), eines für Start
marker_gid = ts_above["firstgid"] + ts_above["tilecount"]
marker = Image.new("RGBA", (2 * T, T), CLEAR)
marker.save(os.path.join(DIST, "marker.png"))
ts_marker = {
    "columns": 2, "firstgid": marker_gid, "image": "marker.png", "imagewidth": 2 * T, "imageheight": T,
    "margin": 0, "spacing": 0, "name": "marker", "tilecount": 2, "tileheight": T, "tilewidth": T,
    "tiles": [{"id": 0, "properties": [prop("collides", True)]}],
}
data_coll = [marker_gid if collide[ty][tx] else 0 for ty in range(H) for tx in range(W)]
data_start = [marker_gid + 1 if (tx, ty) in start_tiles else 0 for ty in range(H) for tx in range(W)]


def tilelayer(lid, name, data, visible=True):
    return {"data": data, "height": H, "width": W, "id": lid, "name": name, "opacity": 1,
            "type": "tilelayer", "visible": visible, "x": 0, "y": 0}


tiled = {
    "compressionlevel": -1, "height": H, "width": W, "infinite": False, "orientation": "orthogonal",
    "renderorder": "right-down", "tiledversion": "1.10.2", "version": "1.10", "type": "map",
    "tileheight": T, "tilewidth": T, "nextlayerid": 7, "nextobjectid": 10,
    "properties": [
        prop("mapName", "Anita Weihnachtsfeier 2026"),
        prop("mapDescription", "Virtueller Raum für die Online-Weihnachtsfeier des Anita-Teams."),
        prop("mapCopyright", "Anita Legal GmbH – Karte in Anita-CI, erstellt Dezember 2026"),
    ],
    "tilesets": [ts_below, ts_above, ts_marker],
    "layers": [
        tilelayer(1, "ground", data_below),
        tilelayer(2, "collisions", data_coll),
        tilelayer(3, "start", data_start),
        {"draworder": "topdown", "id": 4, "name": "floorLayer", "objects": areas, "opacity": 1,
         "type": "objectgroup", "visible": True, "x": 0, "y": 0},
        tilelayer(5, "above", data_above),
    ],
}
with open(os.path.join(DIST, "map.json"), "w", encoding="utf-8") as f:
    json.dump(tiled, f, ensure_ascii=False, indent=1)

# Vorschau: beide Ebenen übereinander, Kollision und Areas markiert
prev = below.copy()
prev.alpha_composite(above)
dbg = prev.copy()
dd = ImageDraw.Draw(dbg, "RGBA")
for ty in range(H):
    for tx in range(W):
        if collide[ty][tx]:
            dd.rectangle([tx * T, ty * T, (tx + 1) * T - 1, (ty + 1) * T - 1], fill=(185, 28, 28, 60))
for a in areas:
    dd.rectangle([a["x"], a["y"], a["x"] + a["width"] - 1, a["y"] + a["height"] - 1], outline=(0, 92, 255, 255), width=2)
for (tx, ty) in start_tiles:
    dd.rectangle([tx * T, ty * T, (tx + 1) * T - 1, (ty + 1) * T - 1], fill=(22, 163, 74, 90))
prev.save(os.path.join(DIST, "preview.png"))
dbg.save(os.path.join(DIST, "preview_debug.png"))
print("Tiles below/above:", ts_below["tilecount"], ts_above["tilecount"])
