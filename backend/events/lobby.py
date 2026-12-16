# -*- coding: utf-8 -*-
"""Sự kiện Socket.IO ở sảnh: kết nối, tạo / vào / vào lại phòng."""
import hmac, random, secrets, time
from flask import request
from flask_socketio import emit, join_room, leave_room
from socketio.exceptions import ConnectionRefusedError as RefuseConn
from ..config import HOST_KEEP_S, MAX_SPECS, REJOIN_S, TEAM_MAX, VERSION, VERSION_NAME
from ..gamemap import MAPINFO
from ..state import LOCK, ROOMS, SID_ROOM, TOK, sio
from ..models import Room, SID_G, cap, clamp_g, clean, hpw, new_ai, num
from ..events import social
from ..game import physics
from ..game import snapshot
from .. import rooms


# ---------- sự kiện lobby ----------
@sio.on("connect")
def _connect(auth=None):
    cv = auth.get("version") if isinstance(auth, dict) else None
    if str(cv) != str(VERSION):
        raise RefuseConn({"code": "version", "server": VERSION_NAME, "version": VERSION})
    TOK[request.sid] = clean(auth.get("tok"), 40)
    with LOCK:
        uid = secrets.token_hex(4)
        social.ONLINE[request.sid] = {"u": uid, "n": clean(auth.get("nick"), 14) or "Người chơi"}
        social.UID_SID[uid] = request.sid
        emit("uid", {"u": uid})
        emit("online", social.online_list())
    emit("rooms", rooms.rooms_list())


@sio.on("char")
def _char(d):
    """Chọn nhân vật ở sảnh. Chỉ áp dụng cho người đang ở sảnh phòng; đang trong trận thì chỉ ghi nhớ cho trận sau."""
    g = clamp_g(d.get("g") if isinstance(d, dict) else None)
    with LOCK:
        SID_G[request.sid] = g
        r = SID_ROOM.get(request.sid)
        p = (r.players.get(request.sid) or r.specs.get(request.sid)) if r else None
        if p and not p.bot and r.state == "lobby":
            p.g = g


@sio.on("disconnect")
def _disc():
    with LOCK:
        sid = request.sid
        o = social.ONLINE.pop(sid, None)
        if o:
            social.UID_SID.pop(o["u"], None)
        social.DM_LAST.pop(sid, None); social.INVITES.pop(sid, None)
        r = SID_ROOM.get(sid); p = r.players.get(sid) if r else None
        TOK.pop(sid, None); social.CHAT_LAST.pop(sid, None); SID_G.pop(sid, None)
        if p and not p.bot and p.tok and r.state == "playing" and REJOIN_S > 0 and not r.dead:
            # đang giữa trận: giữ chỗ REJOIN_S giây để học sinh vào lại (nhân vật đứng yên)
            p.away = True; p.awayAt = time.time(); p.dx = p.dy = 0.0; p.fire = p.fl = p.sh = False
            return
        q = p or (r.specs.get(sid) if r else None)
        if q and not q.bot and q.tok and r.state == "lobby" and r.host == sid and HOST_KEEP_S > 0 and not r.dead:
            # chủ phòng đóng trang / rớt mạng ở phòng chờ: giữ ghế chủ phòng HOST_KEEP_S giây, vào lại (cùng trình duyệt) là nhận lại
            q.away = True; q.awayAt = time.time()
            rooms.push(r)
            return
        rooms.drop(sid)


@sio.on("create")
def on_create(d):
    d = d or {}; sid = request.sid
    nick = clean(d.get("nick"), 14) or "Người chơi"
    name = clean(d.get("name"), 24) or "Phòng của " + nick
    with LOCK:
        social.set_nick(sid, nick)
        rooms.drop(sid)
        code = str(random.randint(1000, 9999))
        while code in ROOMS:
            code = str(random.randint(1000, 9999))
        r = Room(code, name, hpw(clean(d.get("pw"), 20)), num(d.get("size"), 1, TEAM_MAX, 3), num(d.get("rounds"), 1, 5, 3), sid, bool(d.get("pve")), bool(d.get("eve")))
        ROOMS[code] = r
        p = rooms.add_player(r, sid, nick)
        emit("me", {"pid": p.pid}); rooms.push(r)


