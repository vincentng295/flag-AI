# -*- coding: utf-8 -*-
"""Chat, danh sách online, tin nhắn riêng, lời mời."""
import json, time, traceback
from flask import request
from flask_socketio import emit
from ..state import LOCK, SID_ROOM, sio
from ..models import clean
from ..events import host as host_mod
from ..game import snapshot
from .. import matchmaking
from .. import rooms


# ---------- chat: kênh đội ("t") và kênh cả map ("a") ----------
CHAT_MAX, CHAT_GAP = 120, 0.6   # độ dài tối đa / giãn cách tối thiểu giữa 2 tin của một người (giây)
CHAT_LAST = {}
@sio.on("chat")
def on_chat(d):
    sid = request.sid
    if not isinstance(d, dict):
        return
    m = " ".join(clean(d.get("m"), CHAT_MAX).split())
    now = time.time()
    if not m or now - CHAT_LAST.get(sid, 0.0) < CHAT_GAP:
        return
    CHAT_LAST[sid] = now
    with LOCK:
        r = SID_ROOM.get(sid)
        p = (r.players.get(sid) or r.specs.get(sid)) if r else None
        if not p:
            return
        ch = "t" if d.get("ch") == "t" else "a"
        msg = {"pid": p.pid, "nick": p.nick, "team": p.team, "ch": ch, "m": m}
        if ch == "a":
            sio.emit("chat", msg, to=r.code)
        else:  # kênh đội: chỉ đồng đội (khán giả chat với nhau)
            group = r.specs.values() if p.team < 0 else r.players.values()
            for q in list(group):
                if q.team == p.team and not q.bot and not q.away:
                    snapshot._emit_safe("chat", msg, q.sid)


# ---------- người đang online, chat riêng, lời mời vào phòng ----------
ONLINE = {}    # sid -> {"u": mã công khai của người chơi, "n": tên}
UID_SID = {}   # mã công khai -> sid (client chỉ biết mã, không biết sid)
DM_LAST = {}   # sid -> lúc gửi tin riêng gần nhất
INVITES = {}   # sid người được mời -> {mã phòng: (hạn dùng, phòng)}
INV_LAST = {}  # (sid chủ phòng, sid người được mời) -> lần mời gần nhất
INV_TTL, INV_GAP, ONLINE_MAX = 120.0, 5.0, 300
_online_sig = [""]
def set_nick(sid, nick):
    o = ONLINE.get(sid)
    if o and nick:
        o["n"] = nick


def online_list():
    """Danh sách người đang online kèm trạng thái: l = ở sảnh, q = đang ghép trận, r = trong phòng chờ, g = đang đánh, s = đang xem."""
    out = []
    for sid, o in list(ONLINE.items())[:ONLINE_MAX]:
        r = SID_ROOM.get(sid)
        st, rn = "l", ""
        if sid in matchmaking.MQT:
            st = "q"
        elif r:
            rn = r.name
            q = r.players.get(sid)
            st = ("g" if r.state == "playing" else "r") if q and q.team in (0, 1) else "s"
        out.append({"u": o["u"], "n": o["n"], "s": st, "rn": rn})
    return out


def online_loop():
    """Mỗi 1,5 giây: nếu danh sách online thay đổi thì gửi cho mọi người; dọn lịch sử lời mời cũ."""
    while True:
        sio.sleep(1.5)
        try:
            with LOCK:
                lst = online_list()
                sig = json.dumps(lst, sort_keys=True, ensure_ascii=False)
                if sig != _online_sig[0]:
                    _online_sig[0] = sig
                    sio.emit("online", lst)
                now = time.time()
                for k in [k for k, t in INV_LAST.items() if now - t > 60]:
                    INV_LAST.pop(k, None)
                for sid, dd in list(INVITES.items()):
                    for code in [c for c, v in dd.items() if v[0] < now]:
                        dd.pop(code, None)
                    if not dd:
                        INVITES.pop(sid, None)
        except Exception:
            traceback.print_exc()


@sio.on("nick")
def on_nick(d):
    nick = clean(d.get("nick") if isinstance(d, dict) else d, 14)
    with LOCK:
        set_nick(request.sid, nick)


@sio.on("dm")
def on_dm(d):
    """Tin nhắn riêng giữa hai người đang online (không lưu trên máy chủ)."""
    sid = request.sid
    if not isinstance(d, dict):
        return
    m = " ".join(clean(d.get("m"), CHAT_MAX).split())
    now = time.time()
    if not m or now - DM_LAST.get(sid, 0.0) < CHAT_GAP:
        return
    with LOCK:
        me = ONLINE.get(sid)
        to = UID_SID.get(str(d.get("to")))
        if not me:
            return
        if not to or to == sid or to not in ONLINE:
            return emit("err", "Người này đã offline.")
        DM_LAST[sid] = now
        t = ONLINE[to]
        ts = int(now * 1000)
        snapshot._emit_safe("dm", {"u": me["u"], "n": me["n"], "m": m, "ts": ts}, to)
        emit("dm", {"u": t["u"], "n": t["n"], "m": m, "ts": ts, "mine": True})


@sio.on("invite")
def on_invite(d):
    """Chủ phòng (đang ở phòng chờ) mời một người đang online vào phòng; người được mời thấy lời mời kèm thông tin phòng."""
    sid = request.sid
    if not isinstance(d, dict):
        return
    now = time.time()
    with LOCK:
        r = host_mod.host_room(sid)
        me = ONLINE.get(sid)
        if not r or r.state != "lobby" or not me:
            return emit("err", "Chỉ chủ phòng đang ở phòng chờ mới mời được người khác.")
        if r.locked:
            return emit("err", "Phòng đang khóa, hãy mở khóa phòng trước khi mời.")
        to = UID_SID.get(str(d.get("to")))
        if not to or to == sid or to not in ONLINE:
            return emit("err", "Người này không còn online.")
        nm = ONLINE[to]["n"]
        tr = SID_ROOM.get(to)
        if tr is r:
            return emit("err", f"{nm} đã ở trong phòng rồi.")
        if tr and tr.state == "playing" and not tr.dead and to in tr.players:
            return emit("err", f"{nm} đang trong trận, chưa mời được.")
        if now - INV_LAST.get((sid, to), 0.0) < INV_GAP:
            return emit("err", "Bạn vừa mời người này, đợi vài giây nhé.")
        INV_LAST[(sid, to)] = now
        INVITES.setdefault(to, {})[r.code] = (now + INV_TTL, r)
        room = {k: v for k, v in rooms.info(r).items() if k not in ("teams", "specs")}
        snapshot._emit_safe("invited", {"u": me["u"], "n": me["n"], "room": room, "ttl": int(INV_TTL)}, to)
        emit("invsent", {"n": nm})


@sio.on("inv_no")
def on_inv_no(d):
    """Người được mời từ chối: báo lại cho chủ phòng."""
    if not isinstance(d, dict):
        return
    with LOCK:
        me = ONLINE.get(request.sid)
        host = UID_SID.get(str(d.get("u")))
        got = INVITES.get(request.sid, {}).pop(str(d.get("code")), None)
        if me and host and got:
            snapshot._emit_safe("inv_no", {"n": me["n"]}, host)
