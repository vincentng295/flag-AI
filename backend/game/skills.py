# -*- coding: utf-8 -*-
"""Tuyệt chiêu của nhân vật."""
import math, time
from ..config import DT, EAGLE_CH, EAGLE_DMG, EAGLE_L, FROG_L, HOP_D, HOP_T, PR, RAGE_MAX, ROAR_R, SHIELD_HP, SHIELD_REGEN, SHOCK_R, SNOW_R, ULT_ATK
from ..game import bots
from ..game import combat
from ..game import monsters
from ..game import physics


def start_hop(p):
    """Thỏ: một cú nhảy lướt HOP_D px trong ~HOP_T giây (máy chủ tự di chuyển như bị bật lùi, nhưng bất tử)."""
    p.hopn -= 1; p.hop = True
    d = math.hypot(p.dx, p.dy)
    ax, ay = (p.dx / d, p.dy / d) if d > 0.1 else (math.cos(p.a), math.sin(p.a))
    p.kvx, p.kvy = ax * HOP_D / HOP_T, ay * HOP_D / HOP_T
    p.kbt = HOP_T - 0.01; p.inv = HOP_T + 0.1
    p.sw = 0.0; p.fl = False; p.prog = 0.0; p.pf = -1; p.un = -1; p.ep += 1


def hop_land(r, p):
    r.ev.append(["ult", 2, round(p.x), round(p.y), p.team, p.pid])
    for q in r.players.values():
        if q.team != p.team and q.team in (0, 1) and q.down <= 0 and math.hypot(q.x - p.x, q.y - p.y) < 60 + PR:
            combat.stun(q, 0.5)


def shockwave(r, p):
    """Voi Giậm Đất: sóng xung kích SHOCK_R, 2 sát thương, đẩy lùi, choáng, làm chậm 30% trong 3 giây."""
    for q in r.players.values():
        if q.team == p.team or q.team not in (0, 1) or q.down > 0 or math.hypot(q.x - p.x, q.y - p.y) > SHOCK_R + PR:
            continue
        if not bots.clear_shot(p.x, p.y, q.x, q.y) or combat.blocked(r, q, p.x, p.y, 2):
            continue
        q.hp -= combat.dmg_calc(r, q, 2, p)
        r.ev.append(["h", round(q.x), round(q.y), q.team])
        if q.hp <= 0:
            combat.defeat(r, q, p)
        else:
            combat.knock_player(r, q, p); combat.slow(q, 3.0, 0.7)
    for mo in r.mons:
        if mo["alive"] and not monsters.friendly(mo, p.team) and math.hypot(mo["x"] - p.x, mo["y"] - p.y) <= SHOCK_R + mo["r"] and bots.clear_shot(p.x, p.y, mo["x"], mo["y"]):
            combat.hit_mon(r, mo, p.team, p, 3 if mo["t"] in (0, 1) else 2)
            if mo["alive"]:
                combat.knock_mon(mo, p.x, p.y)


def frog_tongue(r, p):
    """Ếch Lưỡi Thần: kéo địch đầu tiên trên đường về sát mình, choáng 1s; đang vác cờ thì rơi cờ. Trượt/bị khiên chặn trả lại 50 nộ."""
    ca, sa = math.cos(p.a), math.sin(p.a)
    best, bp = None, 1e9
    for q in r.players.values():
        if q.team == p.team or q.team not in (0, 1) or q.down > 0 or q.inv > 0:
            continue
        dx, dy = q.x - p.x, q.y - p.y
        pr = dx * ca + dy * sa
        if 0 <= pr <= FROG_L and abs(-dx * sa + dy * ca) < PR + 8 and pr < bp and bots.clear_shot(p.x, p.y, q.x, q.y):
            best, bp = q, pr
    end = bp if best else FROG_L
    r.ev.append(["ulf", round(p.x), round(p.y), round(p.x + ca * end), round(p.y + sa * end), p.team, 8])
    if best is None or combat.blocked(r, best, p.x, p.y):
        return False
    nx, ny = p.x + ca * (PR * 2 + 4), p.y + sa * (PR * 2 + 4)
    if not physics.hit_wall(nx, ny, PR):
        best.x, best.y = nx, ny
    if best.carry >= 0:
        r.ev.append(["nf", 3, best.pid, r.flags[best.carry]["letter"], -1])
        physics.drop_flag(r, best)
        r.ev.append(["p", round(best.x), round(best.y), best.team])
    combat.stun(best, 1.0); best.ep += 1; best.tpos = time.time() + 2.0
    return True


