"""Original inventory paintings. Cell order follows the thirty-two named pilgrimage relics."""

import math
import sys
from pathlib import Path

import numpy as np
from atlas import DEST
from PIL import Image, ImageDraw

NAMES = [
    "Half-penny ferry stamp",
    "Pearwood grafting wedge",
    "Leaded sounding spoon",
    "Brass counterseal",
    "Pierced moon lantern",
    "Blue-fired salt ticket",
    "Silver sailmaker’s thimble",
    "Gull-feather tally",
    "Honeycomb route tile",
    "Hazel tally wheel",
    "Y-shaped alder peg",
    "Birch-bark playbill",
    "Moth-wing colour fan",
    "Raised birch map",
    "Split hazelnut token",
    "Reed-and-alder witness seal",
    "The spring cup",
    "The pip in amber",
    "The brass kettle weight",
    "The open-window slide",
    "The mason's toy boat",
    "The quiet clock pin",
    "The green root window",
    "The answering lens",
    "The latch mitten",
    "The blue-hour dispatch",
    "The summer counting line",
    "The homeward cuff",
    "The ladle with two notches",
    "The twin dawn disc",
    "The unprinted mile",
    "The six-window saucer",
]
INK = (46, 40, 44)
PAPER = "#d6bd86"
CREAM = "#f2dda8"
GOLD = "#bf8a45"
BRASS = "#dba653"
HONEY = "#f5ce77"
WD = "#8b583a"
OAK = "#b27f53"
LWD = "#d8a267"
GREEN = "#64947a"
PINE = "#416e68"
AQUA = "#a0d1bd"
RED = "#ad5147"
PINK = "#e3997d"
BLUE = "#587f98"
SKY = "#a2ccce"
SLATE = "#606779"
SILVER = "#acb8b9"
WHITE = "#e7efdc"
VIOLET = "#9b7e93"


