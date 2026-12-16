# -*- coding: utf-8 -*-
"""Bot PvE / EvE và bot chơi thay."""
import math, random, time
from ..config import BOT_RK_FETCH, DT, NCH, SWORD_R
from ..gamemap import BASES, BASE_R, LANES
from ..models import P, new_ai
from ..game import combat
from ..game import monsters
from ..game import navigation
from ..game import physics
from ..game import snapshot


# ---------- bot (chế độ PvE) ----------
BOT_NAMES = ["Bé Na", "Tí Nị", "Cún Con", "Mít Ướt", "Sóc Nâu", "Bò Sữa", "Gấu Mập", "Thỏ Ngọc", "Mèo Mướp", "Vịt Bầu",
             "Chuột Nhắt", "Cáo Đỏ", "Kem Dâu", "Bánh Bao", "Xíu Mại", "Heo Hồng", "Nấm Lùn", "Sao Băng", "Mây Trắng", "Gió Núi",
             "Sấm Chớp", "Lửa Nhỏ", "Bin Bin", "Susu", "Tôm Hùm", "Cá Heo", "Ốc Sên", "Dế Mèn", "Bướm Vàng", "Ong Mật",
             "Rồng Con", "Hổ Báo", "Sói Xám", "Đại Bàng", "Khỉ Con", "Voi Con", "Ếch Xanh", "Cú Mèo", "Panda", "Tít Mít"]
def add_bots(r):
    """PvE: tạo số bot bằng số người chơi đội Xanh (tối thiểu 1) ở đội Đỏ, tên ngẫu nhiên không trùng."""
    humans = sum(1 for p in r.players.values() if p.team == 0 and not p.bot)
    taken = {p.nick for p in r.players.values()}
    pool = [n for n in BOT_NAMES if n not in taken]
    random.shuffle(pool)
    for _ in range(max(1, min(r.size, humans))):
        new_bot(r, 1, pool)


def new_bot(r, team, pool):
    p = P("bot%d" % r.nextpid, pool.pop() if pool else "Bot %d" % random.randint(10, 99), r.nextpid)
    r.nextpid += 1
    p.bot = True; p.team = team; p.g = random.randint(0, NCH - 1); p.w = 0
    p.ai = {"stuck_t": 0.0, "lx": 0.0, "ly": 0.0, "det": 0.0, "dd": (0.0, 0.0)}
    r.players[p.sid] = p


def fill_bots(r):
    """Ghép nhanh thiếu người: lấp đủ chỗ trống ở CẢ HAI đội bằng bot (không thông báo gì)."""
    taken = {p.nick for p in r.players.values()}
    pool = [n for n in BOT_NAMES if n not in taken]
    random.shuffle(pool)
    for t in (0, 1):
        for _ in range(r.size - sum(1 for p in r.players.values() if p.team == t)):
            new_bot(r, t, pool)


def botted(p):
    """Nhân vật đang do máy điều khiển: bot thật, người AFK (bot chơi thay tạm) hoặc người đang mất kết nối chờ vào lại."""
    return p.bot or p.auto or p.away


def set_auto(r, p, on):
    """Bật/tắt bot chơi thay tạm thời cho người chơi thật đang AFK."""
    if p.auto == on or p.bot:
        return
    p.auto = on; p.ai = new_ai(); p.dx = p.dy = 0.0; p.fire = p.fl = p.sh = False
    p.act = time.time()
    p.ep += 1; p.tpos = time.time()  # client chốt lại vị trí theo máy chủ
    r.ev.append(["nf", 4 if on else 5, p.pid, 0, -1])
    snapshot._emit_safe("auto", {"on": int(on)}, p.sid)


def to_bot(r, sid, p):
    """Người chơi rời trận giữa chừng: giữ nguyên nhân vật (máu, cờ, điểm, thống kê), giao cho bot điều khiển đến hết trận."""
    r.players.pop(sid, None)
    p.bot = True; p.proxy = True; p.auto = False; p.away = False; p.tok = ""
    p.sid = "bot%d" % p.pid
    p.ai = new_ai(); p.dx = p.dy = 0.0; p.fire = p.fl = p.sh = False; p.w = 0
    if not p.nick.endswith("🤖"):
        p.nick += " 🤖"
    r.players[p.sid] = p
    r.ev.append(["nf", 6, p.pid, 0, -1])


def remove_bots(r):
    for k in [k for k, q in r.players.items() if q.bot]:
        r.players.pop(k, None)


