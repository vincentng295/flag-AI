# -*- coding: utf-8 -*-
"""Sát thương, khiên, nộ, đẩy lùi."""
import math, random
from ..config import CHARS, DOWN_S, HP, MAXLV, PR, PTS_KILL, RAGE_DEAL, RAGE_HURT, RAGE_KILL, RAGE_MAX, SHIELD_ARC, SHIELD_ARC_UP, SWORD_LOCK_R
from ..models import P
from ..game import bots
from ..game import monsters
from ..game import physics


def drop_orb(r, x, y, k, v=0):
    r.orbs.append({"x": x + random.uniform(-22, 22), "y": y + random.uniform(-22, 22), "k": k, "v": v, "ttl": 25.0})


def add_exp(r, p, v):
    if p.lv >= MAXLV:
        return
    p.exp += v
    while p.lv < MAXLV and p.exp >= p.lv * 6:
        p.exp -= p.lv * 6; p.lv += 1; p.mhp = HP + p.up + CHARS[p.g][1] + p.lv - 1; p.hp = p.mhp
        r.ev.append(["u", round(p.x), round(p.y), p.team])
    if p.lv >= MAXLV:
        p.exp = 0


def on_kill(r, victim, team):
    """Hạ một đối thủ: đội được cộng điểm, rớt ngẫu nhiên 1-2 cục EXP (và đôi khi một trái tim hồi máu)."""
    r.kp[team] += PTS_KILL
    for _ in range(random.randint(1, 2)):
        drop_orb(r, victim.x, victim.y, 0, random.randint(2, 4) + victim.lv - 1)
    if random.random() < 0.2:
        drop_orb(r, victim.x, victim.y, 1)


def team_has_right(r, team, ok):
    """Đội đã cắm hoặc đang vác lá cờ đáp án ĐÚNG (dùng cho bot: có cờ đúng rồi thì khỏi đi lấy thêm)."""
    return any(f["letter"] == ok and (f["planted"] == team or (f["c"] is not None and f["c"].team == team)) for f in r.flags)


def team_has_flag(r, team):
    """Mỗi đội chỉ được mang về 1 lá cờ: đội đã cắm cờ ở căn cứ, hoặc đang có đồng đội vác cờ, thì không nhặt thêm cờ khác."""
    return any(f["planted"] == team or (f["c"] is not None and f["c"].team == team) for f in r.flags)


def add_rage(p, v):
    if isinstance(p, P) and p.team in (0, 1):
        p.rage = min(RAGE_MAX, p.rage + v)


def owl_on(r, team):
    """Đội có Cú đang bật Mắt Cú Soi Sáng: thấy hết địch (kể cả núp bụi), đánh địch +1 sát thương, tên lửa dò được người trong bụi."""
    return any(q.team == team and q.g == 3 and q.ut > 0 and q.down <= 0 for q in r.players.values())


def speed_mult(p):
    """Hệ số tốc độ do tuyệt chiêu/làm chậm (client dùng để dự đoán di chuyển, nên được gửi kèm trạng thái)."""
    m = 1.0
    if p.ut > 0:
        if p.g == 0: m *= 1.25 if p.carry >= 0 else 1.40
        elif p.g == 2: m *= 1.15
        elif p.g == 7: m *= 1.08
    if p.slw > 0: m *= p.slk
    if p.zb > 0: m *= 1.15
    return m


def slow(q, secs, k):
    q.slk = min(q.slk, k) if q.slw > 0 else k
    q.slw = max(q.slw, secs)


def stun(q, secs):
    """Choáng đứng yên (không đi, không đánh). Gấu đang nổi giận và Thỏ đang nhảy miễn nhiễm."""
    if (q.g == 1 and q.ut > 0) or q.inv > 0 or q.down > 0:
        return
    q.kbt = max(q.kbt, secs); q.kvx = q.kvy = 0.0
    q.sw = 0.0; q.fl = False; q.prog = 0.0; q.pf = -1; q.un = -1; q.cool = max(q.cool, 0.2)
    q.dsh = 0.0; q.dgo = False; q.lkt = 0.0; q.ch = 0.0; q.ep += 1


