# -*- coding: utf-8 -*-
"""Sự kiện phòng chờ dành cho chủ phòng."""
import random
from flask import request
from flask_socketio import emit
from ..config import TEAM_MAX
from ..state import LOCK, SID_ROOM, sio
from ..models import clean, num
from ..events import lobby
from ..events import social
from .. import rooms


# ---------- chỉnh phòng chờ: đổi tên, cài đặt, nhường chủ phòng, kick, chuyển đội ----------
def host_room(sid):
    r = SID_ROOM.get(sid)
    return r if r and r.host == sid and not r.dead else None


def find_member(r, pid):
    for dd in (r.players, r.specs):
        for k, q in dd.items():
            if q.pid == pid and not q.bot:
                return k, q
    return None, None


@sio.on("rename")
def on_rename(d):
    """Đổi tên khi đang ở phòng chờ (đang trong trận thì không đổi để bảng tin/thống kê khỏi lẫn)."""
    sid = request.sid
    with LOCK:
        r = SID_ROOM.get(sid)
        p = (r.players.get(sid) or r.specs.get(sid)) if r else None
        if not p or r.state != "lobby":
            return
        nick = clean(d.get("nick") if isinstance(d, dict) else d, 14)
        if not nick:
            return emit("err", "Tên không được để trống.")
        social.set_nick(sid, nick)
        if nick != p.nick:
            p.nick = nick; rooms.push(r)


@sio.on("cfg")
def on_cfg(d):
    """Chủ phòng chỉnh cài đặt. Khóa phòng / cho vào muộn đổi được bất cứ lúc nào; còn lại chỉ ở phòng chờ."""
    d = d if isinstance(d, dict) else {}
    with LOCK:
        r = host_room(request.sid)
        if not r:
            return
        if "locked" in d:
            r.locked = bool(d["locked"])
        if "late" in d:
            r.late = bool(d["late"]) and not r.eve
        if "auto" in d:
            r.auto = bool(d["auto"]) and not r.fill
            if not r.auto:
                r.auto_at = None
        if any(k in d for k in ("size", "rounds", "tlock", "rnd", "night", "space")):
            if r.state != "lobby":
                emit("err", "Bản đồ, số người mỗi đội, số round, khóa đội và chia đội ngẫu nhiên chỉ đổi được ở phòng chờ.")
            else:
                if "tlock" in d:
                    r.tlock = bool(d["tlock"])
                if "night" in d:
                    r.night = bool(d["night"])
                if "space" in d:
                    r.space = bool(d["space"])
                if r.space:
                    r.night = False  # hai map đặc biệt không đi cùng nhau
                if "rnd" in d:
                    r.rnd = bool(d["rnd"]) and not (r.pve or r.eve)
                if "rounds" in d:
                    r.rounds = num(d["rounds"], 1, 5, r.rounds)
                if "size" in d:
                    n = num(d["size"], 1, TEAM_MAX, r.size)
                    top = max(sum(1 for q in r.players.values() if q.team == t and not q.bot) for t in (0, 1))
                    if n < top:
                        emit("err", f"Không đổi sang {n}v{n} được: đang có đội {top} người.")
                    else:
                        r.size = n
        rooms.push(r)  # luôn gửi lại để ô chọn của chủ phòng khớp với trạng thái thật (kể cả khi bị từ chối)


@sio.on("cede")
def on_cede(d):
    """Nhường chủ phòng cho một người đang ở trong phòng."""
    with LOCK:
        r = host_room(request.sid)
        if not r or not isinstance(d, dict):
            return
        k, q = find_member(r, num(d.get("pid"), 0, 10 ** 9, -1))
        if not q or k == request.sid:
            return
        if q.away:
            return emit("err", "Người này đang mất kết nối, chưa nhường chủ phòng được.")
        r.host = k
        rooms.push(r)


@sio.on("kick")
def on_kick(d):
    """Mời một người ra khỏi phòng (không vào lại được bằng trình duyệt đó). Đang giữa trận thì nhân vật do bot chơi tiếp."""
    with LOCK:
        r = host_room(request.sid)
        if not r or not isinstance(d, dict):
            return
        k, q = find_member(r, num(d.get("pid"), 0, 10 ** 9, -1))
        if not q or k == request.sid:
            return
        if q.tok:
            r.banned.add(q.tok)
        if not q.away:
            sio.emit("kicked_out", to=k)
        rooms.drop(k)


@sio.on("mv")
def on_mv(d):
    """Chủ phòng chuyển người khác sang đội 0/1 hoặc ghế khán giả (2); dùng được cả khi đã khóa đội."""
    with LOCK:
        r = host_room(request.sid)
        if not r or r.state != "lobby" or not isinstance(d, dict):
            return
        k, q = find_member(r, num(d.get("pid"), 0, 10 ** 9, -1))
        t = num(d.get("t"), 0, 2, -1)
        if not q or t < 0:
            return
        err = lobby.seat_to(r, k, t)
        if err:
            emit("err", err)


def shuffle_teams(r):
    """Chia ngẫu nhiên người chơi thật vào hai đội, chênh nhau tối đa 1 người."""
    mem = [p for p in r.players.values() if not p.bot]
    random.shuffle(mem)
    first = random.randint(0, 1)
    for i, p in enumerate(mem):
        p.team = (first + i) % 2
