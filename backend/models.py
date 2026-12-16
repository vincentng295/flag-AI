# -*- coding: utf-8 -*-
"""Người chơi (P), phòng (Room) và hàm tiện ích."""
import hashlib, time
from .config import CHARS, HP, NCH, SHIELD_HP


SID_G = {}  # sid -> nhân vật đã chọn ở sảnh (gửi bằng sự kiện "char", có trước khi vào phòng)
def clamp_g(v):
    try:
        v = int(v)
    except (TypeError, ValueError):
        return 0
    return v if 0 <= v < NCH else 0


# ---------- mô hình ----------
def new_ai():
    return {"stuck_t": 0.0, "lx": 0.0, "ly": 0.0, "det": 0.0, "dd": (0.0, 0.0)}


class P:
    def __init__(s, sid, nick, pid):
        s.sid, s.nick, s.pid, s.team = sid, nick, pid, 0
        s.nopick = 0.0  # sau khi thả cờ, chưa nhặt lại được ngay
        s.ep = 0; s.tpos = 0.0  # ep: số lần máy chủ ép vị trí; tpos: lúc nhận vị trí client gần nhất
        s.g = clamp_g(SID_G.get(sid)); s.w = 0  # g: chỉ số nhân vật trong CHARS (0..9); w: 0 súng bóng nước/1 kiếm nhựa
        s.bot = False; s.ai = new_ai()
        s.auto = False; s.proxy = False  # auto: người thật đang AFK nên bot chơi thay tạm; proxy: bot thay người đã rời trận
        s.act = time.time(); s.cw = 0  # act: lần cuối người chơi thật sự thao tác; cw: vũ khí client báo lần trước
        s.up = 0; s.rk = 0  # up: cấp nâng cấp của đội (đặt đầu mỗi round); rk: số đạn tên lửa đang có
        s.score = s.kills = s.deaths = 0  # thống kê cả trận: điểm cá nhân (hạ người/quái), số lần hạ, số lần bị hạ
        s.tok = ""; s.away = False; s.awayAt = 0.0  # tok: token trình duyệt; away: đang mất kết nối, chờ vào lại
        s.roam = False  # khán giả đang đi dạo trên bản đồ (nhân vật thầy Hakuma, vị trí ở x, y); không phải người chơi nên không ai đánh trúng được
        s.reset()

    def reset(s):
        s.x = s.y = 0.0; s.a = 0.0; s.down = 0.0; s.cool = 0.0
        s.lv = 1; s.exp = 0; s.mhp = HP + s.up + CHARS[s.g][1]; s.hp = s.mhp; s.rk = 0
        s.sw = 0.0; s.dx = s.dy = 0.0; s.fire = False; s.fl = False; s.sh = False; s.carry = -1; s.prog = 0.0; s.pf = -1
        s.kbt = 0.0; s.kvx = s.kvy = 0.0  # kbt: thời gian còn bị bật lùi
        s.dsh = 0.0; s.dvx = s.dvy = 0.0; s.dgo = False; s.lkt = 0.0  # kiếm aimlock - dsh: còn lao vào địch; dgo: lao xong thì chém; lkt: còn khoá hướng
        s.un = -1  # chỉ số lá cờ nhà đang nhổ (-1 = không nhổ)
        s.rage = 0.0; s.ut = 0.0; s.ur = False  # nộ (0..100) / thời gian còn lại của tuyệt chiêu / yêu cầu bấm chiêu
        s.ch = 0.0; s.ca = 0.0; s.hopn = 0; s.hop = False; s.inv = 0.0  # Đại Bàng đang ngắm (ch) + hướng khoá (ca); Thỏ: số cú nhảy còn lại, bất tử
        s.slw = 0.0; s.slk = 1.0; s.zb = 0.0; s.fz = 0.0  # bị làm chậm (thời gian, hệ số) / đứng trên băng đồng đội / tích luỹ đóng băng
        s.shp = SHIELD_HP  # máu khiên
        s.bs = False; s.hc = 0; s.ux = s.uy = 0.0  # Mèo sẵn sàng đánh úp / Hổ đếm đòn hút máu / tâm vùng Bão Tuyết


class Room:
    def __init__(s, code, name, pw, size, rounds, host, pve=False, eve=False):
        s.code, s.name, s.pw, s.size, s.rounds, s.host = code, name, pw, size, rounds, host
        s.pve = pve  # PvE: đội Đỏ (1) là bot do máy điều khiển
        s.eve = eve and not pve  # EvE (demo): cả hai đội đều là bot, mọi người trong phòng (kể cả chủ phòng) chỉ xem
        s.fill = False  # phòng ghép nhanh có lấp chỗ thiếu bằng bot (cả hai đội)
        s.space = False; s.mets = []; s.mcd = 8.0  # map ngoài vũ trụ: mets = thiên thạch đang rơi (có vòng cảnh báo), mcd = hồi chiêu mưa thiên thạch tự nhiên
        s.night = False; s.zrush = ()  # map ban đêm (khó): có zombie; zrush = các đội đã cắm cờ làm zombie xông tới (để báo một lần)
        s.locked = False  # khóa phòng: không ai vào được nữa (người đang ở trong / đang chờ vào lại vẫn giữ chỗ)
        s.tlock = False  # khóa đội: người chơi thường không tự đổi đội được (chủ phòng vẫn đổi/chuyển được)
        s.rnd = False  # chia ngẫu nhiên người chơi vào hai đội mỗi khi chủ phòng bấm Bắt đầu
        s.late = False  # cho người mới vào chơi khi trận đã bắt đầu (nhận chỗ trống hoặc nhân vật do bot đang giữ hộ)
        s.auto = False; s.auto_at = None; s.auto_block = 0.0  # tự bắt đầu khi đủ đội: auto_at = lúc sẽ bắt đầu (đang đếm ngược), auto_block = chưa tự bắt đầu trước lúc này
        s.banned = set()  # token trình duyệt của người đã bị kick
        s.players = {}; s.specs = {}; s.nextpid = 1; s.state = "lobby"; s.phase = "lobby"
        s.flags = []; s.bullets = []; s.q = None; s.round = 0; s.tl = 0.0; s.ev = []
        s.unp = [0, 0]; s.total = [0, 0]; s.up = [0, 0]; s.hearts = []; s.rkp = []; s.rockets = []; s.dead = False; s.abort = False; s.paused = False; s.beat = time.time()


def clean(v, n):
    return "".join(ch for ch in str(v or "") if ch.isprintable()).strip()[:n]


def num(v, lo, hi, df):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return df


def hpw(pw):
    return hashlib.sha256(pw.encode()).hexdigest() if pw else ""


def cap(r):
    """Số chỗ chơi tối đa của người thật: PvP = 2 đội, PvE = chỉ đội Xanh (đội Đỏ là máy), EvE = không có (cả hai đội là máy)."""
    if r.eve:
        return 0
    return r.size if r.pve else r.size * 2
