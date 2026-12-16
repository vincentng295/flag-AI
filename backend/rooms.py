# -*- coding: utf-8 -*-
"""Quản lý phòng: thông tin, thêm / rời phòng."""
import math, random, time
from flask_socketio import leave_room
from .state import ROOMS, SID_ROOM, TOK, sio
from .models import P, cap
from .game import bots
from . import matchmaking


def info(r):
    return {"code": r.code, "name": r.name, "size": r.size, "rounds": r.rounds, "pw": bool(r.pw), "state": r.state,
            "pve": r.pve, "eve": r.eve, "max": cap(r), "n": sum(1 for q in r.players.values() if not q.bot), "ns": len(r.specs),
            "host": (r.players.get(r.host) or r.specs.get(r.host) or P(0, "", 0)).pid,
            "night": r.night, "space": r.space, "locked": r.locked, "tlock": r.tlock, "rnd": r.rnd, "late": r.late, "auto": r.auto,
            "ain": max(0, int(math.ceil(r.auto_at - time.time()))) if r.auto_at else -1,
            "teams": [[{"pid": p.pid, "nick": p.nick, "aw": int(p.away)} for p in r.players.values() if p.team == t and not p.bot] for t in (0, 1)],
            "specs": [{"pid": p.pid, "nick": p.nick, "aw": int(p.away)} for p in r.specs.values()]}


def rooms_list():
    return [{k: v for k, v in info(r).items() if k not in ("teams", "specs")} for r in ROOMS.values()]


def push(r):
    sio.emit("room", info(r), to=r.code)
    sio.emit("rooms", rooms_list())


def add_player(r, sid, nick, spec=False, team=None):
    p = P(sid, nick, r.nextpid); r.nextpid += 1
    if spec or r.eve:  # phòng EvE: ai vào cũng là khán giả
        p.team = -1; r.specs[sid] = p
    else:
        c = [sum(1 for q in r.players.values() if q.team == t) for t in (0, 1)]
        if team is not None:
            p.team = team
        elif r.pve:
            p.team = 0
        elif c[0] == c[1]:
            p.team = random.randint(0, 1) if r.rnd else 0
        else:
            p.team = 0 if c[0] < c[1] else 1
        r.players[sid] = p
    SID_ROOM[sid] = r
    p.tok = TOK.get(sid, "")
    sio.server.enter_room(sid, r.code, namespace="/")  # không dùng join_room: nó cần request context, mà ghép trận chạy ở luồng nền
    return p


def drop(sid):
    matchmaking.unq(sid)
    r = SID_ROOM.pop(sid, None)
    if not r:
        return
    p = r.players.get(sid)
    r.specs.pop(sid, None)
    try:
        leave_room(r.code, sid=sid)
    except Exception:
        pass
    if p and r.state == "playing" and not r.dead and not r.abort and p.team in (0, 1) and not p.bot:
        bots.to_bot(r, sid, p)  # đang giữa trận: nhân vật KHÔNG rời đi mà do bot điều khiển tiếp (cờ đang vác vẫn do bot mang)
    else:
        r.players.pop(sid, None)
        if p and 0 <= p.carry < len(r.flags):
            f = r.flags[p.carry]; f["c"] = None; f["x"], f["y"] = p.x, p.y
    humans = {k: q for k, q in r.players.items() if not q.bot}
    if not humans and not r.specs:
        r.dead = True; ROOMS.pop(r.code, None)
    else:
        if r.host == sid:
            r.host = next(iter(humans or r.specs)); r.paused = False
        if r.state == "playing" and (not any(q.team == 0 for q in r.players.values()) or not any(q.team == 1 for q in r.players.values())):
            r.abort = True
        push(r)
    sio.emit("rooms", rooms_list())
