# -*- coding: utf-8 -*-
"""Cấu hình (.env), phiên bản và hằng số cân bằng game."""
import json, os
try:  # long-polling: mặc định chỉ nhận 16 gói/lượt POST, client gửi input dày sẽ bị "Too many packets in payload"
    from engineio import payload as _eio_payload
    _eio_payload.Payload.max_decode_packets = 600
except Exception:
    pass


BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # gốc project: .env, .tls, cloudflared
FRONTEND_DIR = os.path.join(BASE, "frontend")
DATA_DIR = os.path.join(BASE, "backend", "data")
def load_env():
    path = os.path.join(BASE, os.getenv("ENV_FILE", ".env"))
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


load_env()
def env_num(k, d):
    try:
        return type(d)(os.getenv(k, str(d)).strip())
    except ValueError:
        return d


def env_bool(k, d=False):
    return os.getenv(k, str(d)).strip().lower() in ("1", "true", "yes")


HOST = os.getenv("HOST", "0.0.0.0")
PORT = env_num("PORT", 8889)
# HTTPS trực tiếp (không qua Cloudflare Tunnel): chỉ bật khi có HTTPS_CERT hợp lệ
TLS_HOST = os.getenv("TLS_HOST", "0.0.0.0").strip() or "0.0.0.0"
TLS_PORT = env_num("TLS_PORT", 443)
HTTPS_CERT = os.getenv("HTTPS_CERT", "").strip()
HTTPS_KEY = os.getenv("HTTPS_KEY", "").strip()
TLS_REFRESH_H = env_num("TLS_REFRESH_HOURS", 12.0)  # tự tải lại chứng chỉ (hữu ích khi cert gia hạn)
TLS_DIR = os.path.join(BASE, ".tls")
QFILE = os.path.join(BASE, os.getenv("QUESTION_FILE", "").strip() or os.path.join(DATA_DIR, "question.json"))
if not os.path.isfile(QFILE):  # .env cũ còn QUESTION_FILE=./question.json
    print(f"[!] Không thấy {QFILE}, dùng question.json trong backend/data")
    QFILE = os.path.join(DATA_DIR, "question.json")
ORIGINS_RAW = os.getenv("ALLOWED_ORIGINS", "*").strip()
ORIGINS = "*" if ORIGINS_RAW in ("", "*") else [o.strip().rstrip("/") for o in ORIGINS_RAW.split(",") if o.strip()]
ALLOWED_HOSTS = [h.strip().lower() for h in os.getenv("ALLOWED_HOSTS", "*").split(",") if h.strip()]
ALLOW_ANY_HOST = not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS
TUNNEL_ENABLED = env_bool("TUNNEL", False)
TUNNEL_HOST = os.getenv("TUNNEL_HOST", "").strip()
TUNNEL_TOKEN = os.getenv("TUNNEL_TOKEN", "").strip()
def load_version():
    """Đọc version.json: chỉ client cùng "version" mới được kết nối."""
    path = os.path.join(FRONTEND_DIR, os.getenv("VERSION_FILE", "version.json"))
    try:
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        return str(d.get("versionName", "")).strip() or "v?", int(d.get("version", 0))
    except Exception as e:
        print("[!] Không đọc được version.json:", e)
        return "v0", 0


