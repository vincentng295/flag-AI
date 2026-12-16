# -*- coding: utf-8 -*-
"""Va chạm, hồi sinh, nhặt / thả cờ."""
import math, time
from ..config import H, RAGE_FLAG, T, W
from ..gamemap import BASES, BUSHES, RIVER_HALF, RIVER_K0, WALLS
from ..game import combat


# ---------- vật lý ----------
def hit_wall(x, y, r):
    if x < r or y < r or x > W - r or y > H - r:
        return True
    for wx, wy, ww, wh in WALLS:
        cx = min(max(x, wx), wx + ww); cy = min(max(y, wy), wy + wh)
        if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
            return True
    return False


def in_river(x, y):
    return abs(RIVER_K0 * x - y) / math.hypot(RIVER_K0, 1) < RIVER_HALF


def in_bush(x, y):
    return any(bx <= x <= bx + bw and by <= y <= by + bh for bx, by, bw, bh in BUSHES)


def spawn(r, p):
    mates = sorted((q for q in r.players.values() if q.team == p.team), key=lambda q: q.pid)
    i = mates.index(p); n = len(mates)
    p.x = BASES[p.team][0]; p.y = BASES[p.team][1] + (i - (n - 1) / 2) * 1.3 * T
    p.ep += 1; p.tpos = time.time() + 2.0  # buộc client chốt lại vị trí theo máy chủ (2s không tự mô phỏng)


def drop_flag(r, p):
    if 0 <= p.carry < len(r.flags):
        f = r.flags[p.carry]; f["c"] = None; f["planted"] = -1; f["x"], f["y"] = p.x, p.y
    p.carry = -1; p.prog = 0.0; p.pf = -1


def take(r, p, k, f):
    was = f["planted"]  # >= 0: lá cờ đang cắm ở căn cứ của đội đó (bị cướp)
    p.carry = k; f["c"] = p; f["planted"] = -1; p.prog = 0.0; p.pf = -1; combat.add_rage(p, RAGE_FLAG)
    r.ev.append(["p", round(p.x), round(p.y), p.team])
    r.ev.append(["nf", 1 if was >= 0 else 0, p.pid, f["letter"], was])
