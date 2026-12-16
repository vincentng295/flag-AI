# -*- coding: utf-8 -*-
"""Khởi động máy chủ."""
import os, threading
from .config import HOST, HZ, ORIGINS, PORT, TH, TUNNEL_ENABLED, TW, VERSION, VERSION_NAME
from .state import app, sio
from .questions import load_questions
from .events import social
from .game import match
from . import matchmaking
from .net import https
from .net import tunnel


_boot = {"master": False, "worker": False}
def startup_worker():
    """Việc cần làm trong tiến trình chạy game (nơi giữ ROOMS/trận đấu): nạp câu hỏi, in địa chỉ, mở HTTPS trực tiếp."""
    if _boot["worker"]:
        return
    _boot["worker"] = True
    load_questions()
    sio.start_background_task(match.janitor)
    sio.start_background_task(matchmaking.mm_loop)
    sio.start_background_task(social.online_loop)
    sio.start_background_task(matchmaking.auto_loop)
    print(f"[*] Phiên bản game: {VERSION_NAME} (version {VERSION}) - chỉ client cùng version được kết nối")
    print(f"[*] Bản đồ {TW}x{TH} ô, {HZ} lần/giây. CORS: {ORIGINS if ORIGINS == '*' else ', '.join(ORIGINS)}")
    print(f"[*] Mở http://{'127.0.0.1' if HOST in ('0.0.0.0', '::') else HOST}:{PORT}/")
    if HOST in ("0.0.0.0", "::") and https.lan_ip():
        print(f"[*] Máy khác cùng Wi-Fi/LAN mở: http://{https.lan_ip()}:{PORT}/")
    elif HOST not in ("0.0.0.0", "::"):
        print("[*] (Muốn máy khác trong LAN vào được: đặt HOST=0.0.0.0 trong .env)")
    https.start_https()


def startup_master():
    """Chỉ chạy một lần (tiến trình cha của Gunicorn, hoặc tiến trình chính khi chạy python main.py): bật Cloudflare Tunnel."""
    if _boot["master"]:
        return
    _boot["master"] = True
    if TUNNEL_ENABLED:
        threading.Thread(target=tunnel.start_tunnel_and_watchdog, daemon=True).start()
    else:
        print("[*] TUNNEL=false - không chạy cloudflared, chỉ phục vụ nội bộ.")


def run_dev():
    """Chạy bằng máy chủ phát triển của Werkzeug (python main.py). Dùng khi không có Gunicorn (vd. Windows)."""
    startup_worker()
    startup_master()
    try:
        sio.run(app, host=HOST, port=PORT, debug=False, allow_unsafe_werkzeug=True, request_handler=https.NoDelayHandler)
    except KeyboardInterrupt:
        print("\n[*] Đang thoát...")
        tunnel.stop_tunnel(); os._exit(0)
    finally:
        tunnel.stop_tunnel()