def dmg_calc(r, q, d, src=None):
    """Sát thương q thật sự nhận: Thỏ nhảy bất tử, Gấu giảm nửa, Mèo đánh úp +2, đội có Cú +1, Hổ hút máu; cộng nộ cho hai bên."""
    if not isinstance(src, P):
        src = None
    if q.inv > 0:
        return 0
    if src is not None:
        if src.g == 6 and src.ut > 0 and src.bs:
            d += 2; src.bs = False; src.ut = 0.0
        if owl_on(r, src.team):
            d += 1
    if q.g == 1 and q.ut > 0:
        d = (d + 1) // 2
    if d > 0:
        add_rage(q, RAGE_HURT * d)
        if src is not None:
            add_rage(src, RAGE_DEAL * d)
            if src.g == 7 and src.ut > 0:
                src.hc += 1
                if src.hc >= 2:
                    src.hc = 0; src.hp = min(src.mhp, src.hp + 1)
    return d


def defeat(r, victim, killer=None):
    """Một người bị hạ (hết máu): đóng băng, rớt cờ, ghi thống kê và thông báo. killer=None nghĩa là do quái vật/laze."""
    if victim.down > 0:
        return
    victim.down = DOWN_S; physics.drop_flag(r, victim); victim.un = -1
    r.ev.append(["d", round(victim.x), round(victim.y), victim.team])
    victim.deaths += 1
    victim.ut = 0.0; victim.ch = 0.0; victim.hopn = 0; victim.hop = False; victim.inv = 0.0; victim.slw = victim.zb = victim.fz = 0.0
    r.ev.append(["nk", victim.pid, killer.pid if killer is not None else -1])
    if killer is not None:
        killer.kills += 1; killer.score += PTS_KILL; add_rage(killer, RAGE_KILL)
        on_kill(r, victim, killer.team)


def shielding(p):
    return p.sh and p.down <= 0 and p.shp >= 1


def blocked(r, q, sx, sy, d=1):
    """Đòn đánh từ (sx, sy) vào q bị khiên chặn nếu q đang giơ khiên và nguồn nằm trong cung phía trước."""
    if not shielding(q):
        return False
    ang = abs((math.atan2(sy - q.y, sx - q.x) - q.a + math.pi) % (2 * math.pi) - math.pi)
    if ang > SHIELD_ARC + SHIELD_ARC_UP * q.up:
        return False
    q.shp = max(0.0, q.shp - d)  # khiên chịu sát thương của đòn bị chặn; hết máu thì không giơ được cho tới khi hồi
    r.ev.append(["k", round(q.x), round(q.y), q.team])
    return True


def hit_mon(r, mo, team, by=None, dmg=1):
    mo["hp"] -= dmg
    r.ev.append(["h", round(mo["x"]), round(mo["y"]), team])
    if mo["hp"] > 0:
        if mo["t"] in (3, 4) and by is not None:
            mo["ag"] = by  # bị đánh -> đuổi theo người đánh cho tới khi họ chạy thoát
        return
    c = monsters.MON[mo["t"]]
    mo["alive"] = False; mo["rt"] = c["rt"]
    r.kp[team] += c["pts"]
    if by is not None:
        by.score += c["pts"]; add_rage(by, c["pts"] * 0.4)
    for _ in range(random.randint(3, 4) if mo["t"] >= 2 else random.randint(1, 2)):
        drop_orb(r, mo["x"], mo["y"], 0, random.randint(*c["exp"]))
    if random.random() < c["heal"]:
        drop_orb(r, mo["x"], mo["y"], 1)
    r.ev.append(["d", round(mo["x"]), round(mo["y"]), team])
    if r.space and mo["t"] == 0:  # Sên Axit chết nổ vũng axit: ai đứng sát (kể cả người hạ nó bằng kiếm) mất 1 máu
        r.ev.append(["acid", round(mo["x"]), round(mo["y"]), 58])
        for q in list(r.players.values()):
            if q.team in (0, 1) and q.down <= 0 and math.hypot(q.x - mo["x"], q.y - mo["y"]) < 58 + PR:
                q.hp -= dmg_calc(r, q, 1)
                r.ev.append(["h", round(q.x), round(q.y), q.team])
                if q.hp <= 0:
                    defeat(r, q)


