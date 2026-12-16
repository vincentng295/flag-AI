# -*- coding: utf-8 -*-
"""Gửi trạng thái cho từng client."""
import math
from ..config import SEE_R, SWORD_T, UNPLANT_MAX
from ..state import sio
from ..game import combat
from ..game import monsters
from ..game import physics


def _emit_safe(ev, data, sid):
    try:
        sio.emit(ev, data, to=sid)
    except Exception:
        pass  # một client lỗi/đã đóng không được làm hỏng cả trận


def seen_by(p, t, seers, owl):
    """Đội t có thấy p không: đồng đội / Cú soi sáng thấy hết; núp bụi hoặc Mèo tàng hình chỉ lộ khi có người đội t ở gần."""
    if p.team == t or owl:
        return True
    bush = physics.in_bush(p.x, p.y)
    if not bush and not (p.g == 6 and p.ut > 0):
        return True
    rad = SEE_R if bush else 80.0
    return any(math.hypot(p.x - s.x, p.y - s.y) < rad for s in seers)


def send_state(r):
    """Mỗi đội nhận một bản trạng thái riêng: địch đứng trong bụi cỏ (không có đồng đội ở gần) sẽ bị ẩn."""
    evs, r.ev = r.ev, []
    sx = [[p.pid, round(p.x), round(p.y)] for p in list(r.specs.values()) if p.roam and not p.away]  # khán giả đang đi dạo (ai cũng thấy)
    for t in (0, 1):
        team = [p for p in list(r.players.values()) if p.team == t and not p.bot and not p.away]
        if not team:
            continue
        seers = [p for p in team if p.down <= 0]
        owl = combat.owl_on(r, t)
        vis = [p for p in list(r.players.values()) if seen_by(p, t, seers, owl)]
        ids = {p.pid for p in vis}
        st = {"ph": r.phase, "tl": round(r.tl, 1), "i": r.round, "tot": r.total, "pz": r.paused, "sx": sx,
              "p": [[p.pid, p.team, round(p.x), round(p.y), round(p.a, 2), p.hp, round(p.down, 1), p.carry, round(p.prog, 2), p.g, p.w, round(max(p.sw, 0) / SWORD_T, 2), p.ep, p.lv, p.exp, p.mhp, int(combat.shielding(p)), int(p.kbt > 0), p.up, p.rk, 1 if p.dsh > 0 else (2 if p.lkt > 0 else 0), round(combat.speed_mult(p), 2), round(max(p.ut, 0.0), 1), int(p.rage), round(p.ca, 2) if p.ch > 0 else 9, round(p.ux), round(p.uy), round(p.shp, 1)] for p in vis],
              "f": [[round(f["x"]), round(f["y"]), f["c"].pid if f["c"] else 0, f["planted"]] if (not f["c"] or f["c"].pid in ids)
                    else [-1, -1, f["c"].pid, -1] for f in r.flags],
              "b": [[round(b["x"]), round(b["y"]), b["t"], b["o"].pid, b.get("dmg", 1)] for b in r.bullets], "ev": evs, "kp": r.kp, "un": r.unp, "um": UNPLANT_MAX, "mt": [[round(m["x"]), round(m["y"]), round(m["r"]), round(m["t"], 2), m["tt"]] for m in r.mets],
              "rk": [[round(k["x"]), round(k["y"]), round(k["a"], 2), k["t"], k["o"].pid] for k in r.rockets],
              "hr": [[round(h["x"]), round(h["y"]), int(h["t"] <= 0)] for h in r.hearts],
              "rp": [[round(k["x"]), round(k["y"]), int(k["t"] <= 0)] for k in r.rkp],
              "mo": [monsters.mon_pack(mo) for mo in r.mons if mo["alive"]],
              "ob": [[round(o["x"]), round(o["y"]), o["k"]] for o in r.orbs],
              "ps": [[q.pid, q.score, q.kills, q.deaths] for q in list(r.players.values())]}
        for p in team:
            _emit_safe("st", st, p.sid)
    if r.specs:
        everyone = list(r.players.values())
        full = {"ph": r.phase, "tl": round(r.tl, 1), "i": r.round, "tot": r.total, "pz": r.paused, "sp": 1, "sx": sx,
                "p": [[p.pid, p.team, round(p.x), round(p.y), round(p.a, 2), p.hp, round(p.down, 1), p.carry, round(p.prog, 2), p.g, p.w, round(max(p.sw, 0) / SWORD_T, 2), p.ep, p.lv, p.exp, p.mhp, int(combat.shielding(p)), int(p.kbt > 0), p.up, p.rk, 1 if p.dsh > 0 else (2 if p.lkt > 0 else 0), round(combat.speed_mult(p), 2), round(max(p.ut, 0.0), 1), int(p.rage), round(p.ca, 2) if p.ch > 0 else 9, round(p.ux), round(p.uy), round(p.shp, 1)] for p in everyone],
                "f": [[round(f["x"]), round(f["y"]), f["c"].pid if f["c"] else 0, f["planted"]] for f in r.flags],
                "b": [[round(b["x"]), round(b["y"]), b["t"], b["o"].pid, b.get("dmg", 1)] for b in r.bullets], "ev": evs, "kp": r.kp, "un": r.unp, "um": UNPLANT_MAX, "mt": [[round(m["x"]), round(m["y"]), round(m["r"]), round(m["t"], 2), m["tt"]] for m in r.mets],
              "rk": [[round(k["x"]), round(k["y"]), round(k["a"], 2), k["t"], k["o"].pid] for k in r.rockets],
              "hr": [[round(h["x"]), round(h["y"]), int(h["t"] <= 0)] for h in r.hearts],
              "rp": [[round(k["x"]), round(k["y"]), int(k["t"] <= 0)] for k in r.rkp],
                "mo": [monsters.mon_pack(mo) for mo in r.mons if mo["alive"]],
                "ob": [[round(o["x"]), round(o["y"]), o["k"]] for o in r.orbs],
              "ps": [[q.pid, q.score, q.kills, q.deaths] for q in list(r.players.values())]}
        for p in list(r.specs.values()):
            _emit_safe("st", full, p.sid)


def roster(r):
    return [{"pid": p.pid, "nick": p.nick, "team": p.team} for p in r.players.values()]
