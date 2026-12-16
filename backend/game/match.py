# -*- coding: utf-8 -*-
"""Vòng đời round / trận và dọn phòng."""
import random, time, traceback
from ..config import AUTO_AFTER_S, DT, HEART_SPOTS_T, HOST_KEEP_S, PLAY_S, PTS_BAD, PTS_OK, READ_S, REJOIN_S, RESULT_S, RK_SPOTS_T, T, UP_MAX
from ..gamemap import FLAG_SETS, MAPINFO
from ..state import LOCK, ROOMS, sio
from ..questions import load_questions, next_question
from ..game import bots
from ..game import loop
from ..game import monsters
from ..game import physics
from ..game import snapshot
from .. import rooms


def expire_away(r):
    """Hết thời gian giữ chỗ thì loại: người chơi mất kết nối giữa trận (REJOIN_S), hoặc chủ phòng đóng trang ở phòng chờ (HOST_KEEP_S)."""
    lim = REJOIN_S if r.state == "playing" else HOST_KEEP_S
    if lim <= 0:
        return
    now = time.time()
    for k, q in list(r.players.items()) + list(r.specs.items()):
        if q.away and now - q.awayAt > lim:
            rooms.drop(k)


def wait(r, secs, live, phase):
    end = time.time() + secs; nxt = last = time.time()
    while True:
        if r.dead or r.abort:
            return False
        now = time.time()
        if r.paused:
            end += now - last; nxt = now
        last = now
        left = end - now
        if left <= 0:
            return True
        r.beat = time.time()
        try:
            with LOCK:
                r.phase = phase; r.tl = left
                expire_away(r)
                if r.paused:
                    for q in r.players.values():
                        q.act = time.time()
                if phase in ("read", "play"):
                    if not r.paused:
                        loop.step(r, live)
                    snapshot.send_state(r)
        except Exception:
            print("[!] Lỗi vòng lặp trận, phòng", r.code); traceback.print_exc()
        nxt += DT
        sio.sleep(max(0.0, nxt - time.time()))


def play_round(r, i):
    q = next_question(); n = len(q["options"])
    spots = FLAG_SETS[min(4, max(2, n))][:n]
    random.shuffle(spots)
    with LOCK:
        r.q, r.round, r.bullets, r.ev, r.paused = q, i, [], [], False
        r.rockets = []
        r.hearts = [{"x": a * T, "y": b * T, "t": 0.0} for a, b in HEART_SPOTS_T]
        r.rkp = [{"x": a * T, "y": b * T, "t": 0.0} for a, b in RK_SPOTS_T]
        r.flags = [{"x": spots[k][0] * T, "y": spots[k][1] * T, "c": None, "planted": -1, "slot": 0, "letter": k,
                    "hx": spots[k][0] * T, "hy": spots[k][1] * T} for k in range(n)]
        r.unp = [0, 0]; r.zrush = ()
        for p in r.players.values():
            p.up = r.up[p.team] if p.team in (0, 1) else 0
            p.reset(); physics.spawn(r, p)
        monsters.make_mons(r)
        sio.emit("rd", {"i": i, "n": r.rounds, "q": {"question": q["question"], "options": q["options"]},
                        "players": snapshot.roster(r), "map": MAPINFO, "night": r.night, "space": r.space, "up": list(r.up)}, to=r.code)
    if not wait(r, READ_S, False, "read"):
        return False
    if not wait(r, PLAY_S, True, "play"):
        return False
    with LOCK:
        planted = [[f["letter"], f["planted"]] for f in r.flags if f["planted"] >= 0]
        delta = [0, 0]
        for letter, t in planted:
            delta[t] += PTS_OK if letter == q["ok"] else PTS_BAD
        upg = [False, False]
        for letter, t in planted:
            if letter == q["ok"] and r.up[t] < UP_MAX:
                r.up[t] += 1; upg[t] = True  # đội cắm đúng cờ: round sau +1 máu tối đa, súng/kiếm mạnh hơn, khiên rộng hơn
        delta[0] += r.kp[0]; delta[1] += r.kp[1]  # điểm hạ quái và hạ đối thủ
        r.total = [r.total[0] + delta[0], r.total[1] + delta[1]]
        res = {"ok": q["ok"], "explanation": q["explanation"], "planted": planted, "delta": delta, "tot": r.total, "last": i == r.rounds - 1,
               "up": list(r.up), "upg": upg, "upmax": UP_MAX}
        r.bullets = []; r.rockets = []
    sio.emit("res", res, to=r.code)
    return wait(r, RESULT_S, False, "result")


def finish_match(r):
    """Kết thúc trận (kể cả khi luồng trận bị lỗi): đưa phòng về sảnh, loại người mất kết nối, báo client."""
    with LOCK:
        r.state = "lobby"; r.phase = "lobby"; r.flags = []; r.bullets = []; r.rockets = []; r.paused = False
        r.auto_at = None; r.auto_block = time.time() + AUTO_AFTER_S
        for q in list(r.specs.values()):  # hết trận: khán giả đang đi dạo trở lại chế độ xem
            if q.roam:
                q.roam = False; snapshot._emit_safe("roamed", {"on": False}, q.sid)
        # thống kê cả trận (gồm cả bot) gửi kèm thông báo kết thúc để hiện bảng tổng kết + chúc mừng
        stats = [[q.pid, q.nick, q.team, q.score, q.kills, q.deaths] for q in r.players.values()]
        for k, q in list(r.players.items()):  # hết trận: người còn đang mất kết nối thì bị loại khỏi phòng
            if q.away:
                rooms.drop(k)
        bots.remove_bots(r)
        r.up = [0, 0]
        for p in list(r.players.values()):
            p.up = 0; p.reset(); p.auto = False; p.act = time.time()
    if not r.dead:
        sio.emit("end", {"tot": r.total, "aborted": r.abort, "stats": stats}, to=r.code)
        r.abort = False
        with LOCK:
            rooms.push(r)


def run_match(r):
    try:
        _run_match(r)
    except Exception:
        print("[!] Lỗi trong trận, phòng", r.code); traceback.print_exc()
        r.abort = True
    finally:
        try:
            finish_match(r)
        except Exception:
            traceback.print_exc()


def janitor():
    """Dọn phòng treo: phòng không còn ai, hoặc phòng 'đang chơi' mà luồng trận đã chết / đứng quá lâu."""
    while True:
        sio.sleep(15)
        try:
            with LOCK:
                now = time.time()
                for r in list(ROOMS.values()):
                    expire_away(r)
                    humans = [q for q in r.players.values() if not q.bot]
                    if not humans and not r.specs:
                        r.dead = True; ROOMS.pop(r.code, None); print("[*] Dọn phòng trống", r.code)
                    elif r.state == "playing" and now - getattr(r, "beat", now) > 20:
                        print("[!] Phòng", r.code, "đứng im >20s, ép kết thúc trận"); r.abort = True
                        finish_match(r)
                sio.emit("rooms", rooms.rooms_list())
        except Exception:
            traceback.print_exc()


def _run_match(r):
    load_questions()
    r.total = [0, 0]; r.up = [0, 0]
    with LOCK:
        bots.remove_bots(r)
        if r.pve:
            bots.add_bots(r)
        elif r.eve or r.fill:  # EvE: lập đủ size bot cho CẢ HAI đội (không có người chơi thật)
            bots.fill_bots(r)
        for q in r.players.values():
            q.score = q.kills = q.deaths = 0; q.up = 0
        sio.emit("room", rooms.info(r), to=r.code)
    for i in range(r.rounds):
        if not play_round(r, i):
            break
