# -*- coding: utf-8 -*-
"""Quái, hiệp sĩ, thần giữ cờ, thiên thạch."""
import math, random, time
from ..config import BSPEED, DT, GUARD_R, GUARD_SP, H, LASER_RANGE, PR, W, ZOMBIE_N
from ..gamemap import BASES, BASE_R
from ..models import new_ai
from ..game import bots
from ..game import combat
from ..game import navigation
from ..game import physics


MON = {0: dict(hp=3, sp=70, r=14, dmg=1, pts=10, exp=(1, 2), heal=0.12, rt=25),    # slime
       1: dict(hp=2, sp=120, r=12, dmg=1, pts=15, exp=(1, 3), heal=0.12, rt=25),   # dơi
       2: dict(hp=14, sp=45, r=26, dmg=2, pts=60, exp=(5, 8), heal=1.0, rt=45),    # golem (trùm giữa bản đồ)
       3: dict(hp=25, sp=GUARD_SP, r=GUARD_R, dmg=2, pts=80, exp=(6, 9), heal=1.0, rt=45),  # thần giữ cờ: đi dạo quanh cờ, bắn laze, bị bắn thì đuổi
       4: dict(hp=6, sp=110, r=16, dmg=1, pts=25, exp=(3, 5), heal=0.3, rt=0),
       5: dict(hp=5, sp=85, r=14, dmg=1, pts=15, exp=(1, 3), heal=0.1, rt=30)}  # zombie (chỉ map ban đêm): lang thang, đuổi người; có đội cắm cờ thì cả bầy xông về nhà đội đó  # hiệp sĩ canh căn cứ của một đội (chết là mất hẳn trong round, không hồi sinh)
KNIGHT_N, KNIGHT_RING = 5, 100.0                   # số hiệp sĩ mỗi đội, bán kính vòng tuần tra quanh căn cứ
KNIGHT_SEE = BASE_R + 170.0                        # địch vào trong tầm này (tính từ tâm căn cứ) thì hiệp sĩ lao ra chặn
KNIGHT_LEASH = BASE_R + 300.0                      # không đuổi quá xa căn cứ: vượt ngưỡng này là quay về vị trí gác
KNIGHT_ORBIT = 0.35                                # tốc độ đi vòng quanh căn cứ khi tuần tra (rad/giây)
KNIGHT_MELEE = PR + 16 + 30                        # xa hơn mức này (khỏi tầm cận chiến) thì hiệp sĩ bắn súng bong bóng
KNIGHT_GUN_RANGE, KNIGHT_GUN_CD = 360.0, 1.4       # tầm và hồi chiêu súng của hiệp sĩ (1 sát thương/viên)
KNIGHT_LOSE = 520.0                                # địch cách hiệp sĩ xa hơn mức này = chạy thoát -> về lại căn cứ
class _MonOwner:
    """Chủ đạn của quái/hiệp sĩ: không phải người chơi nên không có thống kê, hạ người thì tính là 'bởi quái vật'."""
    pid = -1


MON_OWNER = _MonOwner()
def friendly(mo, team):
    """Hiệp sĩ cùng đội với người bắn/chém thì không bị trúng đòn."""
    return mo.get("tm", -1) == team


def mon_pack(mo):
    return [mo["id"], mo["t"], round(mo["x"]), round(mo["y"]), mo["hp"], round(mo["ch"], 2), round(mo["la"], 2), round(mo["fl"], 2), round(mo["L"]), mo.get("tm", -1), round(mo.get("wu", 0.0), 2), round(mo.get("da", 0.0), 2), round(mo.get("fx", 0.0), 2)]


