# -*- coding: utf-8 -*-
"""Phục vụ file frontend."""
import os
from flask import abort, send_from_directory
from .config import FRONTEND_DIR
from .state import app


# ---------- phục vụ web ----------
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "flag.html")


@app.route("/<path:f>")
def static_files(f):
    if f in ("socket_io_min.js", "flag.html", "manifest.json", "version.json", "favicon.ico", "favicon-32.png", "icon-192.png", "icon-512.png"):   # question.json cố tình KHÔNG được trả ra
        return send_from_directory(FRONTEND_DIR, f)
    if f.startswith("img/") and f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg")):   # ảnh giao diện (nền sảnh...) nằm trong thư mục img/
        return send_from_directory(os.path.join(FRONTEND_DIR, "img"), f[4:], max_age=86400)
    abort(404)