def paint(i):
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def L(points, fill, width=1):
        d.line(points, fill=fill, width=width, joint="curve")

    def P(points, fill, stroke=True):
        d.polygon(points, fill=fill)
        if stroke:
            L(points + [points[0]], INK, 2)

    def E(box, fill, stroke=True):
        d.ellipse(box, fill=fill, outline=INK if stroke else None, width=2)

    def arc(box, a, b, fill, w=1):
        d.arc(box, a, b, fill=fill, width=w)

    def rays(cx, cy, rr, n, c):
        for k in range(n):
            a = math.tau * k / n
            L(
                [
                    (cx + (rr - 3) * math.cos(a), cy + (rr - 3) * math.sin(a)),
                    (cx + rr * math.cos(a), cy + rr * math.sin(a)),
                ],
                c,
            )

    def engrave(cx, cy):
        L([(cx - 6, cy + 2), (cx + 5, cy + 2), (cx + 1, cy + 5), (cx - 3, cy + 5)], INK)
        L([(cx, cy + 1), (cx, cy - 6), (cx - 4, cy)], CREAM)

    def star(cx, cy, sz, c):
        L([(cx - sz, cy), (cx + sz, cy)], c)
        L([(cx, cy - sz), (cx, cy + sz)], c)

    if i == 0:
        P([(10, 37), (30, 28), (51, 36), (51, 44), (32, 53), (10, 45)], GOLD)
        P([(10, 37), (31, 28), (51, 36), (31, 45)], BRASS)
        P(
            [
                (22, 32),
                (23, 27),
                (27, 22),
                (25, 17),
                (22, 14),
                (23, 10),
                (30, 7),
                (37, 9),
                (39, 13),
                (36, 18),
                (34, 22),
                (38, 29),
                (38, 34),
                (31, 38),
            ],
            WD,
        )
        L([(26, 12), (30, 10), (35, 11)], LWD, 2)
        L([(27, 28), (30, 23), (28, 18)], OAK, 2)
        L([(13, 40), (31, 48), (47, 41)], HONEY)
    elif i == 1:
        P([(10, 50), (23, 31), (37, 12), (46, 8), (52, 17), (39, 33), (22, 45)], WD)
        P([(11, 49), (39, 14), (45, 11), (46, 18), (25, 43)], LWD, False)
        L([(17, 44), (35, 24), (43, 18)], WD)
        L([(32, 22), (43, 31)], GREEN, 4)
        L([(35, 19), (45, 28)], PINE, 3)
        P([(46, 10), (47, 6), (54, 5), (51, 10)], GREEN)
    elif i in (2, 28):
        c, t = (SLATE, SILVER) if i == 2 else (WD, OAK)
        P([(20, 36), (42, 12), (47, 8), (53, 8), (53, 13), (48, 16), (28, 39)], c)
        L([(26, 34), (45, 14), (50, 10)], t, 2)
        E((10, 31, 34, 52), t)
        E((13, 34, 30, 47), c, False)
        arc((12, 34, 31, 49), 32, 171, WHITE if i == 2 else LWD, 2)
        if i == 2:
            P([(12, 47), (18, 47), (18, 53), (12, 55), (9, 52)], SLATE)
            L([(48, 15), (53, 19), (50, 25)], PAPER)
        else:
            for x, y in [(37, 22), (40, 19)]:
                L([(x, y), (x + 4, y + 2)], INK, 2)
    elif i == 3:
        E((9, 11, 53, 52), GOLD)
        E((10, 8, 53, 48), BRASS)
        E((15, 12, 48, 43), GOLD)
        arc((15, 12, 48, 43), 190, 308, HONEY, 2)
        rays(31, 28, 18, 13, CREAM)
        P([(21, 33), (21, 25), (31, 18), (41, 23), (41, 32), (31, 38)], GOLD)
        L([(23, 30), (33, 24), (39, 27)], CREAM, 2)
        L([(25, 33), (34, 28), (38, 30)], WD)
    elif i == 4:
        arc((22, 6, 40, 28), 180, 360, BRASS, 3)
        P(
            [
                (14, 25),
                (20, 19),
                (31, 15),
                (44, 20),
                (50, 25),
                (46, 45),
                (40, 50),
                (26, 53),
                (18, 48),
            ],
            PINE,
        )
        P([(17, 26), (30, 28), (29, 49), (20, 46)], GOLD)
        P([(32, 28), (47, 24), (43, 44), (31, 49)], BRASS)
        E((34, 30, 43, 40), HONEY, False)
        E((37, 28, 44, 36), BRASS, False)
        for x, y in [(23, 32), (24, 40), (34, 43), (41, 28)]:
            star(x, y, 1, CREAM)
        L([(15, 24), (30, 26), (48, 23)], HONEY, 2)
    elif i == 5:
        P([(8, 25), (43, 12), (53, 20), (54, 31), (19, 52), (10, 46)], BLUE)
        P([(11, 26), (43, 15), (50, 21), (17, 42)], SKY)
        for j in range(3):
            L([(18 + j * 6, 37 - j * 3), (41 + j * 2, 24 - j * 2)], BLUE)
        P([(22, 29), (29, 24), (34, 26), (27, 31)], WHITE)
        L([(12, 45), (18, 47), (50, 30)], AQUA)
    elif i == 6:
        P(
            [
                (14, 43),
                (19, 20),
                (24, 13),
                (36, 10),
                (44, 17),
                (49, 39),
                (45, 48),
                (32, 53),
                (20, 50),
            ],
            SLATE,
        )
        P(
            [
                (16, 40),
                (22, 20),
                (27, 15),
                (35, 14),
                (40, 19),
                (44, 37),
                (37, 43),
                (27, 46),
            ],
            SILVER,
        )
        arc((16, 31, 47, 48), 8, 170, WHITE, 2)
        for row in range(4):
            for col in range(4):
                x = 23 + col * 4 + row % 2
                y = 21 + row * 4 - col // 2
                d.rectangle((x, y, x + 1, y + 1), fill=SLATE)
        L([(18, 44), (30, 49), (45, 43)], CREAM, 2)
    elif i == 7:
        P([(10, 42), (34, 29), (43, 34), (43, 44), (20, 54), (11, 50)], OAK)
        for n in range(4):
            L([(17 + n * 5, 43 - n * 2), (18 + n * 5, 48 - n * 2)], WD, 2)
        P(
            [
                (21, 39),
                (23, 25),
                (32, 15),
                (48, 7),
                (52, 7),
                (48, 18),
                (44, 20),
                (43, 25),
                (36, 27),
                (35, 31),
            ],
            WHITE,
        )
        L([(16, 48), (30, 29), (48, 12)], SLATE, 2)
        L([(31, 26), (29, 22)], SILVER)
        L([(37, 23), (43, 21)], SILVER)
    elif i == 8:
        P([(9, 25), (27, 11), (46, 14), (53, 32), (38, 50), (18, 50)], GOLD)
        P([(12, 25), (27, 14), (44, 17), (48, 32), (37, 46), (20, 47)], HONEY)
        for x, y in [(24, 25), (34, 21), (35, 32), (25, 37)]:
            pts = [
                (x + 6 * math.cos(j * math.tau / 6), y + 5 * math.sin(j * math.tau / 6))
                for j in range(6)
            ]
            P(pts, BRASS)
        L([(16, 36), (24, 26), (32, 29), (43, 21)], PINE, 2)
    elif i == 9:
        E((10, 9, 52, 53), WD)
        E((11, 8, 50, 48), OAK)
        E((17, 14, 45, 42), LWD)
        rays(31, 28, 17, 12, WD)
        E((24, 21, 38, 35), GOLD)
        E((28, 25, 34, 31), WD)
        L([(18, 40), (29, 44), (42, 37)], LWD, 2)
    elif i == 10:
        P(
            [
                (24, 51),
                (26, 31),
                (13, 19),
                (12, 13),
                (17, 11),
                (28, 21),
                (33, 23),
                (41, 10),
                (47, 8),
                (50, 13),
                (37, 32),
                (32, 51),
                (28, 55),
            ],
            OAK,
        )
        L([(28, 51), (31, 31), (18, 16)], LWD, 3)
        L([(33, 26), (45, 13)], WD, 2)
        L([(25, 42), (33, 45)], PINE, 3)
        L([(27, 38), (34, 41)], GREEN, 2)
    elif i == 11:
        P(
            [
                (12, 14),
                (41, 8),
                (50, 14),
                (47, 41),
                (50, 48),
                (19, 54),
                (12, 47),
                (15, 21),
            ],
            PAPER,
        )
        L([(15, 17), (41, 12), (46, 15)], CREAM, 3)
        P([(19, 23), (42, 18), (41, 23), (21, 29)], RED, False)
        L([(22, 44), (29, 32), (36, 39), (43, 28)], WD, 2)
        L([(20, 47), (41, 42)], OAK)
        L([(15, 27), (18, 26)], WD)
    elif i == 12:
        cols = [GREEN, SKY, VIOLET, PINK, BRASS]
        for k in range(5):
            a = (-144 + k * 25) * math.pi / 180
            x, y = 32 + 23 * math.cos(a), 46 + 28 * math.sin(a)
            P(
                [
                    (29, 46),
                    (x - 6, y + 4),
                    (x - 5, y - 4),
                    (x + 3, y - 6),
                    (x + 8, y - 1),
                    (35, 46),
                ],
                cols[k],
            )
            L([(32, 44), (x + 1, y)], CREAM)
            E((x - 1, y - 3, x + 4, y + 1), INK, False)
        E((28, 42, 36, 50), GOLD)
    elif i == 13:
        P(
            [
                (7, 19),
                (23, 14),
                (34, 19),
                (50, 12),
                (55, 41),
                (38, 50),
                (25, 44),
                (10, 51),
            ],
            PAPER,
        )
        L([(23, 14), (25, 44)], OAK, 2)
        L([(34, 19), (38, 49)], CREAM, 2)
        pts = [(12, 39), (20, 29), (28, 35), (39, 24), (49, 26)]
        L(pts, OAK, 4)
        L([(x, y - 2) for x, y in pts], CREAM, 2)
        for x, y in [(17, 23), (34, 38), (45, 20)]:
            d.ellipse((x, y, x + 2, y + 2), fill=PINE)
    elif i == 14:
        P(
            [
                (10, 33),
                (14, 23),
                (20, 18),
                (25, 15),
                (26, 21),
                (32, 23),
                (29, 28),
                (31, 33),
                (27, 42),
                (25, 50),
                (18, 48),
                (12, 43),
            ],
            WD,
        )
        P(
            [
                (33, 28),
                (38, 21),
                (44, 17),
                (49, 19),
                (53, 27),
                (51, 36),
                (44, 43),
                (34, 47),
                (31, 42),
                (35, 36),
            ],
            LWD,
        )
        P(
            [
                (36, 29),
                (43, 23),
                (48, 24),
                (49, 29),
                (45, 36),
                (36, 42),
                (35, 38),
                (38, 33),
            ],
            HONEY,
            False,
        )
        L([(13, 37), (17, 28), (22, 22)], OAK, 2)
        L([(41, 25), (38, 31), (42, 33)], OAK)
    elif i == 15:
        P([(10, 43), (35, 31), (51, 37), (49, 46), (25, 53), (11, 49)], PINE)
        P([(12, 42), (35, 33), (50, 37), (25, 48)], GREEN)
        for x in (19, 25, 31):
            P([(x, 39), (x + 5, 17), (x + 9, 12), (x + 11, 17), (x + 5, 38)], OAK)
        L([(23, 28), (35, 31)], PINE, 4)
        L([(23, 26), (36, 29)], HONEY)
    elif i == 16:
        arc((36, 20, 56, 42), 250, 448, GOLD, 5)
        P([(11, 23), (41, 18), (43, 36), (39, 46), (26, 50), (16, 46)], GREEN)
        E((10, 17, 43, 27), AQUA)
        E((14, 19, 39, 24), PINE, False)
        P([(32, 18), (36, 17), (34, 22)], INK, False)
        L([(16, 28), (19, 40), (23, 44)], AQUA, 2)
    elif i == 17:
        P(
            [
                (10, 33),
                (17, 16),
                (32, 8),
                (46, 15),
                (52, 33),
                (43, 47),
                (25, 52),
                (13, 43),
            ],
            GOLD,
        )
        P(
            [(15, 32), (21, 19), (33, 13), (42, 18), (47, 32), (40, 42), (25, 47)],
            HONEY,
            False,
        )
        P([(23, 35), (26, 29), (36, 24), (39, 23), (36, 32), (31, 36), (28, 37)], WD)
        L([(28, 34), (34, 28)], LWD, 2)
        L([(18, 27), (24, 19), (32, 16)], CREAM, 2)
    elif i == 18:
        arc((20, 7, 42, 37), 158, 376, INK, 7)
        arc((21, 8, 41, 36), 158, 376, BRASS, 4)
        P([(17, 26), (40, 22), (48, 32), (51, 43), (35, 51), (14, 46), (12, 36)], GOLD)
        P([(17, 26), (37, 23), (45, 31), (31, 36), (14, 33)], HONEY, False)
        L([(31, 37), (34, 48)], WD, 2)
        L([(18, 40), (22, 37), (25, 40)], CREAM, 2)
    elif i in (19, 22):
        P(
            [(8, 16), (43, 10), (53, 17), (52, 44), (18, 52), (9, 46)],
            GOLD if i == 19 else PINE,
        )
        P(
            [(13, 20), (43, 15), (47, 18), (44, 40), (20, 45), (15, 41)],
            BLUE if i == 19 else GREEN,
        )
        if i == 19:
            P([(18, 28), (27, 21), (38, 24), (38, 37), (20, 41)], PAPER)
            P([(26, 28), (32, 26), (32, 36), (26, 37)], WD)
            P([(33, 27), (39, 22), (39, 33), (33, 36)], AQUA)
        else:
            L([(30, 20), (28, 28), (33, 33), (42, 38)], AQUA, 3)
            L([(29, 28), (21, 31), (18, 37)], PAPER, 2)
            L([(31, 33), (27, 39)], CREAM, 2)
        for x, y in ((12, 19), (46, 16), (19, 48), (48, 41)):
            d.point((x, y), fill=CREAM)
    elif i == 20:
        P([(9, 36), (26, 34), (53, 29), (47, 42), (22, 50), (12, 45)], OAK)
        P([(11, 36), (28, 31), (51, 29), (29, 39), (16, 40)], WD)
        L([(32, 36), (31, 9)], INK, 3)
        P([(30, 11), (29, 32), (12, 34), (21, 23)], CREAM)
        L([(23, 45), (44, 38)], LWD)
        L([(26, 17), (25, 28), (18, 31)], PAPER)
    elif i == 21:
        P(
            [(10, 49), (17, 38), (39, 16), (43, 14), (47, 18), (43, 23), (22, 42)],
            SILVER,
        )
        E((35, 7, 54, 27), GOLD)
        E((39, 11, 50, 23), SLATE)
        L([(43, 14), (43, 18), (48, 18)], CREAM, 2)
        L([(16, 43), (38, 20)], WHITE)
        L([(30, 24), (38, 30)], GOLD, 3)
    elif i == 23:
        P([(36, 36), (40, 31), (53, 43), (52, 49), (47, 51), (37, 43)], WD)
        E((9, 9, 46, 46), GOLD)
        E((14, 13, 42, 42), AQUA)
        E((17, 16, 39, 39), PINE, False)
        P([(18, 29), (24, 18), (34, 18), (28, 23)], SKY, False)
        L([(21, 34), (28, 28), (35, 29)], AQUA, 2)
        arc((12, 11, 44, 44), 169, 294, HONEY, 2)
    elif i == 24:
        P(
            [
                (18, 46),
                (13, 37),
                (11, 25),
                (15, 15),
                (23, 11),
                (31, 13),
                (35, 19),
                (36, 26),
                (40, 22),
                (46, 21),
                (49, 26),
                (45, 34),
                (38, 39),
                (37, 48),
                (22, 53),
            ],
            GREEN,
        )
        P([(17, 44), (36, 38), (40, 48), (23, 54)], PINE)
        for x, y in ((19, 22), (23, 19), (27, 22), (20, 28), (25, 26), (26, 32)):
            L([(x - 1, y - 1), (x, y + 1), (x + 1, y - 1)], AQUA)
        L([(20, 45), (37, 40)], PAPER, 2)
    elif i == 25:
        P([(8, 21), (43, 12), (54, 18), (52, 41), (17, 51), (10, 45)], BLUE)
        P([(9, 21), (42, 14), (52, 18), (32, 36)], SKY)
        L([(12, 43), (24, 31)], BLUE, 2)
        L([(34, 31), (51, 40)], BLUE, 2)
        E((25, 28, 36, 38), RED)
        star(30, 33, 2, CREAM)
    elif i == 26:
        pts = [
            (10, 40),
            (17, 45),
            (25, 44),
            (33, 36),
            (40, 32),
            (49, 34),
            (53, 40),
            (46, 44),
            (39, 40),
            (34, 29),
            (31, 17),
            (26, 12),
            (21, 12),
            (18, 17),
            (20, 23),
            (30, 26),
            (42, 23),
            (50, 16),
        ]
        L(pts, INK, 5)
        L(pts, PINK, 3)
        for x, y in ((17, 44), (29, 39), (40, 33), (34, 28), (22, 23), (40, 24)):
            L([(x - 2, y - 3), (x + 2, y + 3)], PAPER, 4)
            L([(x - 2, y - 3), (x + 2, y + 2)], RED)
    elif i == 27:
        P([(10, 21), (34, 10), (50, 14), (52, 35), (42, 44), (21, 54), (14, 49)], BLUE)
        P([(10, 22), (34, 11), (47, 15), (25, 26)], SLATE)
        P([(15, 36), (38, 25), (51, 25), (51, 35), (23, 49), (16, 48)], VIOLET)
        for x, y in ((22, 40), (28, 35), (36, 33), (43, 29)):
            star(x, y, 2, CREAM)
        E((22, 28, 29, 35), OAK)
        d.point((25, 31), fill=INK)
    elif i == 29:
        for x, y in ((7, 18), (22, 10)):
            E((x, y, x + 32, y + 33), GOLD)
            E((x + 3, y + 3, x + 29, y + 28), BRASS)
            rays(x + 16, y + 15, 11, 11, HONEY)
            E((x + 10, y + 9, x + 22, y + 21), HONEY)
            L([(x + 5, y + 21), (x + 15, y + 17), (x + 26, y + 18)], WD, 2)
    elif i == 30:
        P(
            [
                (8, 20),
                (22, 11),
                (35, 16),
                (48, 9),
                (54, 40),
                (41, 49),
                (28, 44),
                (15, 53),
            ],
            PAPER,
        )
        L([(22, 11), (28, 44)], OAK, 2)
        L([(35, 16), (41, 49)], CREAM, 2)
        for x, y in [
            (15, 27),
            (18, 29),
            (21, 31),
            (25, 29),
            (30, 25),
            (34, 25),
            (39, 21),
        ]:
            d.rectangle((x, y, x + 1, y + 1), fill=WD)
        d.rectangle((43, 17, 47, 21), outline=PINE)
        L([(13, 38), (19, 34), (24, 36)], GREEN)
    elif i == 31:
        E((7, 17, 55, 48), PINE)
        E((7, 13, 55, 44), AQUA)
        E((15, 18, 47, 38), BLUE)
        E((23, 22, 40, 34), SKY)
        for j in range(6):
            a = j * math.tau / 6
            x = 31 + 17 * math.cos(a)
            y = 28 + 9 * math.sin(a)
            d.rectangle((x - 1, y - 2, x + 2, y + 2), fill=HONEY, outline=GOLD)
        arc((10, 15, 52, 41), 187, 285, WHITE, 2)
    # Speckles follow each painted surface, avoiding displacement of the ink silhouette.
    arr = np.array(im)
    rng = np.random.default_rng(i + 4409)
    n = rng.choice([-5, -2, 0, 1, 4], (64, 64, 1))
    arr[:, :, :3] = np.uint8(np.clip(np.int16(arr[:, :, :3]) + n, 0, 255))
    out = Image.new("RGBA", (64, 64), (44, 51, 55, 0))
    shadow = Image.new("RGBA", (64, 64), (34, 26, 33, 0))
    shadow.putalpha(Image.fromarray(np.uint8(arr[:, :, 3] * 0.65)))
    out.alpha_composite(shadow, (1, 2))
    out.alpha_composite(Image.fromarray(arr))
    return out


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import east
    import west

    entries = [*west.DUNGEONS, *east.DUNGEONS]
    names = [
        d["relic"]
        for region in ("coast", "wood", "glass", "snow")
        for d in entries
        if d["region"] == region
    ]
    assert names == NAMES, "Update the icon order when changing a relic."
    atlas = Image.new("RGBA", (512, 256))
    for i in range(len(names)):
        atlas.paste(paint(i), (64 * (i % 8), 64 * (i // 8)))
    atlas.save(DEST / "RelicPrints.png", optimize=True)


if __name__ == "__main__":
    main()