def eagle_fire(r, p):
    """Đại Bàng: tia xuyên người tầm EAGLE_L, EAGLE_DMG sát thương, dừng ở tường, khiên chặn được."""
    cx, sy = math.cos(p.ca), math.sin(p.ca)
    end = EAGLE_L
    for i in range(1, int(EAGLE_L // 8) + 1):
        if physics.hit_wall(p.x + cx * i * 8, p.y + sy * i * 8, 2):
            end = (i - 1) * 8; break
    for q in r.players.values():
        if q.team == p.team or q.team not in (0, 1) or q.down > 0:
            continue
        dx, dy = q.x - p.x, q.y - p.y
        if 0 <= dx * cx + dy * sy <= end and abs(-dx * sy + dy * cx) < PR + 5 and not combat.blocked(r, q, p.x, p.y, EAGLE_DMG):
            q.hp -= combat.dmg_calc(r, q, EAGLE_DMG, p)
            r.ev.append(["h", round(q.x), round(q.y), q.team])
            if q.hp <= 0:
                combat.defeat(r, q, p)
    for mo in r.mons:
        if mo["alive"] and not monsters.friendly(mo, p.team):
            dx, dy = mo["x"] - p.x, mo["y"] - p.y
            if 0 <= dx * cx + dy * sy <= end and abs(-dx * sy + dy * cx) < mo["r"] + 5:
                combat.hit_mon(r, mo, p.team, p, EAGLE_DMG)
    r.ev.append(["ulf", round(p.x), round(p.y), round(p.x + cx * end), round(p.y + sy * end), p.team, 9])


def use_ult(r, p):
    """Dùng tuyệt chiêu khi nộ đầy. Trả về True nếu kích hoạt được."""
    if r.phase != "play" or p.team not in (0, 1) or p.down > 0 or p.kbt > 0 or p.rage < RAGE_MAX or p.ut > 0 or p.ch > 0 or p.hopn > 0:
        return False
    if p.g in ULT_ATK and p.carry >= 0:
        return False
    g = p.g; keep = 0.0
    r.ev.append(["ult", g, round(p.x), round(p.y), p.team, p.pid])
    if g == 0: p.ut = 4.0
    elif g == 1: p.ut = 5.0; p.hp = min(p.mhp, p.hp + 2)
    elif g == 2: p.ut = 4.0; p.hopn = 3; start_hop(p)
    elif g == 3: p.ut = 6.0
    elif g == 4: shockwave(r, p)
    elif g == 5: p.ut = 5.0; p.ux, p.uy = p.x, p.y
    elif g == 6:
        tg, bd = None, 220.0
        for q in r.players.values():
            d = math.hypot(q.x - p.x, q.y - p.y)
            if q.team != p.team and q.team in (0, 1) and q.down <= 0 and d < bd and bots.clear_shot(p.x, p.y, q.x, q.y):
                tg, bd = q, d
        if tg:
            for dist in (PR * 2 + 6, PR * 2 + 14, PR * 2 + 2):
                nx, ny = tg.x - math.cos(tg.a) * dist, tg.y - math.sin(tg.a) * dist
                if not physics.hit_wall(nx, ny, PR):
                    p.x, p.y = nx, ny; p.a = math.atan2(tg.y - ny, tg.x - nx); break
            p.ep += 1; p.tpos = time.time() + 2.0
        p.ut = 4.0; p.bs = True
    elif g == 7:
        for q in r.players.values():
            if q.team != p.team and q.team in (0, 1) and q.down <= 0 and math.hypot(q.x - p.x, q.y - p.y) < ROAR_R + PR:
                combat.stun(q, 0.8)
        p.ut = 5.0; p.hc = 0
    elif g == 8:
        if not frog_tongue(r, p): keep = 50.0
    elif g == 9:
        p.ch = EAGLE_CH; p.ca = p.a
    p.rage = keep
    return True


def bot_ult(r, p):
    """Bot dùng tuyệt chiêu theo tình huống đơn giản (không áp dụng cho bot thay người AFK/rời trận)."""
    if p.rage < RAGE_MAX or p.ut > 0 or p.ch > 0 or p.hopn > 0 or p.kbt > 0 or (p.g in ULT_ATK and p.carry >= 0):
        return
    foes = [q for q in r.players.values() if q.team != p.team and q.team in (0, 1) and q.down <= 0]
    near = lambda R: [q for q in foes if math.hypot(q.x - p.x, q.y - p.y) < R]
    g = p.g; ok = False
    if g in (0, 2): ok = p.carry >= 0 and bool(near(300))
    elif g in (1, 4, 7): ok = len(near(130)) >= 2 or (bool(near(110)) and p.hp <= 1)
    elif g == 3: ok = bool(near(350))
    elif g == 5: ok = len(near(140)) >= 2
    elif g == 6: ok = bool(near(220))
    elif g == 8:
        cs = [q for q in foes if q.carry >= 0 and 60 < math.hypot(q.x - p.x, q.y - p.y) < FROG_L - 20 and bots.clear_shot(p.x, p.y, q.x, q.y)]
        if cs:
            q = min(cs, key=lambda q: math.hypot(q.x - p.x, q.y - p.y)); p.a = math.atan2(q.y - p.y, q.x - p.x); ok = True
    elif g == 9:
        cs = [q for q in foes if 150 < math.hypot(q.x - p.x, q.y - p.y) < EAGLE_L - 100 and bots.clear_shot(p.x, p.y, q.x, q.y)]
        if cs:
            q = min(cs, key=lambda q: math.hypot(q.x - p.x, q.y - p.y)); p.a = math.atan2(q.y - p.y, q.x - p.x); ok = True
    if ok:
        use_ult(r, p)


def ult_tick(r):
    """Mỗi tick: đếm ngược hiệu lực tuyệt chiêu, xử lý yêu cầu bấm chiêu, vùng Bão Tuyết và tia ngắm của Đại Bàng."""
    pl = [p for p in r.players.values() if p.team in (0, 1)]
    for p in pl:
        if p.down > 0:
            p.ur = False; continue
        p.shp = min(SHIELD_HP, p.shp + DT / SHIELD_REGEN)
        p.ut = max(0.0, p.ut - DT); p.inv = max(0.0, p.inv - DT); p.slw = max(0.0, p.slw - DT); p.zb = max(0.0, p.zb - DT)
        if p.fz > 0: p.fz = max(0.0, p.fz - DT)
        if p.g == 6 and p.ut <= 0: p.bs = False
        if p.bot and not (p.auto or p.away or p.proxy):
            bot_ult(r, p)
        if p.ur:
            p.ur = False; use_ult(r, p)
        if p.ch > 0:  # Đại Bàng ngắm: 0.6s, khoá hướng ở 0.2s cuối (bot tự ngắm địch gần nhất)
            if p.kbt > 0:
                p.ch = 0.0
            else:
                if p.ch > 0.2:
                    p.ca = p.a
                    if p.bot:
                        fs = [q for q in pl if q.team != p.team and q.down <= 0 and math.hypot(q.x - p.x, q.y - p.y) < EAGLE_L]
                        if fs:
                            q = min(fs, key=lambda q: math.hypot(q.x - p.x, q.y - p.y)); p.ca = math.atan2(q.y - p.y, q.x - p.x)
                p.ch -= DT
                if p.ch <= 0:
                    p.ch = 0.0; eagle_fire(r, p)
    for p in pl:  # Bão Tuyết: địch trong vùng chậm 40% và bị đóng băng sau ~2s; đồng đội +15% tốc độ
        if p.g == 5 and p.ut > 0 and p.down <= 0:
            for q in pl:
                if q.down > 0 or math.hypot(q.x - p.ux, q.y - p.uy) > SNOW_R:
                    continue
                if q.team == p.team:
                    q.zb = max(q.zb, 0.25)
                else:
                    combat.slow(q, 0.25, 0.6); q.fz += 2 * DT
                    if q.fz >= 2.0:
                        combat.stun(q, 1.0); q.fz = -3.0
