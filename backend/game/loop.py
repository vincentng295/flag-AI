# -*- coding: utf-8 -*-
"""Một tick mô phỏng trận đấu."""
import math, time
from ..config import AFK_S, BLIFE, BSPEED, CARRY_K, CHARS, COOL, DT, GUN_DMG, HEART_RESPAWN, PLANT_S, PR, RAGE_FLAG, RK_AMMO, RK_COOL, RK_DMG, RK_LIFE, RK_RESPAWN, RK_SEEK, RK_SPEED, RK_SPLASH, RK_TURN, SHIELD_K, SPEED, STEAL_S, SWORD_COOL, SWORD_DASH_T, SWORD_DMG_UP, SWORD_R, SWORD_T, T, UNPLANT_MAX, UNPLANT_R, UNPLANT_S
from ..gamemap import BASES, BASE_R
from ..game import bots
from ..game import combat
from ..game import monsters
from ..game import physics
from ..game import skills


def step(r, live):
    if live:
        skills.ult_tick(r)
    for p in r.players.values():
        if p.down > 0:
            p.act = time.time()  # đang bị đóng băng thì chưa tính AFK
            p.down -= DT; p.fl = False; p.kbt = 0.0; p.dsh = 0.0; p.dgo = False; p.lkt = 0.0
            if p.down <= 0:
                p.hp = p.mhp; p.down = 0; physics.spawn(r, p)
            continue
        if not live:
            p.act = time.time()  # chưa vào giờ chơi thì chưa tính AFK
            continue
        if p.kbt > 0:  # đang bị kiếm đánh bật lùi: máy chủ tự di chuyển, bỏ qua mọi hành động
            nx = p.x + p.kvx * DT
            if not physics.hit_wall(nx, p.y, PR): p.x = nx
            ny = p.y + p.kvy * DT
            if not physics.hit_wall(p.x, ny, PR): p.y = ny
            p.kbt -= DT; p.fl = False; p.sw = 0.0
            if p.kbt <= 0:
                p.kbt = 0.0; p.ep += 1; p.tpos = time.time()
                if p.hop:
                    skills.hop_land(r, p)
                    if p.hopn > 0: skills.start_hop(p)
                    else: p.hop = False
            continue
        if p.dsh > 0:  # kiếm aimlock: đang lao vào địch (máy chủ tự di chuyển, client bám theo), lao xong thì chém ngay
            nx = p.x + p.dvx * DT
            if not physics.hit_wall(nx, p.y, PR): p.x = nx
            ny = p.y + p.dvy * DT
            if not physics.hit_wall(p.x, ny, PR): p.y = ny
            p.dsh -= DT; p.fl = False; p.lkt = max(p.lkt, SWORD_T)
            if p.dsh > DT * 0.5:
                continue
            p.dsh = 0.0; p.dgo = True; p.ep += 1; p.tpos = time.time()
        if p.prog > 0:
            p.act = time.time()  # đang đứng cắm/cướp cờ (phải đứng yên) thì không phải AFK
        if AFK_S > 0 and not p.bot and not p.away and not p.auto and p.team in (0, 1) and time.time() - p.act > AFK_S:
            bots.set_auto(r, p, True)
        if bots.botted(p):
            bots.bot_ai(r, p)
            if p.auto:
                p.ep += 1  # client luôn bám theo vị trí do máy chủ (bot) điều khiển
        if bots.botted(p) or time.time() - p.tpos > 0.5:  # client không gửi vị trí (mất kết nối/đời cũ) thì máy chủ tự mô phỏng
            sp = SPEED * CHARS[p.g][2] * (1 + 0.04 * (p.lv - 1)) * (CARRY_K if p.carry >= 0 else 1) * (CHARS[p.g][3] if physics.in_river(p.x, p.y) else 1) * (SHIELD_K if combat.shielding(p) else 1) * combat.speed_mult(p)
            nx = p.x + p.dx * sp * DT
            if not physics.hit_wall(nx, p.y, PR): p.x = nx
            ny = p.y + p.dy * sp * DT
            if not physics.hit_wall(p.x, ny, PR): p.y = ny
        p.cool -= DT
        p.sw -= DT
        p.lkt -= DT
        dgo = p.dgo and p.w == 1; p.dgo = False  # vừa lao xong: chém luôn (bỏ qua việc nút đã thả)
        fire = p.fire or p.fl or dgo; p.fl = False
        if fire and p.cool <= 0 and p.w == 1 and not combat.shielding(p):
            tg = combat.sword_lock(r, p)
            if tg:  # aimlock: quay mặt về địch gần nhất; địch hơi xa thì lao vào trước rồi mới chém
                ang = math.atan2(tg[1] - p.y, tg[0] - p.x); dd = math.hypot(tg[0] - p.x, tg[1] - p.y)
                p.a = ang; p.lkt = SWORD_T
                if not dgo and dd > tg[2] + PR + 22:
                    run = (dd - (tg[2] + PR + 8)) / SWORD_DASH_T
                    p.dsh = SWORD_DASH_T; p.dvx = math.cos(ang) * run; p.dvy = math.sin(ang) * run
                    continue
            p.cool, p.sw = SWORD_COOL, SWORD_T
            r.ev.append(["m", round(p.x), round(p.y), p.team, p.pid])
            spin = p.g == 1 and p.ut > 0
            srd = SWORD_R * (1.25 if p.g == 7 and p.ut > 0 else 1.0) + (12 if spin else 0)
            for mo in r.mons:
                if mo["alive"] and not monsters.friendly(mo, p.team) and math.hypot(mo["x"] - p.x, mo["y"] - p.y) < srd + mo["r"] + 4 * (p.lv - 1):
                    ang = abs((math.atan2(mo["y"] - p.y, mo["x"] - p.x) - p.a + math.pi) % (2 * math.pi) - math.pi)
                    if spin or ang < 1.05 or math.hypot(mo["x"] - p.x, mo["y"] - p.y) < PR + mo["r"] + 6:
                        combat.hit_mon(r, mo, p.team, p, SWORD_DMG_UP[min(p.up, 3)])
                        if mo["alive"]:
                            combat.knock_mon(mo, p.x, p.y)
            for q in r.players.values():
                if q.team == p.team or q.down > 0:
                    continue
                dd = math.hypot(q.x - p.x, q.y - p.y)
                if dd >= srd + 4 * (p.lv - 1):
                    continue
                ang = abs((math.atan2(q.y - p.y, q.x - p.x) - p.a + math.pi) % (2 * math.pi) - math.pi)
                if spin or dd < PR + 6 or ang < 1.05:
                    if combat.blocked(r, q, p.x, p.y, SWORD_DMG_UP[min(p.up, 3)]):
                        continue
                    q.hp -= combat.dmg_calc(r, q, SWORD_DMG_UP[min(p.up, 3)], p)
                    r.ev.append(["h", round(q.x), round(q.y), q.team])
                    if q.hp <= 0:
                        combat.defeat(r, q, p)
                    else:
                        combat.knock_player(r, q, p)
        elif fire and p.cool <= 0 and p.w == 0 and not combat.shielding(p):
            p.cool = COOL
            r.bullets.append({"x": p.x + math.cos(p.a) * (PR + 3), "y": p.y + math.sin(p.a) * (PR + 3),
                              "vx": math.cos(p.a) * BSPEED, "vy": math.sin(p.a) * BSPEED, "t": p.team, "life": BLIFE, "o": p, "dmg": GUN_DMG[min(p.up, 3)]})
            r.ev.append(["s", round(p.x), round(p.y), p.team, p.pid])
        elif fire and p.cool <= 0 and p.w == 2 and p.rk > 0 and not combat.shielding(p):  # súng tên lửa: bắn 1 quả đuổi mục tiêu
            p.cool = RK_COOL; p.rk -= 1
            r.rockets.append({"x": p.x + math.cos(p.a) * (PR + 8), "y": p.y + math.sin(p.a) * (PR + 8), "a": p.a, "t": p.team,
                              "life": RK_LIFE, "o": p})
            r.ev.append(["rl", round(p.x), round(p.y), p.team, p.pid])
    if not live:
        return
    for p in r.players.values():
        if p.down > 0 or p.kbt > 0:
            continue
        if p.carry >= 0:
            bx, by = BASES[p.team]
            if math.hypot(p.x - bx, p.y - by) < BASE_R:
                p.prog += DT / PLANT_S
                if p.prog >= 1:
                    f = r.flags[p.carry]
                    for g in r.flags:  # đội đã cắm cờ khác: cờ cũ bị thay, quay về vị trí gốc trên map (ai cũng nhặt lại được)
                        if g is not f and g["planted"] == p.team:
                            g["planted"] = -1; g["c"] = None; g["x"], g["y"] = g["hx"], g["hy"]
                            r.ev.append(["nf", 8, p.pid, g["letter"], f["letter"]])
                    used = {g["slot"] for g in r.flags if g["planted"] == p.team}
                    slot = next(i for i in range(4) if i not in used)
                    f["c"] = None; f["planted"] = p.team; f["slot"] = slot
                    f["x"] = bx + (1 if p.team == 0 else -1) * 1.5 * T; f["y"] = by + (slot - 1.5) * 1.1 * T
                    r.ev.append(["pl", round(f["x"]), round(f["y"]), p.team])
                    r.ev.append(["nf", 2, p.pid, f["letter"], p.team]); combat.add_rage(p, RAGE_FLAG)
                    p.carry = -1; p.prog = 0.0
            else:
                p.prog = 0.0
            continue
        if p.un >= 0:  # đang nhổ lá cờ nhà đã cắm
            f = r.flags[p.un]
            if f["planted"] != p.team or r.unp[p.team] >= UNPLANT_MAX or math.hypot(p.x - f["x"], p.y - f["y"]) > UNPLANT_R:
                p.un = -1; p.prog = 0.0  # bỏ đi xa / cờ đã bị cướp: huỷ
            else:
                p.prog += DT / UNPLANT_S
                if p.prog >= 1:
                    # nhổ xong: cờ về vị trí gốc, ai cũng nhặt lại được (kể cả đội vừa nhổ)
                    f["planted"] = -1; f["c"] = None; f["x"], f["y"] = f["hx"], f["hy"]
                    r.unp[p.team] += 1
                    r.ev.append(["nf", 7, p.pid, f["letter"], -1])
                    r.ev.append(["p", round(p.x), round(p.y), p.team])
                    p.un = -1; p.prog = 0.0
                continue
        tgt = -1
        for k, f in enumerate(r.flags):
            if f["c"] is None and f["planted"] != p.team and time.time() >= p.nopick and math.hypot(p.x - f["x"], p.y - f["y"]) < 30:
                tgt = k; break
        if tgt < 0:
            p.prog = 0.0; p.pf = -1
        elif r.flags[tgt]["planted"] == -1:
            physics.take(r, p, tgt, r.flags[tgt])
        else:
            if p.pf != tgt:
                p.pf = tgt; p.prog = 0.0
            p.prog += DT / STEAL_S
            if p.prog >= 1:
                physics.take(r, p, tgt, r.flags[tgt])
    for f in r.flags:
        if f["c"] is not None:
            f["x"], f["y"] = f["c"].x, f["c"].y
    keep = []
    for b in r.bullets:
        b["x"] += b["vx"] * DT; b["y"] += b["vy"] * DT; b["life"] -= DT
        if b["life"] <= 0 or physics.hit_wall(b["x"], b["y"], 2):
            continue
        hit = None
        for p in r.players.values():
            if p.team != b["t"] and p.down <= 0 and math.hypot(p.x - b["x"], p.y - b["y"]) < PR + 3:
                hit = p; break
        if not hit and not b.get("mon"):  # đạn của hiệp sĩ không trúng quái trung lập
            mh = next((mo for mo in r.mons if mo["alive"] and not monsters.friendly(mo, b["t"]) and math.hypot(mo["x"] - b["x"], mo["y"] - b["y"]) < mo["r"] + 3), None)
            if mh:
                combat.hit_mon(r, mh, b["t"], b.get("o"), b.get("dmg", 1))
                continue
        if hit:
            if combat.blocked(r, hit, b["x"], b["y"], b.get("dmg", 1)):
                continue  # khiên chặn: đạn biến mất
            hit.hp -= combat.dmg_calc(r, hit, b.get("dmg", 1), b.get("o"))
            if b.get("slow"):
                combat.slow(hit, 2.0, 0.6)  # axit dính người: chậm 40% trong 2 giây
            r.ev.append(["h", round(hit.x), round(hit.y), hit.team])
            if hit.hp <= 0:
                combat.defeat(r, hit, None if b.get("mon") else b["o"])
            continue
        keep.append(b)
    r.bullets = keep
    if live:
        rocket_step(r); pickup_step(r)
        monsters.mon_step(r); monsters.orb_step(r)
        if r.space:
            monsters.meteor_step(r)


