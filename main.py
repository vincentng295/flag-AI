#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cướp Cờ Đáp Án AI - máy chủ game chiến thuật 1v1 .. 7v7 (Flask + Flask-SocketIO).

- Server là trọng tài: di chuyển, đạn, hạ gục, cờ, cắm cờ, chấm điểm đều do server quyết định.
- Bản đồ rộng kiểu MOBA: căn cứ 2 góc, 3 đường, sông chéo (đi chậm), rừng và bụi cỏ (núp, địch không thấy).
- Mỗi round 3 phút (10s đọc đề + 170s tranh cờ). Hết giờ mới chấm: cờ nằm ở căn cứ đội nào
  thì đội đó +100 nếu đúng, -50 nếu sai. Trong lúc chơi KHÔNG ai biết cờ nào đúng.
- Chủ phòng có thể tạm dừng cả trận. Có Cloudflare Tunnel (cloudflared) giống snake-AI.
- backend/data/question.json KHÔNG được phục vụ ra web để học sinh không xem được đáp án.

Cấu hình: copy .env.example thành .env (cạnh file này). Mã nguồn: backend/ (máy chủ), frontend/ (giao diện). Chạy: python gunicorn.py (Gunicorn, khuyên dùng) hoặc python main.py (máy chủ dev)
"""
from backend.config import HOST, PORT
from backend.state import app, sio
from backend.server import startup_master, startup_worker, run_dev
from backend.net.tunnel import stop_tunnel
from backend import web  # noqa: F401  (đăng ký route)
from backend.events import lobby, host, social, ingame  # noqa: F401  (đăng ký sự kiện)
from backend import matchmaking  # noqa: F401

if __name__ == "__main__":
    run_dev()