def make_mons(r):
    """Đầu mỗi round: 4 slime + 4 dơi đặt đối xứng hai đội, 1 golem ở giữa, mỗi lá cờ có 1 thần giữ cờ bắn laze,
    mỗi đội có 5 hiệp sĩ tuần tra quanh căn cứ (không hồi sinh)."""
    r.mons, r.orbs, r.kp = [], [], [0, 0]
    r.mets, r.mcd = [], 8.0
    def free(x, y, rad):
        return not physics.hit_wall(x, y, rad + 6) and all(math.hypot(x - b[0], y - b[1]) > 450 for b in BASES)
    def add(t, x, y):
        c = MON[t]
        r.mons.append({"id": len(r.mons), "t": t, "x": x, "y": y, "hx": x, "hy": y, "hp": c["hp"], "mhp": c["hp"],
                       "r": c["r"], "cd": 0.0, "alive": True, "rt": 0.0, "ch": 0.0, "fl": 0.0, "lcd": 2.0, "la": 0.0, "L": 0.0,
                       "ax": x, "ay": y, "ag": None, "wt": 0.0, "ws": 0.0, "wx": x, "wy": y, "kbt": 0.0, "kvx": 0.0, "kvy": 0.0, "stun": 0.0,
                       "tm": -1, "pa": 0.0, "gcd": 0.0})
    for t in (0, 0, 1, 1):
        for _ in range(80):
            x, y = random.uniform(0.15, 0.85) * W, random.uniform(0.15, 0.85) * H
            if free(x, y, 14) and free(W - x, H - y, 14):
                add(t, x, y); add(t, W - x, H - y); break
    for _ in range(80):
        x, y = W / 2 + random.uniform(-160, 160), H / 2 + random.uniform(-160, 160)
        if free(x, y, 26):
            add(2, x, y); break
    if r.night:  # map ban đêm: zombie rải đối xứng khắp bản đồ
        for _ in range(ZOMBIE_N // 2):
            for _ in range(80):
                x, y = random.uniform(0.1, 0.9) * W, random.uniform(0.1, 0.9) * H
                if free(x, y, 14) and free(W - x, H - y, 14):
                    add(5, x, y); add(5, W - x, H - y); break
    for fi, f in enumerate(r.flags):  # mỗi lá cờ có một thần giữ cờ đứng cạnh
        for _ in range(40):
            a = random.uniform(0, 6.283); x, y = f["x"] + math.cos(a) * 85, f["y"] + math.sin(a) * 85
            if not physics.hit_wall(x, y, 28):
                add(3, x, y)
                r.mons[-1]["ax"], r.mons[-1]["ay"] = f["x"], f["y"]  # mốc đi dạo = vị trí lá cờ
                r.mons[-1]["fi"] = fi  # chỉ số lá cờ thần này canh
                break
    for team in (0, 1):  # hiệp sĩ canh căn cứ: xếp đều quanh căn cứ, góc xuất phát ngẫu nhiên
        bx, by = BASES[team]; a0 = random.uniform(0, 6.283)
        for k in range(KNIGHT_N):
            a = a0 + k * 6.283185 / KNIGHT_N
            x, y = bx + math.cos(a) * KNIGHT_RING, by + math.sin(a) * KNIGHT_RING
            add(4, x, y)
            r.mons[-1]["tm"] = team; r.mons[-1]["pa"] = a


LASER_CHARGE, LASER_CD, LASER_DMG = 0.9, 2.6, 2
GUARD_FOLLOW_D = 110.0  # thần giữ cờ bám theo người đang vác lá cờ của nó, giữ khoảng cách này (vẫn bắn laze)
GUARD_WANDER, GUARD_LOSE, GUARD_LEASH = 120.0, 560.0, 650.0  # bán kính đi dạo / khoảng cách "chạy thoát" / dây xích tối đa quanh cờ
def laser_step(r, mo):
    """Thần giữ cờ: ngắm người gần nhất, nạp 0.9s (khoá hướng ở 0.35s cuối) rồi bắn tia laze xuyên người, dừng ở tường."""
    mo["fl"] = max(0.0, mo["fl"] - DT); mo["lcd"] -= DT
    tgt, bd = None, LASER_RANGE
    for p in r.players.values():
        d = math.hypot(p.x - mo["x"], p.y - mo["y"])
        if p.down <= 0 and d < bd:
            tgt, bd = p, d
    ch = mo["ch"]
    if ch <= 0 and tgt and mo["lcd"] <= 0:
        ch = LASER_CHARGE
    if ch > 0:
        if ch > 0.35 and tgt:
            mo["la"] = math.atan2(tgt.y - mo["y"], tgt.x - mo["x"])
        ca, sa = math.cos(mo["la"]), math.sin(mo["la"]); L = 0.0
        while L < 520 and not physics.hit_wall(mo["x"] + ca * L, mo["y"] + sa * L, 3):
            L += 20
        mo["L"] = L; ch -= DT
        if ch <= 0:
            ch = 0.0; mo["fl"] = 0.3; mo["lcd"] = LASER_CD
            for p in r.players.values():
                dx, dy = p.x - mo["x"], p.y - mo["y"]
                if p.down <= 0 and 0 <= dx * ca + dy * sa <= L and abs(-dx * sa + dy * ca) < PR + 7:
                    if combat.blocked(r, p, mo["x"], mo["y"], LASER_DMG):
                        continue
                    p.hp -= combat.dmg_calc(r, p, LASER_DMG)
                    r.ev.append(["h", round(p.x), round(p.y), p.team])
                    if p.hp <= 0:
                        combat.defeat(r, p)
    mo["ch"] = ch


def mon_move(mo, tx, ty, sp, stop=4.0):
    d = math.hypot(tx - mo["x"], ty - mo["y"])
    if d <= stop:
        return
    a = math.atan2(ty - mo["y"], tx - mo["x"]); st = min(sp * DT, d)
    nx = mo["x"] + math.cos(a) * st
    if not physics.hit_wall(nx, mo["y"], mo["r"]): mo["x"] = nx
    ny = mo["y"] + math.sin(a) * st
    if not physics.hit_wall(mo["x"], ny, mo["r"]): mo["y"] = ny


def guard_step(r, mo, c):
    """Thần giữ cờ: bị bắn/chém thì đuổi người đó tới khi họ thoát (xa > GUARD_LOSE, ngã, hoặc kéo quá xa cờ);
    bình thường thì đi dạo ngẫu nhiên quanh lá cờ. Đứng yên khi đang nạp laze. Trả về (người gần nhất, khoảng cách) để đánh cận chiến."""
    fi = mo.get("fi", -1)  # lá cờ mà thần này canh: có người vác thì bám theo cho tới khi họ về tới sân đội mình
    car = r.flags[fi]["c"] if 0 <= fi < len(r.flags) else None
    fol = car is not None and car.down <= 0 and math.hypot(car.x - BASES[car.team][0], car.y - BASES[car.team][1]) >= BASE_R
    if fol:
        mo["ag"] = None
    tg = mo["ag"]
    if tg is not None:
        if (tg not in r.players.values() or tg.down > 0
                or math.hypot(tg.x - mo["x"], tg.y - mo["y"]) > GUARD_LOSE
                or math.hypot(tg.x - mo["ax"], tg.y - mo["ay"]) > GUARD_LEASH):
            mo["ag"] = tg = None  # người chơi đã thoát -> quay về đi dạo
    if mo["ch"] <= 0:  # đang nạp laze thì đứng yên để ngắm
        if fol:
            mon_move(mo, car.x, car.y, c["sp"], stop=GUARD_FOLLOW_D)
        elif tg is not None:
            mon_move(mo, tg.x, tg.y, c["sp"], stop=PR + mo["r"] - 2)
        elif math.hypot(mo["ax"] - mo["x"], mo["ay"] - mo["y"]) > GUARD_WANDER * 1.5:
            mon_move(mo, mo["ax"], mo["ay"], c["sp"] * 0.8)  # đi quá xa cờ (sau khi đuổi) -> về lại
        elif mo["wt"] > 0:
            mo["wt"] -= DT  # đang nghỉ
        elif math.hypot(mo["wx"] - mo["x"], mo["wy"] - mo["y"]) < 8 or mo["ws"] > 4.0:
            mo["wt"], mo["ws"] = random.uniform(1.0, 3.0), 0.0  # tới nơi (hoặc kẹt tường) -> nghỉ rồi chọn điểm mới
            for _ in range(12):
                a, d = random.uniform(0, 6.283), GUARD_WANDER * math.sqrt(random.random())
                x, y = mo["ax"] + math.cos(a) * d, mo["ay"] + math.sin(a) * d
                if not physics.hit_wall(x, y, mo["r"] + 4):
                    mo["wx"], mo["wy"] = x, y; break
            else:
                mo["wx"], mo["wy"] = mo["x"], mo["y"]
        else:
            mo["ws"] += DT
            mon_move(mo, mo["wx"], mo["wy"], c["sp"] * 0.5)
    near, bd = None, 1e9
    for p in r.players.values():
        d = math.hypot(p.x - mo["x"], p.y - mo["y"])
        if p.down <= 0 and d < bd:
            near, bd = p, d
    return near, bd


def knight_step(r, mo, c):
    """Hiệp sĩ: đi vòng quanh căn cứ đội mình; địch lại gần căn cứ (hoặc bắn/chém nó) thì lao ra đánh cận chiến,
    đuổi tới khi địch ngã / chạy thoát / bị kéo quá xa căn cứ thì quay về vị trí gác. Trả về (mục tiêu, khoảng cách)."""
    bx, by = BASES[mo["tm"]]
    mo["gcd"] -= DT
    tg = mo["ag"]
    if tg is not None and (tg not in r.players.values() or tg.down > 0 or tg.team == mo["tm"]
                           or math.hypot(tg.x - bx, tg.y - by) > KNIGHT_LEASH
                           or math.hypot(tg.x - mo["x"], tg.y - mo["y"]) > KNIGHT_LOSE):
        mo["ag"] = tg = None
    if tg is None:
        bd = KNIGHT_SEE
        for p in r.players.values():
            d = math.hypot(p.x - bx, p.y - by)
            if p.team != mo["tm"] and p.down <= 0 and d < bd:
                tg, bd = p, d
    if tg is not None:
        mon_move(mo, tg.x, tg.y, c["sp"], stop=PR + mo["r"] - 2)
        d = math.hypot(tg.x - mo["x"], tg.y - mo["y"])
        if KNIGHT_MELEE < d <= KNIGHT_GUN_RANGE and mo["gcd"] <= 0:  # địch ngoài tầm cận chiến: vừa đuổi vừa bắn
            a = math.atan2(tg.y - mo["y"], tg.x - mo["x"]); ca, sa = math.cos(a), math.sin(a); L = 0.0
            while L < d and not physics.hit_wall(mo["x"] + ca * L, mo["y"] + sa * L, 3):
                L += 16
            if L >= d:  # không bị tường chắn
                mo["gcd"] = KNIGHT_GUN_CD; a += random.uniform(-0.08, 0.08)
                r.bullets.append({"x": mo["x"] + math.cos(a) * (mo["r"] + 3), "y": mo["y"] + math.sin(a) * (mo["r"] + 3),
                                  "vx": math.cos(a) * BSPEED, "vy": math.sin(a) * BSPEED, "t": mo["tm"],
                                  "life": (KNIGHT_GUN_RANGE + 40) / BSPEED, "o": MON_OWNER, "mon": True})
                r.ev.append(["s", round(mo["x"]), round(mo["y"]), mo["tm"], -1])
        return tg, d
    mo["pa"] = (mo["pa"] + KNIGHT_ORBIT * DT) % 6.283185  # điểm gác trượt dần quanh căn cứ
    mon_move(mo, bx + math.cos(mo["pa"]) * KNIGHT_RING, by + math.sin(mo["pa"]) * KNIGHT_RING, c["sp"] * 0.8)
    return None, 1e9


def zombie_step(r, mo, c):
    """Zombie: bình thường lang thang quanh chỗ xuất hiện, thấy người trong 330px thì đuổi. Khi có đội đã cắm cờ thì cả bầy xông về
    căn cứ của đội đó (đi vòng tường bằng A*), chỉ dừng lại đánh người trong 220px; tới nhà thì quanh quẩn đánh ai ở đó."""
    rush = [t for t in (0, 1) if any(f["planted"] == t for f in r.flags)]
    tg, bd = None, (220.0 if rush else 330.0)
    for p in r.players.values():
        d = math.hypot(p.x - mo["x"], p.y - mo["y"])
        if p.down <= 0 and d < bd and (rush or math.hypot(p.x - mo["hx"], p.y - mo["hy"]) < 520):
            tg, bd = p, d
    if tg:
        mon_move(mo, tg.x, tg.y, c["sp"] * 1.1 * DT / DT, 4.0)
        return tg, bd
    if rush:
        bx, by = min((BASES[t] for t in rush), key=lambda b: math.hypot(b[0] - mo["x"], b[1] - mo["y"]))
        if math.hypot(bx - mo["x"], by - mo["y"]) > BASE_R * 0.55:
            ai = mo.setdefault("ai", new_ai())
            wx, wy = navigation.nav_steer(ai, mo["x"], mo["y"], bx, by, time.time())
            mon_move(mo, wx, wy, c["sp"] * 1.15, 4.0)
            return None, 300.0
    now = time.time()  # lang thang quanh điểm mốc (chỗ xuất hiện, hoặc quanh nhà địch khi đã tới nơi)
    ox, oy = (bx, by) if rush else (mo["hx"], mo["hy"])
    if now >= mo["ws"]:
        a = random.uniform(0, 6.283); rr = random.uniform(10, BASE_R * 0.5 if rush else 90)
        mo["wx"], mo["wy"] = ox + math.cos(a) * rr, oy + math.sin(a) * rr; mo["ws"] = now + random.uniform(1.5, 3.5)
    mon_move(mo, mo["wx"], mo["wy"], c["sp"] * 0.6, 6.0)
    return None, 300.0


MET_R, MET_T, MET_DMG = 70.0, 1.3, 2   # thiên thạch: bán kính nổ / thời gian cảnh báo / sát thương (trúng cả hai đội)
def add_meteor(r, x, y, rad=MET_R, t=MET_T):
    r.mets.append({"x": x, "y": y, "r": rad, "t": t, "tt": t})


def meteor_step(r):
    """Map ngoài vũ trụ: cứ 6-10 giây một thiên thạch rơi gần một người chơi ngoài căn cứ (vòng đỏ báo trước 1.3s); trúng mất 2 máu, cả hai đội."""
    r.mcd -= DT
    if r.mcd <= 0:
        r.mcd = random.uniform(6.0, 10.0)
        cand = [p for p in r.players.values() if p.team in (0, 1) and p.down <= 0
                and all(math.hypot(p.x - b[0], p.y - b[1]) > BASE_R + 60 for b in BASES)]
        if cand:
            p = random.choice(cand); a, d = random.uniform(0, 6.283), random.uniform(0, 90)
            add_meteor(r, p.x + math.cos(a) * d, p.y + math.sin(a) * d)
    keep = []
    for m in r.mets:
        m["t"] -= DT
        if m["t"] > 0:
            keep.append(m); continue
        r.ev.append(["met", round(m["x"]), round(m["y"]), round(m["r"])])
        for q in list(r.players.values()):
            if q.team in (0, 1) and q.down <= 0 and math.hypot(q.x - m["x"], q.y - m["y"]) < m["r"] + PR:
                q.hp -= combat.dmg_calc(r, q, MET_DMG)
                r.ev.append(["h", round(q.x), round(q.y), q.team])
                if q.hp <= 0:
                    combat.defeat(r, q)
    r.mets = keep


def space_ability(r, mo, c):
    """Quái ngoài hành tinh (map vũ trụ). Trả về True nếu tick này quái đang gồng/lao (bỏ qua đuổi + đánh thường).
    - slime -> Sên Axit: phun cục axit (1 sát thương, làm chậm 2s) từ xa; chết thì nổ axit.
    - dơi -> Đĩa bay: gồng 0.5s (vạch đỏ báo hướng) rồi lao thẳng rất nhanh 0.4s, trúng mất 1 máu.
    - golem -> Quái Sao Chổi: cứ 7s gọi thiên thạch rơi xuống tối đa 3 người ở gần (nhắm trước hướng đang chạy)."""
    t = mo["t"]
    mo["gcd"] -= DT
    mo["fx"] = max(0.0, mo.get("fx", 0.0) - DT)
    ps = [p for p in r.players.values() if p.team in (0, 1) and p.down <= 0]

    def nearest(R, los=False):
        best, bd = None, R
        for p in ps:
            d = math.hypot(p.x - mo["x"], p.y - mo["y"])
            if d < bd and (not los or bots.clear_shot(mo["x"], mo["y"], p.x, p.y)):
                best, bd = p, d
        return best
    if t == 1:
        if mo.get("wu", 0.0) > 0:
            mo["wu"] -= DT
            if mo["wu"] <= 0:
                mo["wu"] = 0.0; mo["ds"] = 0.4; mo["dh"] = False
            return True
        if mo.get("ds", 0.0) > 0:
            sp = c["sp"] * 3.4 * DT; a = mo["da"]
            nx = mo["x"] + math.cos(a) * sp
            if not physics.hit_wall(nx, mo["y"], mo["r"]): mo["x"] = nx
            ny = mo["y"] + math.sin(a) * sp
            if not physics.hit_wall(mo["x"], ny, mo["r"]): mo["y"] = ny
            if not mo.get("dh"):
                for p in ps:
                    if math.hypot(p.x - mo["x"], p.y - mo["y"]) < PR + mo["r"] + 4:
                        mo["dh"] = True
                        if combat.blocked(r, p, mo["x"], mo["y"], 1):
                            continue
                        p.hp -= combat.dmg_calc(r, p, 1)
                        r.ev.append(["h", round(p.x), round(p.y), p.team])
                        if p.hp <= 0:
                            combat.defeat(r, p)
            mo["ds"] -= DT
            if mo["ds"] <= 0:
                mo["ds"] = 0.0; mo["gcd"] = 4.0
            return True
        if mo["gcd"] <= 0:
            tg = nearest(300.0, True)
            if tg:
                mo["wu"] = 0.5; mo["da"] = math.atan2(tg.y - mo["y"], tg.x - mo["x"])
                return True
    elif t == 0:
        if mo["gcd"] <= 0:
            tg = nearest(260.0, True)
            if tg:
                a = math.atan2(tg.y - mo["y"], tg.x - mo["x"])
                r.bullets.append({"x": mo["x"] + math.cos(a) * (mo["r"] + 4), "y": mo["y"] + math.sin(a) * (mo["r"] + 4),
                                  "vx": math.cos(a) * 320, "vy": math.sin(a) * 320, "t": -1, "life": 1.0, "o": MON_OWNER,
                                  "dmg": 1, "mon": True, "slow": True})
                mo["gcd"] = 2.6; mo["fx"] = 0.3
    elif t == 2:
        if mo["gcd"] <= 0:
            tg = sorted((p for p in ps if math.hypot(p.x - mo["x"], p.y - mo["y"]) < 520), key=lambda p: math.hypot(p.x - mo["x"], p.y - mo["y"]))[:3]
            if tg:
                for p in tg:
                    add_meteor(r, p.x + p.dx * 70, p.y + p.dy * 70)
                mo["gcd"] = 7.0; mo["fx"] = 0.6
    return False


def mon_step(r):
    if r.night:  # có đội vừa cắm cờ: báo cho mọi người biết zombie đang xông về nhà đội đó
        rush = tuple(t for t in (0, 1) if any(f["planted"] == t for f in r.flags))
        for t in rush:
            if t not in r.zrush:
                r.ev.append(["nf", 10, 0, t, -1])
        r.zrush = rush
    for mo in r.mons:
        if not mo["alive"]:
            if mo["t"] == 4:
                continue  # hiệp sĩ chết là mất hẳn tới hết round (round sau make_mons tạo lại)
            mo["rt"] -= DT
            if mo["rt"] <= 0:
                mo.update(alive=True, hp=mo["mhp"], x=mo["hx"], y=mo["hy"], ch=0.0, fl=0.0, lcd=2.0,
                          ag=None, wt=0.0, ws=0.0, wx=mo["hx"], wy=mo["hy"], kbt=0.0, stun=0.0)
            continue
        c = MON[mo["t"]]; mo["cd"] -= DT
        if mo["stun"] > 0:  # bị kiếm đánh: choáng + trượt lùi, không hành động
            mo["stun"] -= DT; mo["fl"] = max(0.0, mo["fl"] - DT)
            if mo["kbt"] > 0:
                mo["kbt"] -= DT
                nx = mo["x"] + mo["kvx"] * DT
                if not physics.hit_wall(nx, mo["y"], mo["r"]): mo["x"] = nx
                ny = mo["y"] + mo["kvy"] * DT
                if not physics.hit_wall(mo["x"], ny, mo["r"]): mo["y"] = ny
            continue
        if mo["t"] == 3:
            laser_step(r, mo)
            tg, bd = guard_step(r, mo, c)
        elif mo["t"] == 4:
            tg, bd = knight_step(r, mo, c)
        elif mo["t"] == 5:
            tg, bd = zombie_step(r, mo, c)
        else:
            if r.space and space_ability(r, mo, c):
                continue
            tg, bd = None, 300.0
            for p in r.players.values():
                d = math.hypot(p.x - mo["x"], p.y - mo["y"])
                if p.down <= 0 and d < bd and math.hypot(p.x - mo["hx"], p.y - mo["hy"]) < 520:
                    tg, bd = p, d
            tx, ty = (tg.x, tg.y) if tg else (mo["hx"], mo["hy"])
            d = math.hypot(tx - mo["x"], ty - mo["y"])
            if d > 6:
                a = math.atan2(ty - mo["y"], tx - mo["x"]); sp = c["sp"] * (1.0 if tg else 0.8) * DT
                nx = mo["x"] + math.cos(a) * sp
                if not physics.hit_wall(nx, mo["y"], mo["r"]): mo["x"] = nx
                ny = mo["y"] + math.sin(a) * sp
                if not physics.hit_wall(mo["x"], ny, mo["r"]): mo["y"] = ny
        if tg and bd < PR + mo["r"] + 2 and mo["cd"] <= 0:
            mo["cd"] = 1.1
            if combat.blocked(r, tg, mo["x"], mo["y"], c["dmg"]):
                continue
            tg.hp -= combat.dmg_calc(r, tg, c["dmg"])
            r.ev.append(["h", round(tg.x), round(tg.y), tg.team])
            if tg.hp <= 0:
                combat.defeat(r, tg)


def orb_step(r):
    keep = []
    for o in r.orbs:
        o["ttl"] -= DT
        if o["ttl"] <= 0:
            continue
        got = next((p for p in r.players.values() if p.down <= 0 and math.hypot(p.x - o["x"], p.y - o["y"]) < 30
                    and (o["k"] == 0 or p.hp < p.mhp)), None)
        if got:
            if o["k"]: got.hp += 1
            else: combat.add_exp(r, got, o["v"])
            r.ev.append(["o", round(got.x), round(got.y), got.team])
            continue
        keep.append(o)
    r.orbs = keep