def rocket_explode(r, rk):
    """Tên lửa nổ: mọi địch (người + quái không cùng đội) trong bán kính RK_SPLASH mất RK_DMG máu."""
    x, y, t, o = rk["x"], rk["y"], rk["t"], rk["o"]
    r.ev.append(["x", round(x), round(y), t])
    for q in list(r.players.values()):
        if q.team == t or q.down > 0 or math.hypot(q.x - x, q.y - y) > RK_SPLASH + PR:
            continue
        if combat.blocked(r, q, x, y, RK_DMG):
            continue
        q.hp -= combat.dmg_calc(r, q, RK_DMG, o)
        r.ev.append(["h", round(q.x), round(q.y), q.team])
        if q.hp <= 0:
            combat.defeat(r, q, o)
    for mo in r.mons:
        if mo["alive"] and not monsters.friendly(mo, t) and math.hypot(mo["x"] - x, mo["y"] - y) <= RK_SPLASH + mo["r"]:
            combat.hit_mon(r, mo, t, o, RK_DMG)


def rocket_step(r):
    keep = []
    for rk in r.rockets:
        rk["life"] -= DT
        # tìm mục tiêu gần nhất trong tầm: người chơi địch (còn sống) hoặc quái không cùng đội
        tg, bd = None, RK_SEEK
        for q in r.players.values():
            if q.team != rk["t"] and q.down <= 0 and (not physics.in_bush(q.x, q.y) or combat.owl_on(r, rk["t"])):  # không dò được người đang núp bụi cỏ
                d = math.hypot(q.x - rk["x"], q.y - rk["y"])
                if d < bd:
                    tg, bd = (q.x, q.y, PR), d
        for mo in r.mons:
            if mo["alive"] and not monsters.friendly(mo, rk["t"]):
                d = math.hypot(mo["x"] - rk["x"], mo["y"] - rk["y"])
                if d < bd:
                    tg, bd = (mo["x"], mo["y"], mo["r"]), d
        if tg:
            da = (math.atan2(tg[1] - rk["y"], tg[0] - rk["x"]) - rk["a"] + math.pi) % (2 * math.pi) - math.pi
            rk["a"] += max(-RK_TURN * DT, min(RK_TURN * DT, da))
        rk["x"] += math.cos(rk["a"]) * RK_SPEED * DT; rk["y"] += math.sin(rk["a"]) * RK_SPEED * DT
        if physics.hit_wall(rk["x"], rk["y"], 3):
            rocket_explode(r, rk); continue
        boom = any(q.team != rk["t"] and q.down <= 0 and math.hypot(q.x - rk["x"], q.y - rk["y"]) < PR + 6 for q in r.players.values()) \
            or any(mo["alive"] and not monsters.friendly(mo, rk["t"]) and math.hypot(mo["x"] - rk["x"], mo["y"] - rk["y"]) < mo["r"] + 6 for mo in r.mons)
        if boom:
            rocket_explode(r, rk); continue
        if rk["life"] > 0:
            keep.append(rk)
    r.rockets = keep


def pickup_step(r):
    """Tim hồi máu (6 chỗ cố định, hồi lại sau HEART_RESPAWN giây) và súng tên lửa (4 chỗ ở 4 góc, nhặt được 10 đạn)."""
    for h in r.hearts:
        if h["t"] > 0:
            h["t"] -= DT
            continue
        got = next((p for p in r.players.values() if p.down <= 0 and p.hp < p.mhp and math.hypot(p.x - h["x"], p.y - h["y"]) < 30), None)
        if got:
            got.hp = min(got.mhp, got.hp + 1); h["t"] = HEART_RESPAWN
            r.ev.append(["o", round(got.x), round(got.y), got.team])
    for k in r.rkp:
        if k["t"] > 0:
            k["t"] -= DT
            continue
        got = next((p for p in r.players.values() if (not p.bot or p.rk <= 3) and p.down <= 0 and p.rk < RK_AMMO and math.hypot(p.x - k["x"], p.y - k["y"]) < 32), None)
        if got:
            got.rk = RK_AMMO; k["t"] = RK_RESPAWN
            r.ev.append(["p", round(got.x), round(got.y), got.team])
