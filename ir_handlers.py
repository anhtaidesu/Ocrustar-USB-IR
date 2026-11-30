"""
ir_handlers.py — Tầng Controller của web remote IR.

Lớp Handler nhận mọi request HTTP: trả trang/file tĩnh ở do_GET và
xử lý toàn bộ endpoint /api/... ở do_POST, gọi xuống tầng Model
(ir_model) và lấy khung trang từ tầng View (ir_views).
"""

import json
import queue
import secrets
import threading
import time
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

import ir_model
from ir_model import *  # noqa: F401,F403 — hằng & hàm của tầng Model
from ir_model import _clean_cluster, _clean_step
from ir_views import (LOGIN_PAGE, MANIFEST_JSON, PAGE, SW_JS, make_icon,
                      read_static)


def _build_schedule(p, data):
    """
    Dựng + kiểm tra một hẹn giờ từ dữ liệu gửi lên (dùng chung cho tạo
    mới và chỉnh sửa). Trả về (sch, None) nếu hợp lệ, (None, thông báo
    lỗi) nếu không. sch chưa có id — nơi gọi tự gán/giữ id.
    """
    kind = p.get("kind")
    t = p.get("time") or ""
    try:
        due = datetime.strptime(t, "%H:%M")
        time_ok = True
    except (ValueError, TypeError):
        time_ok = False
        due = None
    target_ok = True
    sch = {"kind": kind, "time": t, "enabled": True,
           "last_run": None, "last_ok": None}
    if kind == "button":
        sch["remote"] = p.get("remote") or ""
        sch["button"] = p.get("button") or ""
        target_ok = bool(lookup_button(data, sch["remote"], sch["button"]))
    elif kind == "macro":
        sch["macro"] = p.get("macro") or ""
        target_ok = bool(find_macro(data, sch["macro"]))
    else:
        target_ok = False
    repeat = p.get("repeat") or "once"
    date_err = None
    if repeat == "daily":
        sch["days"] = [0, 1, 2, 3, 4, 5, 6]
        sch["once_date"] = None
    elif repeat == "custom":
        days = p.get("days")
        sch["days"] = sorted({d for d in days if isinstance(d, int)
                              and not isinstance(d, bool)
                              and 0 <= d <= 6}) \
            if isinstance(days, list) else []
        sch["once_date"] = None
    else:
        repeat = "once"
        sch["days"] = []
        sch["once_date"] = None
        if time_ok:
            date_str = p.get("date") or ""
            if date_str:
                # Người dùng chọn ngày cụ thể: không cho quá khứ
                try:
                    d = datetime.strptime(date_str, "%Y-%m-%d").date()
                except (ValueError, TypeError):
                    date_err = "Ngày hẹn không hợp lệ."
                else:
                    fire_dt = datetime(d.year, d.month, d.day,
                                       due.hour, due.minute)
                    if fire_dt <= datetime.now():
                        date_err = ("Không đặt lịch vào quá khứ "
                                    "được — hãy chọn ngày giờ "
                                    "trong tương lai.")
                    else:
                        sch["once_date"] = d.isoformat()
            else:
                now = datetime.now()
                fire_day = now.date()
                if (due.hour, due.minute) <= (now.hour, now.minute):
                    fire_day = fire_day + timedelta(days=1)
                sch["once_date"] = fire_day.isoformat()
    if not time_ok:
        return None, "Giờ hẹn không hợp lệ."
    if date_err:
        return None, date_err
    if not target_ok:
        return None, "Nút/macro đã chọn không còn tồn tại."
    if repeat == "custom" and not sch["days"]:
        return None, "Chọn ít nhất một thứ trong tuần."
    return sch, None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # giữ terminal gọn

    def _json(self, obj, code=200, cookie=None):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _raw(self, body, content_type, cache=False):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        if cache:
            self.send_header("Cache-Control", "public, max-age=86400")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _access_token(self):
        try:
            return load_data().get("settings", {}).get("token") or ""
        except Exception:
            return ""

    def _cookies(self):
        out = {}
        for part in (self.headers.get("Cookie") or "").split(";"):
            part = part.strip()
            if "=" in part:
                k, v = part.split("=", 1)
                out[k.strip()] = v.strip()
        return out

    def _authorized(self):
        """True nếu chưa bật bảo vệ nào, hoặc đã đăng nhập đúng:
        cookie phiên (mật khẩu) còn hạn, hoặc cookie token đúng."""
        pw = get_pw_hash()
        token = self._access_token()
        if not pw and not token:
            return True
        cookies = self._cookies()
        if pw and session_value_valid(cookies.get("ir_session", ""), pw):
            return True
        if token and cookies.get("ir_token") and \
                secrets.compare_digest(cookies["ir_token"], token):
            return True
        return False

    def _serve_login(self, err="", code=200):
        body = LOGIN_PAGE.replace("__ERR__", err).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_login(self):
        """POST /login — form đăng nhập bằng mật khẩu."""
        ip = self.client_address[0]
        stored = get_pw_hash()
        if not stored:
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        left = login_locked_seconds(ip)
        if left > 0:
            self._serve_login(
                f"Đã nhập sai quá nhiều lần. Thử lại sau {left} giây.", 429)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 4096:
                raise ValueError("too large")
            form = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        except ValueError:
            self._serve_login("Dữ liệu gửi lên không hợp lệ.", 400)
            return
        password = (form.get("pw") or [""])[0]
        if password and pw_verify(password, stored):
            login_succeeded(ip)
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header(
                "Set-Cookie",
                f"ir_session={make_session_value(stored)}; Path=/; "
                f"Max-Age={SESSION_DAYS * 86400}; HttpOnly; SameSite=Lax")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        login_failed(ip)
        time.sleep(0.4)  # làm chậm việc dò mật khẩu
        self._serve_login("Sai mật khẩu, thử lại nhé.", 401)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/":
            token = self._access_token()
            if token:
                t = (parse_qs(parsed.query).get("t") or [""])[0]
                if t and secrets.compare_digest(t, token):
                    # Mở bằng link có token: lưu cookie rồi vào thẳng trang chính
                    self.send_response(302)
                    self.send_header("Location", "/")
                    self.send_header(
                        "Set-Cookie",
                        f"ir_token={token}; Path=/; Max-Age=31536000; "
                        "SameSite=Lax")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
            if not self._authorized():
                self._serve_login()
                return
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/logout":
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", "ir_session=; Path=/; Max-Age=0")
            self.send_header("Set-Cookie", "ir_token=; Path=/; Max-Age=0")
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif path in ("/style.css", "/app.js", "/sakuga.js"):
            try:
                body_s = read_static(path[1:])
            except OSError:
                self._json({"ok": False, "msg": "Không tìm thấy"}, 404)
                return
            self._raw(body_s, "text/css; charset=utf-8"
                      if path.endswith(".css")
                      else "text/javascript; charset=utf-8")
        elif path == "/manifest.webmanifest":
            # Manifest và icon không chứa dữ liệu gì nhạy cảm — cho
            # phép tải không cần đăng nhập để điện thoại ghim app được
            # kể cả khi đang bật token bảo vệ.
            self._raw(MANIFEST_JSON.encode("utf-8"),
                      "application/manifest+json; charset=utf-8")
        elif path == "/sw.js":
            self._raw(SW_JS.encode("utf-8"),
                      "text/javascript; charset=utf-8")
        elif path == "/nihilux.webp":
            # Ảnh anime Nihilux ở trang đăng nhập — công khai như icon.
            try:
                body_b = read_static("nihilux.webp")
            except OSError:
                self._json({"ok": False, "msg": "Không tìm thấy"}, 404)
                return
            self._raw(body_b, "image/webp", cache=True)
        elif path in ("/mascot-idle.mp4", "/mascot-happy.mp4",
                      "/mascot-sad.mp4"):
            # Clip mascot 3D — công khai như ảnh bìa.
            try:
                body_b = read_static(path[1:])
            except OSError:
                self._json({"ok": False, "msg": "Không tìm thấy"}, 404)
                return
            self._raw(body_b, "video/mp4", cache=True)
        elif path in ("/icon-180.png", "/icon-192.png", "/icon-512.png"):
            size = int(path.split("-")[1].split(".")[0])
            self._raw(make_icon(size), "image/png", cache=True)
        elif path == "/api/state":
            if not self._authorized():
                self._json({"ok": False, "msg": "Chưa đăng nhập."}, 401)
                return
            st = load_data()
            # Không bao giờ gửi bản băm mật khẩu ra ngoài — chỉ báo đã đặt hay chưa
            settings = {k: v for k, v in st.get("settings", {}).items()
                        if k != "pw"}
            settings["pw_set"] = bool(get_pw_hash())
            st["settings"] = settings
            st["app"] = {"version": APP_VERSION, "build": APP_BUILD,
                         "author": APP_AUTHOR}
            self._json(st)
        elif path == "/api/usb_status":
            if not self._authorized():
                self._json({"ok": False, "msg": "Chưa đăng nhập."}, 401)
                return
            self._json(check_usb())
        elif path == "/api/events":
            # Server-Sent Events: đẩy thông báo ngay khi hẹn giờ chạy.
            if not self._authorized():
                self._json({"ok": False, "msg": "Chưa đăng nhập."}, 401)
                return
            q = subscribe_events()
            try:
                self.send_response(200)
                self.send_header("Content-Type",
                                 "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()
                self.wfile.write(b": connected\n\n")
                self.wfile.flush()
                while True:
                    try:
                        evt = q.get(timeout=15)
                        payload = "id: {}\ndata: {}\n\n".format(
                            evt["id"],
                            json.dumps(evt, ensure_ascii=False))
                        self.wfile.write(payload.encode("utf-8"))
                        self.wfile.flush()
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            finally:
                unsubscribe_events(q)
        else:
            self._json({"ok": False, "msg": "Không tìm thấy"}, 404)

    def do_POST(self):
        if self.path == "/login":
            self._handle_login()
            return
        if not self._authorized():
            self._json({"ok": False,
                        "msg": "Chưa đăng nhập — hãy đăng nhập lại."}, 401)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 65536:
                raise ValueError("too large")
            p = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(p, dict):
                raise ValueError("not an object")
        except ValueError:
            self._json({"ok": False, "msg": "Dữ liệu gửi lên không hợp lệ"}, 400)
            return

        data = load_data()

        if self.path == "/api/create_home":
            name = (p.get("name") or "").strip()
            if not name:
                self._json({"ok": False, "msg": "Tên nhà trống."})
            elif len(name) > NAME_MAX:
                self._json({"ok": False,
                            "msg": f"Tên quá dài (tối đa {NAME_MAX} ký tự)."})
            elif name in data["homes"]:
                self._json({"ok": False, "msg": f"Đã có nhà tên '{name}' rồi."})
            else:
                data["homes"].append(name)
                save_data(data)
                self._json({"ok": True, "msg": f"Đã thêm nhà '{name}'."})

        elif self.path == "/api/delete_home":
            name = p.get("name") or ""
            if name not in data["homes"]:
                self._json({"ok": False, "msg": "Không tìm thấy nhà này."})
            else:
                data["homes"] = [h for h in data["homes"] if h != name]
                for r in data["remotes"]:
                    if r.get("home") == name:
                        r["home"] = None
                save_data(data)
                self._json({"ok": True,
                            "msg": "Đã xóa nhà. Các remote trong nhà thành 'Chưa phân nhóm'."})

        elif self.path == "/api/set_home":
            rm = find_remote(data, p.get("remote") or "")
            home = p.get("home") or None
            if not rm:
                self._json({"ok": False, "msg": "Không tìm thấy remote."})
            elif home is not None and home not in data["homes"]:
                self._json({"ok": False, "msg": "Không tìm thấy nhà này."})
            elif home is not None and rm.get("home") not in (None, home):
                # Một remote chỉ thuộc một nhà: đang ở nhà khác thì không
                # được thêm thẳng sang nhà mới, phải bỏ ra khỏi nhà cũ trước.
                self._json({"ok": False,
                            "msg": f"'{rm['name']}' đang thuộc nhà '{rm['home']}' — "
                                   "bỏ ra khỏi nhà đó trước mới thêm vào nhà khác được."})
            else:
                rm["home"] = home
                save_data(data)
                self._json({"ok": True,
                            "msg": "Đã gán vào " + (home or "Chưa phân nhóm") + "."})

        elif self.path == "/api/create_remote":
            name = (p.get("name") or "").strip()
            home = p.get("home") or None
            if home is not None and home not in data["homes"]:
                home = None
            if not name:
                self._json({"ok": False, "msg": "Tên remote trống."})
            elif len(name) > NAME_MAX:
                self._json({"ok": False,
                            "msg": f"Tên quá dài (tối đa {NAME_MAX} ký tự)."})
            elif find_remote(data, name):
                self._json({"ok": False, "msg": f"Đã có remote tên '{name}' rồi."})
            else:
                data["remotes"].append({"name": name, "home": home,
                                        "buttons": []})
                save_data(data)
                self._json({"ok": True, "msg": f"Đã tạo remote '{name}'."})

        elif self.path == "/api/rename_remote":
            rm = find_remote(data, p.get("name") or "")
            new = (p.get("new_name") or "").strip()
            if not rm:
                self._json({"ok": False, "msg": "Không tìm thấy remote."})
            elif not new:
                self._json({"ok": False, "msg": "Tên mới trống."})
            elif len(new) > NAME_MAX:
                self._json({"ok": False,
                            "msg": f"Tên quá dài (tối đa {NAME_MAX} ký tự)."})
            elif find_remote(data, new):
                self._json({"ok": False, "msg": f"Đã có remote tên '{new}'."})
            else:
                rm["name"] = new
                save_data(data)
                self._json({"ok": True, "msg": "Đã đổi tên remote."})

        elif self.path == "/api/delete_remote":
            before = len(data["remotes"])
            data["remotes"] = [r for r in data["remotes"]
                               if r["name"] != p.get("name")]
            save_data(data)
            gone = len(data["remotes"]) != before
            self._json({"ok": gone,
                        "msg": "Đã xóa remote." if gone else "Không tìm thấy remote."})

        elif self.path == "/api/learn":
            rname = (p.get("remote") or "").strip()
            bname = (p.get("name") or "").strip()
            try:
                freq = int(p.get("freq") or 38000)
            except (TypeError, ValueError):
                freq = -1
            if not rname or not bname:
                self._json({"ok": False, "msg": "Thiếu tên remote hoặc tên nút."})
                return
            if len(rname) > NAME_MAX or len(bname) > NAME_MAX:
                self._json({"ok": False,
                            "msg": f"Tên quá dài (tối đa {NAME_MAX} ký tự)."})
                return
            if not valid_freq(freq):
                self._json({"ok": False,
                            "msg": f"Tần số không hợp lệ — chọn từ "
                                   f"{FREQ_MIN} đến {FREQ_MAX} Hz."})
                return
            ok, result = driver_learn()
            if not ok:
                self._json({"ok": False, "msg": result})
                return
            rm = find_remote(data, rname)
            if rm is None:
                rm = {"name": rname, "home": None, "buttons": []}
                data["remotes"].append(rm)
            old = find_button(rm, bname)
            if old:
                old["timings"] = result
                old["freq"] = freq
                note = "đã ghi đè lệnh cũ"
            else:
                rm["buttons"].append({"name": bname, "freq": freq,
                                      "timings": result})
                note = "đã thêm vào cuối remote"
            save_data(data)
            count = len(result.split(","))
            self._json({"ok": True,
                        "msg": f"Đã học nút '{bname}' ({count} giá trị timing), {note}. "
                               "Chuyển sang chế độ dùng để bấm thử."})

        elif self.path == "/api/send":
            rm = find_remote(data, p.get("remote") or "")
            b = find_button(rm, p.get("name") or "") if rm else None
            if not b:
                self._json({"ok": False, "msg": "Không tìm thấy nút này."})
                return
            ok, msg = driver_send(b["timings"], b.get("freq", 38000))
            self._json({"ok": ok, "msg": msg})

        elif self.path == "/api/rename_button":
            rm = find_remote(data, p.get("remote") or "")
            b = find_button(rm, p.get("name") or "") if rm else None
            new = (p.get("new_name") or "").strip()
            if not b:
                self._json({"ok": False, "msg": "Không tìm thấy nút."})
            elif not new:
                self._json({"ok": False, "msg": "Tên mới trống."})
            elif len(new) > NAME_MAX:
                self._json({"ok": False,
                            "msg": f"Tên quá dài (tối đa {NAME_MAX} ký tự)."})
            elif find_button(rm, new):
                self._json({"ok": False, "msg": f"Remote này đã có nút tên '{new}'."})
            else:
                b["name"] = new
                save_data(data)
                self._json({"ok": True, "msg": "Đã đổi tên nút."})

        elif self.path == "/api/delete_button":
            rm = find_remote(data, p.get("remote") or "")
            if not rm:
                self._json({"ok": False, "msg": "Không tìm thấy remote."})
                return
            before = len(rm["buttons"])
            rm["buttons"] = [b for b in rm["buttons"]
                             if b["name"] != p.get("name")]
            save_data(data)
            gone = len(rm["buttons"]) != before
            self._json({"ok": gone,
                        "msg": "Đã xóa nút." if gone else "Không tìm thấy nút."})

        elif self.path == "/api/move":
            rm = find_remote(data, p.get("remote") or "")
            if not rm:
                self._json({"ok": False, "msg": "Không tìm thấy remote."})
                return
            idx = next((i for i, b in enumerate(rm["buttons"])
                        if b["name"] == p.get("name")), None)
            try:
                direction = int(p.get("dir") or 0)
            except (TypeError, ValueError):
                direction = 0
            j = idx + direction if idx is not None else -1
            if idx is None or not (0 <= j < len(rm["buttons"])):
                self._json({"ok": False, "msg": "Không di chuyển được nữa."})
                return
            rm["buttons"][idx], rm["buttons"][j] = \
                rm["buttons"][j], rm["buttons"][idx]
            save_data(data)
            self._json({"ok": True, "msg": "Đã đổi vị trí."})

        elif self.path == "/api/set_layout":
            rm = find_remote(data, p.get("remote") or "")
            if not rm:
                self._json({"ok": False, "msg": "Không tìm thấy remote."})
                return
            if p.get("clear"):
                for b in rm["buttons"]:
                    b.pop("pos", None)
                    b.pop("w", None)
                    b.pop("h", None)
                    b.pop("shape", None)
                rm["clusters"] = []
                save_data(data)
                self._json({"ok": True,
                            "msg": "Đã xóa bố cục, nút trở về mặc định."})
                return
            positions = p.get("positions")
            if not isinstance(positions, list):
                self._json({"ok": False,
                            "msg": "Dữ liệu bố cục không hợp lệ."})
                return
            by_name = {}
            used = set()
            for item in positions:
                if not isinstance(item, dict):
                    continue
                nm = item.get("name")
                x, y = item.get("x"), item.get("y")
                if not isinstance(nm, str) or nm in by_name:
                    continue
                if not (isinstance(x, int) and not isinstance(x, bool)
                        and 0 <= x <= 3):
                    continue
                if not (isinstance(y, int) and not isinstance(y, bool)
                        and 0 <= y <= 99):
                    continue
                if (x, y) in used:
                    continue
                used.add((x, y))
                by_name[nm] = {"x": x, "y": y}
            extra = {}
            for item in positions:
                if not isinstance(item, dict):
                    continue
                nm = item.get("name")
                if not isinstance(nm, str) or nm not in by_name:
                    continue
                e = {}
                w, hh = item.get("w"), item.get("h")
                if (isinstance(w, int) and not isinstance(w, bool)
                        and 1 <= w <= 4 and isinstance(hh, int)
                        and not isinstance(hh, bool) and 1 <= hh <= 4
                        and (w, hh) != (1, 1)):
                    e["w"], e["h"] = w, hh
                if item.get("shape") in ("circle", "pill"):
                    e["shape"] = item["shape"]
                extra[nm] = e
            for b in rm["buttons"]:
                if b["name"] in by_name:
                    b["pos"] = by_name[b["name"]]
                    e = extra.get(b["name"], {})
                    for k in ("w", "h", "shape"):
                        if k in e:
                            b[k] = e[k]
                        else:
                            b.pop(k, None)
            if "clusters" in p:
                btn_names = {b["name"] for b in rm["buttons"]}
                cleaned, seen_c = [], set()
                if isinstance(p["clusters"], list):
                    for c in p["clusters"]:
                        cc = _clean_cluster(c, btn_names)
                        if cc and cc["id"] not in seen_c:
                            seen_c.add(cc["id"])
                            cleaned.append(cc)
                rm["clusters"] = cleaned
            save_data(data)
            self._json({"ok": True, "msg": "Đã lưu bố cục nút."})

        elif self.path == "/api/set_port":
            try:
                port = int(p.get("port"))
            except (TypeError, ValueError):
                port = -1
            if not (1024 <= port <= 65535):
                self._json({"ok": False,
                            "msg": "Cổng không hợp lệ — nhập số từ 1024 đến 65535."})
            elif port == ir_model.SERVER_PORT:
                self._json({"ok": True,
                            "msg": f"Đang dùng cổng {port} rồi, không cần đổi."})
            elif not port_is_free(port):
                self._json({"ok": False,
                            "msg": f"Cổng {port} đã bị ứng dụng khác chiếm — "
                                   "hãy chọn một cổng khác."})
            else:
                data["settings"]["port"] = port
                save_data(data)
                self._json({"ok": True, "restart": True,
                            "msg": f"Đã lưu cổng {port}. Tắt chương trình rồi chạy lại "
                                   f"để áp dụng — địa chỉ mới sẽ là cổng {port}."})

        elif self.path == "/api/set_token":
            action = p.get("action")
            if action == "enable":
                token = secrets.token_urlsafe(18)
                data["settings"]["token"] = token
                save_data(data)
                self._json({"ok": True, "token": token,
                            "msg": "Đã bật bảo vệ truy cập. Trên điện thoại, "
                                   "mở link có ?t=<token> một lần là vào được."},
                           cookie=f"ir_token={token}; Path=/; "
                                  "Max-Age=31536000; SameSite=Lax")
            elif action == "disable":
                data["settings"]["token"] = ""
                save_data(data)
                self._json({"ok": True, "msg": "Đã tắt bảo vệ truy cập."})
            else:
                self._json({"ok": False, "msg": "Hành động không hợp lệ."})

        elif self.path == "/api/create_macro":
            name = (p.get("name") or "").strip()
            if not name:
                self._json({"ok": False, "msg": "Tên macro trống."})
            elif len(name) > NAME_MAX:
                self._json({"ok": False,
                            "msg": f"Tên quá dài (tối đa {NAME_MAX} ký tự)."})
            elif find_macro(data, name):
                self._json({"ok": False, "msg": f"Đã có macro tên '{name}' rồi."})
            elif len(data["macros"]) >= MACROS_MAX:
                self._json({"ok": False, "msg": "Đã đạt số macro tối đa."})
            else:
                data["macros"].append({"name": name, "steps": []})
                save_data(data)
                self._json({"ok": True, "msg": f"Đã tạo macro '{name}'."})

        elif self.path == "/api/delete_macro":
            name = p.get("name") or ""
            if not find_macro(data, name):
                self._json({"ok": False, "msg": "Không tìm thấy macro này."})
            else:
                data["macros"] = [m for m in data["macros"]
                                  if m["name"] != name]
                n_sch = len(data["schedules"])
                data["schedules"] = [
                    s for s in data["schedules"]
                    if not (s["kind"] == "macro" and s.get("macro") == name)]
                save_data(data)
                extra = (f" Đã xóa kèm {n_sch - len(data['schedules'])} "
                         "hẹn giờ trỏ vào macro này."
                         if len(data["schedules"]) < n_sch else "")
                self._json({"ok": True,
                            "msg": f"Đã xóa macro '{name}'.{extra}"})

        elif self.path == "/api/rename_macro":
            name = p.get("name") or ""
            new = (p.get("new_name") or "").strip()
            if not find_macro(data, name):
                self._json({"ok": False, "msg": "Không tìm thấy macro này."})
            elif not new or len(new) > NAME_MAX:
                self._json({"ok": False, "msg": "Tên mới không hợp lệ."})
            elif new != name and find_macro(data, new):
                self._json({"ok": False, "msg": f"Đã có macro tên '{new}' rồi."})
            else:
                find_macro(data, name)["name"] = new
                for s in data["schedules"]:
                    if s["kind"] == "macro" and s.get("macro") == name:
                        s["macro"] = new
                save_data(data)
                self._json({"ok": True, "msg": f"Đã đổi tên macro thành '{new}'."})

        elif self.path == "/api/macro_add_step":
            m = find_macro(data, p.get("macro") or "")
            step = _clean_step(p.get("step") or {})
            if not m:
                self._json({"ok": False, "msg": "Không tìm thấy macro này."})
            elif step is None:
                self._json({"ok": False,
                            "msg": "Bước không hợp lệ (nút không tồn tại "
                                   "hoặc thời gian chờ ngoài khoảng "
                                   f"{DELAY_MIN}–{DELAY_MAX} giây)."})
            elif step["type"] == "send" and not lookup_button(
                    data, step["remote"], step["button"]):
                self._json({"ok": False,
                            "msg": "Nút đó không còn tồn tại trong remote."})
            elif len(m["steps"]) >= MACRO_STEPS_MAX:
                self._json({"ok": False, "msg": "Macro đã đạt số bước tối đa."})
            else:
                m["steps"].append(step)
                save_data(data)
                self._json({"ok": True, "msg": "Đã thêm bước."})

        elif self.path == "/api/macro_del_step":
            m = find_macro(data, p.get("macro") or "")
            idx = p.get("index")
            if not m:
                self._json({"ok": False, "msg": "Không tìm thấy macro này."})
            elif not isinstance(idx, int) or isinstance(idx, bool) \
                    or not (0 <= idx < len(m["steps"])):
                self._json({"ok": False, "msg": "Bước không tồn tại."})
            else:
                m["steps"].pop(idx)
                save_data(data)
                self._json({"ok": True, "msg": "Đã xóa bước."})

        elif self.path == "/api/macro_move_step":
            m = find_macro(data, p.get("macro") or "")
            idx, d = p.get("index"), p.get("dir")
            if not m:
                self._json({"ok": False, "msg": "Không tìm thấy macro này."})
            elif not isinstance(idx, int) or isinstance(idx, bool) \
                    or d not in (-1, 1) \
                    or not (0 <= idx < len(m["steps"])) \
                    or not (0 <= idx + d < len(m["steps"])):
                self._json({"ok": False, "msg": "Không di chuyển được bước này."})
            else:
                m["steps"][idx], m["steps"][idx + d] = \
                    m["steps"][idx + d], m["steps"][idx]
                save_data(data)
                self._json({"ok": True, "msg": "Đã di chuyển bước."})

        elif self.path == "/api/run_macro":
            m = find_macro(data, p.get("name") or "")
            if not m:
                self._json({"ok": False, "msg": "Không tìm thấy macro này."})
            elif not m["steps"]:
                self._json({"ok": False,
                            "msg": "Macro chưa có bước nào — thêm bước trước đã."})
            else:
                def _bg(name=m["name"]):
                    d = load_data()
                    mm = find_macro(d, name)
                    if mm:
                        execute_macro(d, mm)
                threading.Thread(target=_bg, daemon=True).start()
                self._json({"ok": True,
                            "msg": f"Đang chạy macro '{m['name']}'..."})

        elif self.path == "/api/create_schedule":
            sch, err = _build_schedule(p, data)
            if err:
                self._json({"ok": False, "msg": err})
            elif len(data["schedules"]) >= SCHEDULES_MAX:
                self._json({"ok": False, "msg": "Đã đạt số hẹn giờ tối đa."})
            else:
                sch["id"] = max([s["id"] for s in data["schedules"]],
                                default=0) + 1
                data["schedules"].append(sch)
                save_data(data)
                when = (f"ngày {sch['once_date']}" if sch["once_date"]
                        else "theo các thứ đã chọn")
                self._json({"ok": True,
                            "msg": f"Đã thêm hẹn giờ {sch['time']} ({when})."})

        elif self.path == "/api/edit_schedule":
            sid = p.get("id")
            old = next((s for s in data["schedules"] if s["id"] == sid),
                       None)
            if not old:
                self._json({"ok": False,
                            "msg": "Không tìm thấy hẹn giờ này."})
            else:
                sch, err = _build_schedule(p, data)
                if err:
                    self._json({"ok": False, "msg": err})
                else:
                    # Giữ id và trạng thái bật/tắt; đặt lại dấu vết đã
                    # chạy vì giờ/đích có thể đã đổi
                    sch["id"] = old["id"]
                    sch["enabled"] = old["enabled"]
                    data["schedules"] = [
                        sch if s["id"] == sid else s
                        for s in data["schedules"]]
                    save_data(data)
                    when = (f"ngày {sch['once_date']}" if sch["once_date"]
                            else "theo các thứ đã chọn")
                    self._json({"ok": True,
                                "msg": f"Đã lưu hẹn giờ {sch['time']} "
                                       f"({when})."})

        elif self.path == "/api/delete_schedule":
            sid = p.get("id")
            if not any(s["id"] == sid for s in data["schedules"]):
                self._json({"ok": False, "msg": "Không tìm thấy hẹn giờ này."})
            else:
                data["schedules"] = [s for s in data["schedules"]
                                     if s["id"] != sid]
                save_data(data)
                self._json({"ok": True, "msg": "Đã xóa hẹn giờ."})

        elif self.path == "/api/toggle_schedule":
            sid = p.get("id")
            target = next((s for s in data["schedules"] if s["id"] == sid),
                          None)
            if not target:
                self._json({"ok": False, "msg": "Không tìm thấy hẹn giờ này."})
            else:
                target["enabled"] = bool(p.get("enabled"))
                save_data(data)
                self._json({"ok": True,
                            "msg": "Đã " + ("bật" if target["enabled"]
                                            else "tắt") + " hẹn giờ."})

        elif self.path == "/api/set_password":
            stored = data["settings"].get("pw") or ""
            current = p.get("current") or ""
            if stored and not pw_verify(current, stored):
                self._json({"ok": False,
                            "msg": "Mật khẩu hiện tại không đúng."})
            elif p.get("action") == "clear":
                if not stored:
                    self._json({"ok": False, "msg": "Chưa đặt mật khẩu nào."})
                else:
                    data["settings"]["pw"] = ""
                    save_data(data)
                    self._json({"ok": True,
                                "msg": "Đã xóa mật khẩu đăng nhập."})
            else:
                new = p.get("new") or ""
                if not stored and not is_private_ip(self.client_address[0]):
                    # Đặt mật khẩu lần đầu qua web chỉ được làm từ máy
                    # này / trong mạng LAN — tránh người lạ ngoài internet
                    # chiếm quyền khi chủ nhà chưa kịp đặt.
                    self._json({"ok": False,
                                "msg": "Đặt mật khẩu lần đầu chỉ làm được "
                                       "từ PC hoặc trong mạng nhà."})
                elif len(new) < 6:
                    self._json({"ok": False,
                                "msg": "Mật khẩu mới cần ít nhất 6 ký tự."})
                elif len(new) > 128:
                    self._json({"ok": False, "msg": "Mật khẩu quá dài."})
                else:
                    data["settings"]["pw"] = pw_hash(new)
                    save_data(data)
                    # Cấp luôn phiên đăng nhập mới cho trình duyệt này
                    # (phiên cũ tự hết hiệu lực vì mật khẩu đã đổi).
                    self._json(
                        {"ok": True,
                         "msg": "Đã lưu mật khẩu đăng nhập. Từ giờ mở "
                                "trang điều khiển phải đăng nhập."},
                        cookie="ir_session="
                               f"{make_session_value(data['settings']['pw'])}"
                               f"; Path=/; Max-Age={SESSION_DAYS * 86400}; "
                               "HttpOnly; SameSite=Lax")

        else:
            self._json({"ok": False, "msg": "Không tìm thấy"}, 404)