def late_slot(r):
    """Chỗ cho người vào muộn: (đội, nhân vật bot đang giữ hộ hoặc None). Ưu tiên đội ít người thật hơn; nhận lại nhân vật bot giữ hộ trước, rồi mới tới ghế trống."""
    best = None
    for t in ((0,) if r.pve else (0, 1)):
        mem = [q for q in r.players.values() if q.team == t]
        hum = sum(1 for q in mem if not q.bot)
        proxy = next((q for q in mem if q.proxy), None)
        if proxy:
            cand = (hum, 0, t, proxy)
        elif len(mem) < r.size:
            cand = (hum, 1, t, None)
        else:
            continue
        if best is None or cand[:2] < best[:2]:
            best = cand
    return (best[2], best[3]) if best else None


def late_join(r, sid, nick, slot):
    t, old = slot
    now = time.time()
    if old is None:
        p = rooms.add_player(r, sid, nick, team=t)
        p.up = r.up[t]; p.reset(); physics.spawn(r, p)
    else:  # nhận lại nhân vật do bot đang giữ hộ người đã rời (giữ máu, cờ, điểm)
        r.players.pop(old.sid, None)
        p = old
        p.sid, p.nick, p.bot, p.proxy, p.auto, p.away = sid, nick, False, False, False, False
        p.tok = TOK.get(sid, ""); p.g = clamp_g(SID_G.get(sid)); p.w = 0
        p.ai = new_ai(); p.dx = p.dy = 0.0; p.fire = p.fl = p.sh = False
        p.ep += 1; p.tpos = now + 2.0
        r.players[sid] = p; SID_ROOM[sid] = r
        sio.server.enter_room(sid, r.code, namespace="/")
    p.act = now
    r.ev.append(["nf", 9, p.pid, 0, -1])
    return p


def rd_payload(r):
    return {"i": r.round, "n": r.rounds, "q": {"question": r.q["question"], "options": r.q["options"]},
            "players": snapshot.roster(r), "map": MAPINFO, "night": r.night, "space": r.space, "up": list(r.up)}


@sio.on("join")
def on_join(d):
    d = d or {}; sid = request.sid
    nick = clean(d.get("nick"), 14) or "Người chơi"
    with LOCK:
        r = ROOMS.get(str(d.get("code")))
        if not r:
            return emit("err", "Phòng không còn tồn tại.")
        social.set_nick(sid, nick)
        tok = TOK.get(sid, "")
        iv = social.INVITES.get(sid, {}).get(r.code)
        invited = bool(iv and iv[0] > time.time() and iv[1] is r)  # chủ phòng đã mời đích danh: không cần nhập mật khẩu
        if tok and tok in r.banned:
            return emit("err", "Chủ phòng đã mời bạn ra khỏi phòng này, bạn không vào lại được.")
        if r.locked:
            return emit("err", "Phòng đã bị chủ phòng khóa, hiện không ai vào được.")
        if r.pw and not invited and not hmac.compare_digest(r.pw, hpw(clean(d.get("pw"), 20))):
            return emit("err", "Sai mật khẩu phòng.")
        want = r.state == "playing" and r.late and not r.eve and not r.dead and not r.abort
        if not (want and late_slot(r)) and len(r.specs) >= MAX_SPECS and (r.state != "lobby" or sum(1 for q in r.players.values() if not q.bot) >= cap(r)):
            return emit("err", "Ghế khán giả đã đầy.")
        social.INVITES.get(sid, {}).pop(r.code, None)
        rooms.drop(sid)
        slot = late_slot(r) if want else None  # tính SAU drop: người vừa thoát trận có thể nhận lại chính nhân vật cũ
        if slot:
            p = late_join(r, sid, nick, slot)
            emit("me", {"pid": p.pid}); rooms.push(r)
            sio.emit("ros", snapshot.roster(r), to=r.code)  # các client khác cần biết tên người mới
            if r.q:
                emit("rd", rd_payload(r))
            return
        # phòng đang chơi (không cho vào muộn) hoặc đã đủ người: vào ghế khán giả
        spec = r.state != "lobby" or len(r.players) >= cap(r)
        p = rooms.add_player(r, sid, nick, spec)
        emit("me", {"pid": p.pid}); rooms.push(r)
        if r.state == "playing" and r.q:
            emit("rd", {"i": r.round, "n": r.rounds, "q": {"question": r.q["question"], "options": r.q["options"]},
                        "players": snapshot.roster(r), "map": MAPINFO, "night": r.night, "space": r.space})


@sio.on("leave")
def on_leave():
    with LOCK:
        rooms.drop(request.sid)
    emit("left")