def clear_shot(x1, y1, x2, y2):
    """Đường thẳng từ (x1,y1) tới (x2,y2) không vướng tường (tên lửa chạm tường là nổ)."""
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) // 24))
    return not any(physics.hit_wall(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, 3) for i in range(1, n))


def bot_ai(r, p):
    """Bot: nhặt cờ đúng -> mang về cắm; cờ đúng đã bị địch cắm thì cả đội kéo sang cướp (1 người cướp, số còn lại yểm trợ bắn);
    hộ tống đồng đội đang vác cờ; chạy tới bắn giúp đồng đội đang giao tranh; chặn địch xâm nhập căn cứ; chống kẹt tường.
    Vũ khí: nhặt súng tên lửa khi hết đạn và bắn người/golem/hiệp sĩ/thần giữ cờ; chém kiếm khi địch trong tầm cận chiến."""
    ai = p.ai
    bx, by = BASES[p.team]
    subst = p.proxy or p.auto or p.away  # bot thay người thật không tự đi nhặt cờ; chỉ cướp lá cờ đúng địch đã cắm, còn lại hỗ trợ đồng đội
    qq = getattr(r, "q", None)  # bot "biết" đáp án: chỉ đi lấy/cướp lá cờ đúng, và chỉ khi đội chưa có cờ
    ok = qq["ok"] if qq else -1
    if p.carry >= 0 and not subst and r.flags[p.carry]["letter"] != ok:  # lỡ nhặt phải cờ sai (đi ngang qua) thì thả ngay để đội còn nhặt cờ đúng
        r.ev.append(["nf", 3, p.pid, r.flags[p.carry]["letter"], -1])
        physics.drop_flag(r, p)
        p.nopick = time.time() + 4.0
        r.ev.append(["p", round(p.x), round(p.y), p.team])
    foes = [q for q in r.players.values() if q.team != p.team and q.down <= 0]
    mates = [q for q in r.players.values() if q.team == p.team and q is not p and q.down <= 0]
    carriers = [q for q in foes if q.carry >= 0]
    kn_foes = [mo for mo in r.mons if mo["alive"] and mo["t"] == 4 and not monsters.friendly(mo, p.team)]  # hiệp sĩ canh căn cứ địch
    # ---- chọn mục tiêu bắn: người > hiệp sĩ địch (tầm 330) > quái trung lập (tầm 230) ----
    tgt, bd = None, 1e9
    for q in foes:
        d = math.hypot(q.x - p.x, q.y - p.y)
        if d < 420 and d - (150 if q.carry >= 0 else 0) < bd:
            tgt, bd = q, d - (150 if q.carry >= 0 else 0)
    shoot = None
    if tgt:
        shoot = (tgt.x, tgt.y)
    elif p.carry < 0:
        best = 1e9
        for mo in r.mons:
            if not mo["alive"] or mo["t"] == 3 or monsters.friendly(mo, p.team):
                continue
            d = math.hypot(mo["x"] - p.x, mo["y"] - p.y)
            if d < (330 if mo["t"] == 4 else 230) and d < best:
                shoot, best = (mo["x"], mo["y"]), d
    # ---- chọn nơi đến ----
    home, stop, siege = False, 8, False
    if p.carry >= 0:
        dest, home = (bx, by), True
    else:
        if combat.team_has_right(r, p.team, ok):  # đội đã cắm/đang vác cờ đúng rồi thì thôi; đang giữ cờ sai thì vẫn đi lấy cờ đúng để thay
            cands = []
        elif subst:  # không tự đi nhặt cờ dưới đất; chỉ cướp lá cờ ĐÁP ÁN ĐÚNG mà địch đã cắm, còn lại thì yểm trợ người khác
            cands = [f for f in r.flags if f["c"] is None and f["planted"] == 1 - p.team and f["letter"] == ok]
        else:
            cands = [f for f in r.flags if f["c"] is None and f["planted"] != p.team and f["letter"] == ok]
        dest = None
        if carriers:  # địch đang vác cờ: đuổi theo cướp lại / hạ gục
            c = min(carriers, key=lambda q: math.hypot(q.x - p.x, q.y - p.y))
            dest, stop = (c.x, c.y), 140
        elif cands:
            f = min(cands, key=lambda f: math.hypot(f["x"] - p.x, f["y"] - p.y))
            dest = (f["x"], f["y"])
            if f["planted"] >= 0:  # cờ đúng đang được địch cắm ở căn cứ họ: tập hợp rồi công thành có đội hình
                allbots = [m for m in r.players.values() if m.team == p.team and ((m.bot and not m.proxy) or m.auto)]  # kể cả bot đang chờ hồi sinh
                crew = [m for m in allbots if m.down <= 0 and m.carry < 0]
                if p not in crew:
                    crew.append(p)
                ebx, eby = BASES[f["planted"]]
                a0 = math.atan2(by - eby, bx - ebx)
                stg = (ebx + math.cos(a0) * (BASE_R + 230), eby + math.sin(a0) * (BASE_R + 230))  # điểm tập kết: ngay ngoài vùng hiệp sĩ tự lao ra (BASE_R+170), vừa tầm bắn để nhử từng con ra
                now, kgo = time.time(), "go%d" % p.team
                active = now - f.get(kgo, -1e9) < 8.0  # đợt công thành đang diễn ra (còn ai đó áp sát cờ trong 8 giây qua)
                if not active:
                    near = [m for m in crew if math.hypot(m.x - stg[0], m.y - stg[1]) < 260]
                    ai["rally"] = ai.get("rally", 0.0) + DT
                    if (len(near) >= max(1, math.ceil(len(allbots) * 0.7)) and len(kn_foes) <= 1) or ai["rally"] >= 45.0 or p.prog > 0:
                        active = True; f[kgo] = now  # đủ quân và hiệp sĩ canh đã bị nhử ra hạ gần hết (hoặc chờ quá 45 giây) thì xông vào
                    else:
                        dest, stop = stg, 60
                if active:
                    ai["rally"] = 0.0
                    if any(math.hypot(m.x - f["x"], m.y - f["y"]) < 350 for m in crew):
                        f[kgo] = now
                    thief = min(crew, key=lambda m: (math.hypot(m.x - f["x"], m.y - f["y"]), m.pid))
                    siege = thief is p
                    if siege:  # người gần cờ nhất đi cướp; chờ đồng đội áp sát (tối đa ~6 giây) nếu cờ còn bị canh
                        others = [m for m in crew if m is not p]
                        danger = any(math.hypot(q.x - f["x"], q.y - f["y"]) < 300 for q in foes) or any(math.hypot(mo["x"] - f["x"], mo["y"] - f["y"]) < 300 for mo in kn_foes)
                        covered = any(math.hypot(m.x - p.x, m.y - p.y) < 260 for m in others)
                        if danger and others and not covered and ai.get("wait", 0.0) < 6.0:
                            ai["wait"] = ai.get("wait", 0.0) + DT
                            a = math.atan2(by - f["y"], bx - f["x"])
                            dest, stop = (f["x"] + math.cos(a) * 170, f["y"] + math.sin(a) * 170), 20
                        else:
                            stop = 8
                    else:  # yểm trợ: đứng vòng quanh lá cờ phía mình, bắn hiệp sĩ/địch canh cờ cho người cướp đứng yên
                        a = math.atan2(by - f["y"], bx - f["x"]) + ((p.pid % 5) - 2) * 0.55
                        dest, stop = (f["x"] + math.cos(a) * 100, f["y"] + math.sin(a) * 100), 25
        if dest is None:  # không có cờ để lấy/cướp: không đứng ngây ở căn cứ nữa
            dest, home = (bx, by), True  # mặc định: canh căn cứ
            carr = [m for m in mates if m.carry >= 0]
            intr = [f for f in foes if math.hypot(f.x - bx, f.y - by) < BASE_R + 300]
            fight = [f for f in foes if any(math.hypot(f.x - m.x, f.y - m.y) < 300 for m in mates)]  # đồng đội ở đâu cũng chạy tới hỗ trợ (kể cả bot thay người)
            if carr:  # hộ tống đồng đội đang vác cờ
                m = min(carr, key=lambda m: math.hypot(m.x - p.x, m.y - p.y))
                dest, home, stop = (m.x, m.y), False, 100
            elif intr:  # địch xâm nhập căn cứ: về chặn
                f = min(intr, key=lambda f: math.hypot(f.x - p.x, f.y - p.y))
                dest, home, stop = (f.x, f.y), False, 180
            elif fight:  # đồng đội đang đánh nhau: chạy tới bắn giúp
                f = min(fight, key=lambda f: math.hypot(f.x - p.x, f.y - p.y))
                dest, home, stop = (f.x, f.y), False, 200
    # ---- bot hết đạn thì đi nhặt súng tên lửa (tối đa 2 bot/AFK cùng đội đi nhặt một cây) ----
    swr = SWORD_R + 4 * (p.lv - 1)  # tầm kiếm hiện tại
    if p.carry < 0 and p.rk <= 0 and not siege and p.prog <= 0 and not carriers and not (tgt and bd < 220):
        bk, bs = 1e9, None
        for k in r.rkp:
            if k["t"] > 0:
                continue
            d0 = math.hypot(k["x"] - p.x, k["y"] - p.y)
            if d0 > BOT_RK_FETCH or d0 >= bk:
                continue
            if sum(1 for m in r.players.values() if m is not p and m.team == p.team and botted(m) and m.down <= 0 and m.rk <= 0
                   and math.hypot(m.x - k["x"], m.y - k["y"]) < d0) >= 2:
                continue
            bk, bs = d0, k
        if bs:
            dest, stop, home = (bs["x"], bs["y"]), 12, False
    # ---- địch sắp vào tầm kiếm: áp sát để chém (trừ khi đang vác cờ / cắm cờ / cướp cờ) ----
    if p.carry < 0 and not siege and p.prog <= 0 and tgt and math.hypot(tgt.x - p.x, tgt.y - p.y) < swr + 70:
        dest, stop, home = (tgt.x, tgt.y), swr * 0.5, False
    if not siege:
        ai["wait"] = 0.0  # chỉ giữ bộ đếm chờ khi đang làm người cướp cờ (hết 6 giây thì lao vào luôn, không quay lại chờ)
    lp = ai.get("lp")
    jump = lp is None or math.hypot(p.x - lp[0], p.y - lp[1]) > 250  # mới hồi sinh / bị bật xa: tính lại tuyến
    ai["lp"] = (p.x, p.y)
    d = math.hypot(dest[0] - p.x, dest[1] - p.y)
    ebx, eby = BASES[1 - p.team]
    if p.carry < 0 and d > 1000 and math.hypot(dest[0] - ebx, dest[1] - eby) < 750:
        # sang căn cứ địch: đi men theo rìa bản đồ (tránh Golem, quái và laze thần giữ cờ ở giữa) rồi mới áp sát
        lane = LANES[p.pid % 2]
        pts = lane if math.hypot(lane[0][0] - bx, lane[0][1] - by) < 10 else lane[::-1]
        if jump or "wp" not in ai:
            ai["wp"] = min(range(1, len(pts)), key=lambda i: math.hypot(pts[i][0] - p.x, pts[i][1] - p.y))
        wp = ai["wp"]
        while wp < len(pts) - 1 and math.hypot(pts[wp][0] - p.x, pts[wp][1] - p.y) < 160:
            wp += 1
        ai["wp"] = wp
        if math.hypot(pts[wp][0] - p.x, pts[wp][1] - p.y) > 160 and wp < len(pts) - 1:
            dest, stop, home = pts[wp], 8, False
            d = math.hypot(dest[0] - p.x, dest[1] - p.y)
    if home:
        stop = BASE_R * 0.4
    dx = dy = 0.0
    if d > stop:
        sx, sy = navigation.nav_steer(ai, p.x, p.y, dest[0], dest[1], time.time())  # A*: đi vòng tường thay vì húc thẳng
        sd = math.hypot(sx - p.x, sy - p.y) or 1.0
        dx, dy = (sx - p.x) / sd, (sy - p.y) / sd
    else:
        ai["path"] = None
    if dx or dy:  # né quái trung lập (Golem/slime/dơi/thần giữ cờ) thay vì đâm thẳng vào rồi chết giữa đường
        ax = ay = 0.0
        for mo in r.mons:
            if not mo["alive"] or mo["t"] == 4:
                continue
            R = (90, 90, 190, 200, 0, 80)[mo["t"]] + mo["r"]
            mdx, mdy = p.x - mo["x"], p.y - mo["y"]; md = math.hypot(mdx, mdy)
            if 1e-3 < md < R and math.hypot(dest[0] - mo["x"], dest[1] - mo["y"]) > R:  # đích nằm sát quái thì thôi (vd. cờ có thần giữ)
                w = (R - md) / R
                tx, ty = -mdy / md, mdx / md  # vector tiếp tuyến: đi vòng qua thay vì dừng trước mặt quái
                if tx * dx + ty * dy < 0:
                    tx, ty = -tx, -ty
                ax += (mdx / md) * w * 1.2 + tx * w * 1.4; ay += (mdy / md) * w * 1.2 + ty * w * 1.4
        if p.carry < 0:  # nhặt cờ giờ là vô điều kiện nên luôn phải tránh cờ sai
            for f in r.flags:  # cờ sai (hoặc bot không biết đáp án) nằm dưới đất: đi vòng, đừng chạm vào kẻo tự nhặt
                if f["c"] is None and f["planted"] == -1 and (subst or f["letter"] != ok):
                    mdx, mdy = p.x - f["x"], p.y - f["y"]; md = math.hypot(mdx, mdy)
                    if 1e-3 < md < 60 and math.hypot(dest[0] - f["x"], dest[1] - f["y"]) > 60:
                        w = (60 - md) / 60
                        tx, ty = -mdy / md, mdx / md
                        if tx * dx + ty * dy < 0:
                            tx, ty = -tx, -ty
                        ax += (mdx / md) * w * 1.2 + tx * w * 1.4; ay += (mdy / md) * w * 1.2 + ty * w * 1.4
        if ax or ay:
            dx, dy = dx + ax, dy + ay
            n = math.hypot(dx, dy) or 1.0
            dx, dy = dx / n, dy / n
    ai["stuck_t"] += DT
    if ai["stuck_t"] >= 0.6:
        if (dx or dy) and math.hypot(p.x - ai["lx"], p.y - ai["ly"]) < 20:
            s = random.choice((-1, 1)); ai["det"] = 0.8; ai["dd"] = (-dy * s, dx * s); ai["repath"] = True  # kẹt: đi lệch một chút và tính lại đường
        ai["lx"], ai["ly"], ai["stuck_t"] = p.x, p.y, 0.0
    if ai["det"] > 0:
        ai["det"] -= DT; dx, dy = ai["dd"]
    p.dx, p.dy = dx, dy
    p.sh = False
    # ---- chọn vũ khí: kiếm khi địch trong tầm cận chiến > tên lửa (có đạn, có đường bắn) > súng bong bóng ----
    melee, mb = None, 1e9
    for q in foes:
        dd = math.hypot(q.x - p.x, q.y - p.y)
        if dd < swr - 6 and dd < mb:
            melee, mb = (q.x, q.y), dd
    for mo in r.mons:
        if not mo["alive"] or mo["t"] == 3 or monsters.friendly(mo, p.team):
            continue
        dd = math.hypot(mo["x"] - p.x, mo["y"] - p.y)
        if dd < swr + mo["r"] - 6 and dd < mb:
            melee, mb = (mo["x"], mo["y"]), dd
    rk_t = None
    if p.rk > 0 and not melee:
        cb = 1e9
        for q in foes:  # người chơi (ưu tiên kẻ đang vác cờ)
            dd = math.hypot(q.x - p.x, q.y - p.y)
            sc = dd - (150 if q.carry >= 0 else 0)
            if 90 < dd < 420 and sc < cb and clear_shot(p.x, p.y, q.x, q.y):
                rk_t, cb = (q.x, q.y), sc
        for mo in r.mons:  # golem, hiệp sĩ địch, thần giữ cờ (chỉ khi canh lá cờ bot đang nhắm tới hoặc đã ở sát)
            if not mo["alive"] or monsters.friendly(mo, p.team) or mo["t"] not in (2, 3, 4):
                continue
            dd = math.hypot(mo["x"] - p.x, mo["y"] - p.y)
            if mo["t"] == 3 and not (dd < 300 or math.hypot(dest[0] - mo["ax"], dest[1] - mo["ay"]) < 400):
                continue
            sc = dd + 80
            if 90 < dd < 420 and sc < cb and clear_shot(p.x, p.y, mo["x"], mo["y"]):
                rk_t, cb = (mo["x"], mo["y"]), sc
    if melee:
        p.w = 1; p.a = math.atan2(melee[1] - p.y, melee[0] - p.x); p.fire = True
    elif rk_t:
        p.w = 2; p.a = math.atan2(rk_t[1] - p.y, rk_t[0] - p.x) + random.uniform(-0.05, 0.05); p.fire = True
    elif shoot:
        p.w = 0
        p.a = math.atan2(shoot[1] - p.y, shoot[0] - p.x) + random.uniform(-0.13, 0.13)
        p.fire = random.random() < 0.8
    else:
        p.w = 0; p.fire = False
        if dx or dy:
            p.a = math.atan2(dy, dx)
