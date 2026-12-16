# -*- coding: utf-8 -*-
"""HTTPS trực tiếp."""
import os, socket, ssl, threading, time, urllib.request
from werkzeug.serving import WSGIRequestHandler
from ..config import BASE, HTTPS_CERT, HTTPS_KEY, TLS_DIR, TLS_HOST, TLS_PORT, TLS_REFRESH_H
from ..state import app


class NoDelayHandler(WSGIRequestHandler):
    def setup(self):
        super().setup()
        try:
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass


def lan_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sk:
            sk.connect(("10.255.255.255", 1))
            return sk.getsockname()[0]
    except Exception:
        return None


# ---------- HTTPS trực tiếp ----------
def _parse_src(v):
    """'url;<link>' | 'file;<đường dẫn>' | 'none'/trống -> (loại, giá trị) hoặc None."""
    v = (v or "").strip()
    if not v or v.lower() == "none":
        return None
    kind, _, val = v.partition(";")
    kind, val = kind.strip().lower(), val.strip()
    if kind in ("url", "file") and val:
        return kind, val
    print(f"[!] Giá trị '{v}' không hợp lệ. Dùng: url;<link> | file;<đường dẫn> | none")
    return None


def _sibling_key(cert_src):
    """HTTPS_KEY trống + HTTPS_CERT kết thúc bằng fullchain.pem -> lấy privkey.pem cùng thư mục."""
    kind, val = cert_src
    if val.lower().endswith("fullchain.pem"):
        return kind, val[:-len("fullchain.pem")] + "privkey.pem"
    return None


def _fetch_pem(src):
    kind, val = src
    if kind == "file":
        path = val if os.path.isabs(val) else os.path.join(BASE, val)
        with open(path, "rb") as f:
            return f.read()
    req = urllib.request.Request(val, headers={"User-Agent": "flag-server"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def _write_bin(path, data, mode):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(fd, "wb") as f:
        f.write(data)


def _sync_tls(ctx, cert_src, key_src, first=False):
    """Tải/đọc cert + key, kiểm tra hợp lệ rồi nạp vào ctx. Trả True nếu có thay đổi."""
    cb, kb = _fetch_pem(cert_src), _fetch_pem(key_src)
    os.makedirs(TLS_DIR, exist_ok=True)
    cp, kp = os.path.join(TLS_DIR, "fullchain.pem"), os.path.join(TLS_DIR, "privkey.pem")
    try:
        with open(cp, "rb") as f1, open(kp, "rb") as f2:
            old = (f1.read(), f2.read())
    except OSError:
        old = None
    if not first and old == (cb, kb):
        return False
    cn, kn = cp + ".new", kp + ".new"
    _write_bin(cn, cb, 0o644); _write_bin(kn, kb, 0o600)
    try:
        ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(cn, kn)  # cert/key sai hoặc không khớp -> lỗi tại đây
    except Exception:
        for p in (cn, kn):
            try: os.remove(p)
            except OSError: pass
        raise
    os.replace(cn, cp); os.replace(kn, kp)
    ctx.load_cert_chain(cp, kp)
    return True


def _tls_refresher(ctx, cert_src, key_src):
    while True:
        time.sleep(max(0.1, TLS_REFRESH_H) * 3600)
        try:
            if _sync_tls(ctx, cert_src, key_src):
                print("[*] Đã nạp lại chứng chỉ HTTPS mới.")
        except Exception as e:
            print(f"[!] Không làm mới được chứng chỉ HTTPS (giữ cert cũ): {e}")


def start_https():
    cert_src = _parse_src(HTTPS_CERT)
    if not cert_src:
        print("[*] HTTPS_CERT trống/none - không bật HTTPS trực tiếp.")
        return
    key_src = _parse_src(HTTPS_KEY) or _sibling_key(cert_src)
    if not key_src:
        print("[!] Thiếu HTTPS_KEY (và HTTPS_CERT không kết thúc bằng fullchain.pem để tự suy ra privkey.pem) - không bật HTTPS.")
        return
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    try:
        _sync_tls(ctx, cert_src, key_src, first=True)
    except Exception as e:
        print(f"[!] Không nạp được chứng chỉ HTTPS: {e}")
        return
    from werkzeug.serving import make_server
    try:
        srv = make_server(TLS_HOST, TLS_PORT, app, threaded=True, ssl_context=ctx, request_handler=NoDelayHandler)
    except OSError as e:
        print(f"[!] Không mở được HTTPS tại {TLS_HOST}:{TLS_PORT}: {e} (cổng < 1024 trên Linux/macOS cần quyền root, hoặc cổng đang bị chiếm)")
        return
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    if cert_src[0] == "url" or key_src[0] == "url" or TLS_REFRESH_H > 0:
        threading.Thread(target=_tls_refresher, args=(ctx, cert_src, key_src), daemon=True).start()
    print(f"[*] HTTPS đang chạy tại {TLS_HOST}:{TLS_PORT} (chỉ truy cập được bằng đúng tên miền của chứng chỉ, không phải IP).")
