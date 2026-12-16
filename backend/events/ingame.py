# -*- coding: utf-8 -*-
"""Sự kiện trong trận: chiêu, đi dạo, input."""
import math, time
from flask import request
from flask_socketio import emit
from ..config import H, PR, ROAM_SPEED, SPEED, W
from ..gamemap import BASES
from ..state import LOCK, SID_ROOM, sio
from ..game import bots
from ..game import combat
from ..game import physics


@sio.on("ult")
def on_ult(d=None):
    r = SID_ROOM.get(request.sid)
    p = r.players.get(request.sid) if r else None
    if not p or p.team not in (0, 1):
        return
    p.act = time.time()
    if p.auto:
        bots.set_auto(r, p, False)  # bấm chiêu = lấy lại quyền từ bot
    p.ur = True


def roam_spot(r, fpid=0):
    """Chỗ đặt thầy Hakuma khi khán giả bắt đầu đi dạo: cạnh người đang theo dõi, không có thì giữa bản đồ (lấy ô trống gần nhất)."""
    cx, cy = W / 2, H / 2
    t = next((q for q in r.players.values() if q.pid == fpid), None) if fpid else None
    if t:
        cx, cy = t.x, t.y
    for rad in range(0, 400, 24):
        for k in range(12 if rad else 1):
            ang = k * math.pi / 6
            x, y = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad
            if not physics.hit_wall(x, y, PR + 2):
                return x, y
    return float(BASES[0][0]), float(BASES[0][1])


@sio.on("roam")
def on_roam(d=None):
    """Khán giả bật/tắt chế độ đi dạo: thầy Hakuma đi quanh bản đồ, chỉ di chuyển - không bắn/chém, không bị đánh trúng, không nhặt cờ hay đồ."""
    sid = request.sid
    with LOCK:
        r = SID_ROOM.get(sid)
        p = r.specs.get(sid) if r else None
        if not p:
            return
        d = d if isinstance(d, dict) else {}
        if not d.get("on"):
            p.roam = False
            return emit("roamed", {"on": False})
        if ROAM_SPEED <= 0:
            return emit("err", "Chế độ đi dạo đang bị tắt.")
        if r.state != "playing" or r.dead or r.abort:
            return emit("err", "Chỉ đi dạo được khi trận đang diễn ra.")
        f = d.get("f")
        p.roam = True
        p.x, p.y = roam_spot(r, f if isinstance(f, int) else 0)
        p.tpos = time.time()
        emit("roamed", {"on": True, "x": round(p.x, 1), "y": round(p.y, 1)})


@sio.on("rinp")
def on_rinp(d):
    """Vị trí thầy Hakuma của khán giả (client tự dự đoán như người chơi; máy chủ chỉ kiểm tra tốc độ và tường)."""
    r = SID_ROOM.get(request.sid)
    p = r.specs.get(request.sid) if r else None
    if not p or not p.roam or r.state != "playing" or r.paused or r.dead or r.abort:
        return
    try:
        nx, ny, now = float(d["x"]), float(d["y"]), time.time()
        dt = min(max(now - p.tpos, 0.05), 2.0) if p.tpos else 0.15
        if math.hypot(nx - p.x, ny - p.y) <= ROAM_SPEED * 1.3 * dt + 12 and not physics.hit_wall(nx, ny, PR - 1):
            p.x, p.y, p.tpos = nx, ny, now
        else:
            emit("rfix", {"x": round(p.x, 1), "y": round(p.y, 1)})  # quá nhanh hoặc xuyên tường: kéo client về vị trí máy chủ
    except Exception:
        pass


@sio.on("inp")
def on_inp(d):
    r = SID_ROOM.get(request.sid)
    if not r:
        return
    p = r.players.get(request.sid)
    if not p:
        return
    try:
        dx, dy, a = float(d["dx"]), float(d["dy"]), float(d["a"])
        n = math.hypot(dx, dy)
        if n > 1:
            dx, dy = dx / n, dy / n
        neww = d.get("w") if d.get("w") in (1, 2) else 0
        # thao tác thật: di chuyển, bắn/chém, giơ khiên hoặc đổi vũ khí (chỉ nhúc nhích chuột/ngắm thì chưa tính)
        if dx or dy or d.get("f") or d.get("sh") or neww != p.cw:
            p.act = time.time()
            if p.auto:
                bots.set_auto(r, p, False)  # lấy lại quyền điều khiển từ bot
        p.cw = neww
        if p.auto:
            return  # bot đang chơi thay: bỏ qua input/vị trí client cho tới khi người chơi thao tác lại
        p.dx, p.dy, p.fire = dx, dy, bool(d.get("f"))
        if p.lkt <= 0 and p.dsh <= 0:
            p.a = a  # đang khoá hướng kiếm (aimlock) thì giữ hướng do máy chủ chọn
        if p.fire and r.phase == "play" and p.down <= 0:
            p.fl = True  # chốt cú bấm ngắn: nhấn+thả giữa 2 tick vẫn tính 1 phát (khớp với đạn client đã hiện)
        p.w = d.get("w") if d.get("w") in (1, 2) else 0
        p.sh = bool(d.get("sh"))  # giữ khiên (dùng được với cả súng, kiếm, tên lửa)
        # Client tự dự đoán vị trí (không giật khi ping cao); máy chủ chỉ kiểm tra có hợp lệ không
        if "x" in d and d.get("ep") == p.ep and p.down <= 0 and p.kbt <= 0 and p.dsh <= 0 and r.phase == "play" and not r.paused:
            nx, ny, now = float(d["x"]), float(d["y"]), time.time()
            dt = min(max(now - p.tpos, 0.05), 2.0) if p.tpos else 0.15
            if math.hypot(nx - p.x, ny - p.y) <= SPEED * 1.3 * max(1.0, combat.speed_mult(p)) * dt + 12 and not physics.hit_wall(nx, ny, PR):
                p.x, p.y, p.tpos = nx, ny, now
            else:
                p.ep += 1; p.tpos = time.time() + 2.0  # quá nhanh hoặc xuyên tường: kéo client về vị trí máy chủ
    except Exception:
        pass