VERSION_NAME, VERSION = load_version()
READ_S, PLAY_S, RESULT_S = env_num("READ_SECONDS", 10), env_num("PLAY_SECONDS", 170), env_num("RESULT_SECONDS", 12)
HP, DOWN_S = env_num("HP", 3), env_num("DOWN_SECONDS", 5.0)
PTS_OK, PTS_BAD = env_num("POINTS_CORRECT", 100), env_num("POINTS_WRONG", -50)
PTS_KILL = env_num("POINTS_KILL", 20)  # điểm đội khi hạ một đối thủ
MAXLV = 5
REJOIN_S = env_num("REJOIN_SECONDS", 90)  # giữ chỗ cho người chơi mất kết nối giữa trận (giây); 0 = tắt
AFK_S = env_num("AFK_SECONDS", 60)  # đứng yên, không bấm gì quá chừng này giây giữa round thì bot chơi thay tạm thời (bấm lại là lấy lại quyền); 0 = tắt
MAX_SPECS = env_num("MAX_SPECTATORS", 30)
TEAM_MAX = 7     # số người tối đa mỗi đội khi tự tạo phòng (1v1 .. 7v7)
QUEUE_SIZE = 5   # ghép trận tự động luôn là 5v5, người chơi không chọn được cỡ khác
ROAM_SPEED = env_num("ROAM_SPEED", 220)  # khán giả "đi dạo" giữa trận (nhân vật thầy Hakuma): tốc độ đi (px/giây); 0 = tắt chế độ này
ZOMBIE_N = max(0, env_num("ZOMBIE_COUNT", 16))  # map ban đêm: số zombie rải trên bản đồ (chia đều hai nửa đối xứng)
AUTO_START_S = env_num("AUTO_START_SECONDS", 5)  # đếm ngược trước khi tự bắt đầu khi phòng đủ đội (giây)
AUTO_AFTER_S = env_num("AUTO_START_AFTER_SECONDS", 20)  # sau khi hết một trận, chờ chừng này giây mới tự bắt đầu trận kế (để kịp xem kết quả)
HOST_KEEP_S = env_num("HOST_KEEP_SECONDS", 120)  # chủ phòng đóng trang ở phòng chờ: giữ ghế chủ phòng chừng này giây để vào lại; 0 = tắt
MM_WAIT_S = env_num("MATCH_FILL_SECONDS", 60)  # ghép trận tự động: chờ quá chừng này giây thì lấp chỗ thiếu bằng bot; 0 = tắt


T = 32; TW, TH = 80, 56; W, H = TW * T, TH * T     # bản đồ 80x56 ô


