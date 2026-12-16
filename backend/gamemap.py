# -*- coding: utf-8 -*-
"""Bản đồ đối xứng và MAPINFO gửi cho client."""
from .config import BLIFE, BSPEED, CHARS, COOL, H, PR, ROAM_SPEED, SWORD_COOL, SWORD_T, T, TH, TW, W


# ---------- bản đồ: đối xứng tâm (xoay 180 độ) ----------
def sym(r):
    x, y, w, h = r
    return (TW - x - w, TH - y - h, w, h)


def px(rs):
    return [(x * T, y * T, w * T, h * T) for x, y, w, h in rs]


_WA = [(10, 26, 3, 3), (16, 22, 3, 3), (13, 33, 3, 3), (21, 29, 3, 3), (22, 34, 2, 2), (9, 36, 2, 2),
       (28, 42, 3, 3), (36, 45, 3, 2), (44, 40, 3, 3), (50, 45, 3, 2), (34, 39, 2, 2), (56, 42, 3, 3), (64, 46, 2, 2),
       (8, 41, 4, 1), (12, 44, 1, 3), (12, 52, 1, 3)]
_BA = [(3, 30, 3, 3), (9, 18, 3, 3), (25, 36, 3, 2), (18, 44, 4, 2), (40, 49, 4, 2), (30, 31, 3, 2), (52, 38, 3, 3), (66, 50, 4, 2)]
WALLS = px(_WA + [sym(r) for r in _WA])
BUSHES = px(_BA + [sym(r) for r in _BA])
BASES = [(7 * T, 49 * T), (73 * T, 7 * T)]
BASE_R = 4 * T
LANES = [[(7, 49), (4, 42), (4, 5), (40, 4), (73, 7)], [(73, 7), (76, 14), (76, 51), (40, 52), (7, 49)],
         [(7, 49), (40, 28), (73, 7)]]
LANES = [[(x * T, y * T) for x, y in l] for l in LANES]
RIVER_K0, RIVER_HALF = 0.7, 3 * T
FLAG_SETS = {2: [(33, 35), (47, 21)], 3: [(33, 35), (47, 21), (40, 28)], 4: [(33, 35), (47, 21), (24, 24), (56, 32)]}
MAPINFO = {"chars": [list(c) for c in CHARS], "W": W, "H": H, "aimLen": round(BSPEED * BLIFE + PR + 3),
           "bSpeed": BSPEED, "bLife": BLIFE, "cool": COOL, "swCool": SWORD_COOL, "swT": SWORD_T, "walls": WALLS, "bushes": BUSHES, "bases": BASES, "baseR": BASE_R, "lanes": LANES,
           "river": {"k": RIVER_K0, "half": RIVER_HALF}, "roamV": ROAM_SPEED}
