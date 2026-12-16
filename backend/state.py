# -*- coding: utf-8 -*-
"""Đối tượng Flask / Socket.IO và trạng thái dùng chung trong RAM."""
import threading
from flask import Flask
from flask_socketio import SocketIO
from .config import ALLOWED_HOSTS, ALLOW_ANY_HOST, ORIGINS


app = Flask(__name__)
sio = SocketIO(app, async_mode="threading", cors_allowed_origins=ORIGINS)
LOCK = threading.RLock()
ROOMS, SID_ROOM = {}, {}
TOK = {}  # sid -> token trình duyệt (để nhận ra học sinh khi vào lại)
def _strip_port(h):
    h = h.strip().lower()
    return h.rsplit(":", 1)[0] if h.count(":") == 1 else h


def host_allowed(host):
    if ALLOW_ANY_HOST:
        return True
    h = _strip_port(host).rstrip(".")
    for pat in ALLOWED_HOSTS:
        pat = _strip_port(pat).rstrip(".")
        if pat == h or (pat.startswith("*.") and h.endswith(pat[1:]) and len(h) > len(pat) - 1):
            return True
    return False


class HostGuard:
    def __init__(self, wsgi):
        self.wsgi = wsgi

    def __call__(self, environ, start_response):
        if not host_allowed(environ.get("HTTP_HOST", "")):
            body = b"Host not allowed"
            start_response("421 Misdirected Request", [("Content-Type", "text/plain"), ("Content-Length", str(len(body)))])
            return [body]
        return self.wsgi(environ, start_response)


if not ALLOW_ANY_HOST:
    app.wsgi_app = HostGuard(app.wsgi_app)
