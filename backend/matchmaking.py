# -*- coding: utf-8 -*-
"""Ghép trận tự động, bắt đầu trận, tạm dừng."""
import math, random, time, traceback
from flask import request
from flask_socketio import emit
from .config import AUTO_START_S, MM_WAIT_S, QUEUE_SIZE, UNPLANT_MAX, UNPLANT_R
from .state import LOCK, ROOMS, SID_ROOM, sio
from .models import Room, clean
from .events import host as host_mod
from .events import social
from .game import match
from .game import physics
from . import rooms


# ---------- ghép trận tự động ----------
MQ = {}  # cỡ trận (hiện chỉ có 5) -> [(sid, nick), ...] theo thứ tự vào hàng chờ
MQT = {}  # sid -> lúc vào hàng chờ
def qnotify(size):
    lst = MQ.get(size, [])
    for sid, _ in lst:
        sio.emit("qs", {"size": size, "n": len(lst), "need": size * 2}, to=sid)


def unq(sid):
    MQT.pop(sid, None)
    for size, lst in MQ.items():
        if any(x[0] == sid for x in lst):
            lst[:] = [x for x in lst if x[0] != sid]
            qnotify(size)


def try_match(size, force=False):
    lst = MQ.setdefault(size, [])
    need = size * 2
    if len(lst) < need and not (force and lst):
        return
    grp = lst[:need]; del lst[:need]
    for sid, _ in grp:
        MQT.pop(sid, None)
    random.shuffle(grp)
    code = str(random.randint(1000, 9999))
    while code in ROOMS:
        code = str(random.randint(1000, 9999))
    r = Room(code, f"Ghép nhanh {size}v{size}", "", size, 3, grp[0][0])
    ROOMS[code] = r
    r.fill = len(grp) < need  # thiếu người: bot sẽ được thêm âm thầm khi trận bắt đầu
    for sid, nick in grp:
        p = rooms.add_player(r, sid, nick)  # add_player tự chia đều hai đội (xen kẽ)
        sio.emit("me", {"pid": p.pid}, to=sid)
    r.state = "playing"; r.abort = False; r.paused = False; r.beat = time.time()
    sio.start_background_task(match.run_match, r)
    rooms.push(r)
    qnotify(size)


@sio.on("queue")
def on_queue(d):
    d = d or {}; sid = request.sid
    size = QUEUE_SIZE  # ghép trận chỉ còn 5v5, bỏ qua mọi cỡ do client gửi
    nick = clean(d.get("nick"), 14) or "Người chơi"
    with LOCK:
        social.set_nick(sid, nick)
        rooms.drop(sid)  # rời phòng/hàng chờ cũ
        MQ.setdefault(size, []).append((sid, nick))
        MQT[sid] = time.time()
        qnotify(size)
        try_match(size)


def mm_loop():
    """Người đầu hàng chờ đợi quá MM_WAIT_S giây mà chưa đủ người: bắt đầu trận với những người đang chờ, chỗ thiếu do bot lấp."""
    while True:
        sio.sleep(1)
        if MM_WAIT_S <= 0:
            continue
        try:
            with LOCK:
                now = time.time()
                for size in list(MQ):
                    lst = MQ[size]
                    if lst and now - MQT.get(lst[0][0], now) >= MM_WAIT_S:
                        try_match(size, force=True)
        except Exception:
            traceback.print_exc()


@sio.on("unqueue")
def on_unqueue():
    with LOCK:
        unq(request.sid)


def start_match(r):
    """Bắt đầu trận từ phòng chờ. Trả về chuỗi lỗi hoặc None nếu đã bắt đầu."""
    if r.eve:
        pass  # EvE: không cần người chơi, máy tự lập cả hai đội khi trận bắt đầu
    elif r.pve:
        if not any(p.team == 0 for p in r.players.values()):
            return "Cần ít nhất 1 người chơi ở đội Xanh."
    elif r.rnd and len(r.players) >= 2:
        pass  # chia đội ngẫu nhiên ngay bên dưới nên không cần kiểm tra đội hiện tại
    elif not r.fill and (not any(p.team == 0 for p in r.players.values()) or not any(p.team == 1 for p in r.players.values())):
        return "Mỗi đội cần ít nhất 1 người."
    if r.rnd and not (r.pve or r.eve):
        host_mod.shuffle_teams(r)
    r.auto_at = None
    r.state = "playing"; r.abort = False; r.paused = False; r.beat = time.time()
    sio.start_background_task(match.run_match, r)
    rooms.push(r)
    return None


@sio.on("start")
def on_start():
    with LOCK:
        r = SID_ROOM.get(request.sid)
        if not r or r.host != request.sid or r.state != "lobby":
            return
        err = start_match(r)
        if err:
            emit("err", err)


def room_full(r):
    """Phòng chờ đã đủ đội: PvP = cả hai đội đủ size người; PvE = đội Xanh đủ size người. Không ai đang mất kết nối."""
    if r.eve or r.fill or r.dead or r.state != "lobby":
        return False
    if any(q.away for q in list(r.players.values()) + list(r.specs.values())):
        return False
    teams = (0,) if r.pve else (0, 1)
    return all(sum(1 for q in r.players.values() if q.team == t and not q.bot) >= r.size for t in teams)


def auto_loop():
    """Mỗi giây: phòng bật 'tự bắt đầu' mà đủ đội thì đếm ngược AUTO_START_S giây rồi vào trận; thiếu người lại thì huỷ đếm."""
    while True:
        sio.sleep(1)
        try:
            with LOCK:
                now = time.time()
                for r in list(ROOMS.values()):
                    if not r.auto:
                        if r.auto_at:
                            r.auto_at = None; rooms.push(r)
                        continue
                    if room_full(r) and now >= r.auto_block:
                        if not r.auto_at:
                            r.auto_at = now + AUTO_START_S; rooms.push(r)
                        elif now >= r.auto_at:
                            start_match(r)
                        else:
                            rooms.push(r)  # cập nhật số giây còn lại
                    elif r.auto_at:
                        r.auto_at = None; rooms.push(r)
        except Exception:
            traceback.print_exc()


@sio.on("pause")
def on_pause():
    with LOCK:
        r = SID_ROOM.get(request.sid)
        if r and r.host == request.sid and r.state == "playing" and r.phase in ("read", "play"):
            r.paused = not r.paused


@sio.on("drop")
def on_drop():
    with LOCK:
        r = SID_ROOM.get(request.sid)
        p = r.players.get(request.sid) if r else None
        if p and p.carry >= 0 and p.down <= 0 and r.phase == "play" and not r.paused:
            r.ev.append(["nf", 3, p.pid, r.flags[p.carry]["letter"], -1])
            physics.drop_flag(r, p)
            p.nopick = time.time() + 1.5
            r.ev.append(["p", round(p.x), round(p.y), p.team])
        elif p and p.carry < 0 and p.down <= 0 and p.kbt <= 0 and p.team in (0, 1) and r.phase == "play" and not r.paused \
                and r.unp[p.team] < UNPLANT_MAX:
            # không vác cờ mà bấm F cạnh lá cờ nhà đã cắm: bắt đầu nhổ cờ (phải đứng yên cạnh cờ đủ UNPLANT_S giây)
            k = next((k for k, f in enumerate(r.flags) if f["planted"] == p.team
                      and math.hypot(p.x - f["x"], p.y - f["y"]) < UNPLANT_R), -1)
            if k >= 0:
                p.un = k; p.prog = 0.0; p.pf = -1