PR = 14; HZ = 20; DT = 1.0 / HZ
SPEED, CARRY_K, RIVER_K = 200.0, 0.7, 0.75
# Nhân vật động vật: (tên, máu cộng thêm, hệ số tốc độ, hệ số tốc độ khi lội sông).
# PHẢI khớp bảng CH trong flag.html (client dùng để tự dự đoán di chuyển).
CHARS = [
    ("Cáo Lanh Lẹ", 0, 1.10, 0.75),
    ("Gấu Thép", 2, 0.92, 0.75),
    ("Thỏ Nhảy", 0, 1.04, 0.90),
    ("Cú Thông Thái", 1, 1.00, 0.85),
    ("Voi Khổng Lồ", 1, 0.96, 0.75),
    ("Cánh Cụt Băng", 0, 1.00, 0.90),
    ("Mèo Ninja", 0, 1.06, 0.75),
    ("Hổ Dũng Mãnh", 1, 1.02, 0.75),
    ("Ếch Phép Thuật", 0, 1.00, 1.00),
    ("Đại Bàng Thiện Xạ", 0, 1.03, 0.85),
]
NCH = len(CHARS)
# ---------- Nộ & tuyệt chiêu (mỗi nhân vật 1 chiêu, bấm R / nút 🔥 khi đầy nộ) ----------
# 0 Cáo Bão Cáo Lửa | 1 Gấu Nổi Giận | 2 Thỏ Ba Cú Nhảy | 3 Cú Soi Sáng | 4 Voi Giậm Đất
# 5 Cánh Cụt Bão Tuyết | 6 Mèo Ảnh Sát | 7 Hổ Gầm | 8 Ếch Lưỡi Thần | 9 Đại Bàng Xuyên Tâm
RAGE_MAX = 100.0
SHIELD_HP, SHIELD_REGEN = 5.0, 10.0   # khiên (dùng được với cả 3 vũ khí): 5 máu, hồi 1 máu mỗi 10 giây; mỗi đòn chặn trừ máu khiên bằng sát thương
RAGE_DEAL, RAGE_HURT, RAGE_KILL, RAGE_FLAG = 4.0, 6.0, 25.0, 10.0   # nộ nhận khi: gây 1 máu / mất 1 máu / hạ người / cắm-cướp cờ
ULT_ATK = {1, 4, 6, 7, 8, 9}        # chiêu tấn công: không dùng khi đang vác cờ (Cáo, Thỏ, Cú, Cánh Cụt thì được)
HOP_D, HOP_T = 150.0, 0.2           # Thỏ: quãng / thời gian mỗi cú nhảy
SHOCK_R, SNOW_R, ROAR_R = 130.0, 140.0, 180.0
FROG_L, EAGLE_L, EAGLE_DMG, EAGLE_CH = 320.0, 700.0, 3, 0.6
LASER_RANGE = 480.0                      # tầm ngắm/bắn của thần giữ cờ
GUARD_R, GUARD_SP = 22, 200.0            # bán kính, tốc độ thần giữ cờ (chậm hơn người chơi 200)
BSPEED, COOL = 600.0, 0.32
# Tầm bong bóng hiệu dụng lên thần giữ cờ = đạn bay + điểm xuất phát (PR+3) + bán kính trúng (GUARD_R+3)
# -> chọn BLIFE sao cho tầm đó đúng bằng LASER_RANGE: người chơi không thể bắn trúng thần từ ngoài tầm laze.
BLIFE = (LASER_RANGE - (14 + 3) - (GUARD_R + 3)) / BSPEED
SWORD_R, SWORD_COOL, SWORD_T = 58.0, 0.55, 0.25  # tầm / hồi chiêu / thời gian vung kiếm
SWORD_DMG = 2                  # kiếm: 2 sát thương / nhát (súng bóng nước: 1 / viên)
SHIELD_ARC, SHIELD_K = 1.15, 0.6  # khiên đỡ được trong ±1.15 rad (~66°) phía trước; đi chậm còn 60% khi giơ khiên
PLANT_S, STEAL_S, SEE_R = 2.0, 2.5, 170.0
UNPLANT_S = env_num("UNPLANT_SECONDS", 2.0)   # giữ F cạnh cờ nhà đã cắm chừng này giây thì nhổ được cờ lên
UNPLANT_MAX = env_num("UNPLANT_MAX", 2)       # số lần nhổ cờ tối đa của mỗi đội trong một round
UNPLANT_R = 70.0                              # phải đứng trong bán kính này quanh cờ để bắt đầu / tiếp tục nhổ
# ---------- tim hồi máu trên bản đồ, súng tên lửa, nâng cấp theo đội ----------
HEART_SPOTS_T = [(14, 30), (30, 50), (34, 12), (66, 26), (50, 6), (46, 44)]   # 6 tim (3 cặp đối xứng tâm)
HEART_RESPAWN = env_num("HEART_RESPAWN", 20.0)         # giây hồi lại sau khi có người nhặt
RK_SPOTS_T = [(7, 7), (73, 49), (7, 38), (73, 18)]      # 4 cây súng tên lửa rải 4 góc bản đồ (đối xứng tâm)
RK_RESPAWN = env_num("ROCKET_RESPAWN", 45.0)           # giây cây súng hiện lại sau khi bị nhặt
RK_AMMO, RK_SPEED, RK_TURN, RK_LIFE = 10, 340.0, 3.4, 3.2   # số đạn / tốc độ / tốc độ bẻ lái (rad/s) / thời gian bay
BOT_RK_FETCH = 1100.0                                    # bot hết đạn thì đi nhặt cây súng tên lửa nằm trong tầm này
RK_SEEK, RK_DMG, RK_SPLASH, RK_COOL = 460.0, 3, 62.0, 0.8   # tầm tìm mục tiêu / sát thương / bán kính nổ / hồi chiêu
UP_MAX = min(3, env_num("UPGRADE_MAX", 3))                     # số lần nâng cấp tối đa (mỗi round đội trả lời đúng +1)
GUN_DMG = [1, 2, 2, 3]                                 # sát thương súng bong bóng theo cấp nâng cấp của đội
SWORD_DMG_UP = [2, 3, 3, 4]                            # sát thương kiếm theo cấp nâng cấp
SHIELD_ARC_UP = 0.12                                   # khiên rộng thêm mỗi cấp (rad)
SWORD_LOCK_R = env_num("SWORD_LOCK_R", 130.0)          # kiếm aimlock: địch (mép) trong bán kính này thì chém sẽ tự khoá hướng và lao vào
SWORD_DASH_T = 0.15                                    # thời gian lao vào địch trước khi chém (3 tick)