@sio.on("rejoin")
def on_rejoin(d):
    """Vào lại đúng người chơi cũ (khớp token trình duyệt): giữa trận, hoặc chủ phòng đóng trang ở phòng chờ."""
    d = d or {}; sid = request.sid
    tok = TOK.get(sid, "")
    with LOCK:
        r = ROOMS.get(str(d.get("code")))
        old = od = None
        if r and tok and sid not in r.players and sid not in r.specs:
            for dd in (r.players, r.specs):
                for k, q in dd.items():
                    if q.bot or not q.tok or not hmac.compare_digest(q.tok.encode(), tok.encode()):
                        continue
                    if (dd is r.players and r.state == "playing") or q.away:
                        old, od = k, dd
                        break
                if old is not None:
                    break
        if old is None:
            return emit("rejoin_fail", "Không kết nối lại được: phòng/trận đã kết thúc hoặc đã hết thời gian giữ chỗ.")
        playing = r.state == "playing"
        p = od.pop(old)
        SID_ROOM.pop(old, None)
        try:
            leave_room(r.code, sid=old)
        except Exception:
            pass
        if not p.away:
            sio.emit("kicked", to=old)  # kết nối cũ vẫn còn sống (tab khác): báo cho nó biết
        was_away = p.away
        p.sid, p.away = sid, False
        p.auto = False; p.act = time.time(); p.ai = new_ai()
        if was_away and playing:
            r.ev.append(["nf", 5, p.pid, 0, -1])  # bảng tin: quay lại, tự điều khiển tiếp
        p.dx = p.dy = 0.0; p.fire = p.fl = p.sh = False
        p.ep += 1; p.tpos = time.time() + 2.0
        od[sid] = p; SID_ROOM[sid] = r
        join_room(r.code, sid=sid)
        if r.host == old:
            r.host = sid
        emit("rejoined"); emit("me", {"pid": p.pid}); rooms.push(r)
        if playing and r.q and od is r.players:
            emit("rd", rd_payload(r))


def seat_to(r, sid, t):
    """Đổi chỗ ngồi trong phòng chờ: t = 0/1 (đội) hoặc 2 (khán giả). Trả về chuỗi lỗi hoặc None."""
    p = r.players.get(sid) or r.specs.get(sid)
    if not p:
        return None
    cur = 2 if sid in r.specs else p.team
    if t == cur:
        return None
    if t == 2:
        if len(r.specs) >= MAX_SPECS:
            return "Ghế khán giả đã đầy."
        r.players.pop(sid, None); p.team = -1; r.specs[sid] = p
    else:
        if r.eve:
            return "Phòng EvE: cả hai đội do máy điều khiển, bạn chỉ xem được."
        if r.pve and t == 1:
            return "Phòng PvE: đội Đỏ do máy điều khiển."
        if sum(1 for q in r.players.values() if q.team == t) >= r.size:
            return "Đội này đã đủ người."
        r.specs.pop(sid, None); p.team = t; r.players[sid] = p
    rooms.push(r)
    return None


@sio.on("seat")
def on_seat(d):
    """Đổi chỗ ngồi trong phòng chờ: 0/1 = đội, 2 = ghế khán giả."""
    sid = request.sid
    with LOCK:
        r = SID_ROOM.get(sid)
        if not r or r.state != "lobby":
            return
        t = num(d, 0, 2, -1) if not isinstance(d, dict) else num(d.get("t"), 0, 2, -1)
        if t < 0:
            return
        if r.tlock and r.host != sid:
            return emit("err", "Chủ phòng đã khóa đội: bạn không đổi đội được.")
        err = seat_to(r, sid, t)
        if err:
            emit("err", err)


@sio.on("team")
def on_team():
    with LOCK:
        r = SID_ROOM.get(request.sid)
        if not r or r.state != "lobby":
            return
        p = r.players.get(request.sid)
        if not p:
            return
        if r.pve or r.eve:
            return emit("err", "Phòng PvE: đội Đỏ do máy điều khiển." if r.pve else "Phòng EvE: cả hai đội do máy điều khiển.")
        if r.tlock and r.host != request.sid:
            return emit("err", "Chủ phòng đã khóa đội: bạn không đổi đội được.")
        t = 1 - p.team
        if sum(1 for q in r.players.values() if q.team == t) >= r.size:
            return emit("err", "Đội kia đã đủ người.")
        p.team = t; rooms.push(r)