KB_DIST, KB_T = 110.0, 0.22   # kiếm: đánh bật lùi người chơi 110px trong 0.22s (đồng thời ngắt hành động)
KB_MON = {0: 120.0, 1: 140.0, 2: 40.0, 3: 60.0, 4: 70.0, 5: 100.0}   # quãng bật lùi theo loại quái (golem nặng nên ít lùi)
KB_STUN = {0: 0.6, 1: 0.6, 2: 0.35, 3: 0.5, 4: 0.4, 5: 0.5}       # thời gian quái bị choáng (không đi, không đánh, không nạp laze)
def knock_player(r, q, src):
    """Kiếm trúng người chơi: bật lùi + ngắt hành động (vung kiếm, bắn, cắm/cướp cờ) trong KB_T giây."""
    if (q.g == 1 and q.ut > 0) or q.inv > 0:
        return
    d = math.hypot(q.x - src.x, q.y - src.y)
    a = math.atan2(q.y - src.y, q.x - src.x) if d > 1 else src.a
    q.kbt = KB_T; q.kvx = math.cos(a) * KB_DIST / KB_T; q.kvy = math.sin(a) * KB_DIST / KB_T
    q.sw = 0.0; q.fl = False; q.prog = 0.0; q.pf = -1; q.un = -1; q.cool = max(q.cool, 0.2)
    q.dsh = 0.0; q.dgo = False; q.lkt = 0.0  # bị đánh bật thì mất đà lao / khoá hướng
    q.ep += 1  # client bỏ vị trí tự dự đoán, theo máy chủ trong lúc bị bật lùi


def sword_lock(r, p):
    """Kiếm aimlock: tìm địch gần nhất (người chơi, quái, hiệp sĩ, thần giữ cờ) có mép trong SWORD_LOCK_R và không bị tường chắn.
    Người đang núp bụi cỏ thì không khoá được. Trả về (x, y, bán kính) hoặc None."""
    best, bd = None, 1e9
    for q in r.players.values():
        if q.team == p.team or q.team not in (0, 1) or q.down > 0 or physics.in_bush(q.x, q.y):
            continue
        dd = math.hypot(q.x - p.x, q.y - p.y)
        if dd < bd and dd - PR <= SWORD_LOCK_R and bots.clear_shot(p.x, p.y, q.x, q.y):
            best, bd = (q.x, q.y, PR), dd
    for mo in r.mons:
        if not mo["alive"] or monsters.friendly(mo, p.team):
            continue
        dd = math.hypot(mo["x"] - p.x, mo["y"] - p.y)
        if dd < bd and dd - mo["r"] <= SWORD_LOCK_R and bots.clear_shot(p.x, p.y, mo["x"], mo["y"]):
            best, bd = (mo["x"], mo["y"], mo["r"]), dd
    return best


def knock_mon(mo, sx, sy):
    """Kiếm trúng quái: bật lùi + choáng; thần giữ cờ đang nạp laze bị ngắt ngay."""
    a = math.atan2(mo["y"] - sy, mo["x"] - sx)
    mo["kbt"] = KB_T; mo["kvx"] = math.cos(a) * KB_MON[mo["t"]] / KB_T; mo["kvy"] = math.sin(a) * KB_MON[mo["t"]] / KB_T
    mo["stun"] = KB_STUN[mo["t"]]; mo["cd"] = max(mo["cd"], 0.8)
    if mo["t"] == 3:
        mo["ch"] = 0.0; mo["lcd"] = max(mo["lcd"], 1.2)
