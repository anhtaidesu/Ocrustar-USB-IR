#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
web_remote.py — Web remote cho dongle Ocrustar EKX5S-T cắm cố định trên PC.

Giao diện theo cấu trúc app 3 tab:
  - Điều khiển IR : trạng thái dongle + các Remote dạng ô vuông.
  - Nhà thông minh : nhóm các Remote theo nhà/khu vực (Nhà chính, Phòng khách...).
  - Cài đặt        : hướng dẫn sử dụng, thông tin ứng dụng...

Chức năng chính:
  - Tạo nhiều Remote và lưu lại; mỗi Remote thuộc một Nhà (hoặc chưa phân nhóm).
  - Mỗi Remote gồm nhiều nút: thêm nút bằng cách HỌC lệnh từ remote thật,
    đặt tên, đổi vị trí lên/xuống, xóa nút. Mở Remote -> bấm nút là phát lệnh.

Cách hoạt động: chương trình dựng một web server nhỏ trên PC. Điện thoại
cùng mạng Wi-Fi mở địa chỉ của PC là dùng được. Giao tiếp USB do driver
ocrustar.py đảm nhiệm — file này chỉ gọi lại đúng các lệnh bạn đã chạy tay:
    python ocrustar.py --learn
    python ocrustar.py --send-raw "..." --freq 38000

Yêu cầu:
  - File này phải nằm CÙNG THƯ MỤC với ocrustar.py
  - Đã ép WinUSB cho dongle bằng Zadig (045C:0132)
  - pip install pyusb libusb-package

Chạy:
  python web_remote.py
  -> mở địa chỉ nó in ra trên điện thoại, ví dụ http://192.168.1.10:8765

Dữ liệu lưu trong remotes.json (cùng thư mục, tự tạo, tự chuyển đổi nếu là
định dạng cũ). Chỉ dùng trong mạng nhà — đừng mở port này ra internet.
"""
import hashlib
import hmac
import json
import math
import os
import secrets
import socket
import struct
import subprocess
import sys
import threading
import time
import zlib
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = 8765
SERVER_PORT = PORT  # cổng thực tế đang chạy, main() sẽ cập nhật
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DRIVER = os.path.join(SCRIPT_DIR, "ocrustar.py")
DATA_FILE = os.path.join(SCRIPT_DIR, "remotes.json")
USB_LOCK = threading.Lock()  # dongle chỉ phục vụ 1 lệnh tại 1 thời điểm

LEARN_MARKER = "Captured signal (paste this into --send-raw):"


# ---------------------------------------------------------------------------
# Dữ liệu:
# {"homes": ["Nhà chính", ...],
#  "remotes": [{"name": ..., "home": "Nhà chính" | None,
#               "buttons": [{"name","freq","timings"}]}]}
# ---------------------------------------------------------------------------

DATA_LOCK = threading.RLock()  # khóa mọi lần đọc/ghi remotes.json

NAME_MAX = 60                       # độ dài tối đa của tên nhà / remote / nút
FREQ_MIN, FREQ_MAX = 20000, 60000   # khoảng tần số sóng mang hợp lệ (Hz)
TIMING_COUNT_MAX = 2000             # số giá trị timing tối đa trong 1 lệnh


def _empty():
    return {"homes": [], "remotes": [], "settings": {},
            "macros": [], "schedules": []}


def valid_timings(ts):
    """Chuỗi timing hợp lệ: các số nguyên µs cách nhau bằng dấu phẩy."""
    if not isinstance(ts, str) or not ts:
        return False
    parts = ts.split(",")
    if not (2 <= len(parts) <= TIMING_COUNT_MAX):
        return False
    for x in parts:
        if not x.isdigit():
            return False
        if not (10 <= int(x) <= 500000):
            return False
    return True


def valid_freq(f):
    return isinstance(f, int) and not isinstance(f, bool) \
        and FREQ_MIN <= f <= FREQ_MAX


def _clean_button(b):
    """Trả về nút đã chuẩn hóa, hoặc None nếu dữ liệu nút không hợp lệ."""
    if not isinstance(b, dict):
        return None
    name = b.get("name")
    if not isinstance(name, str) or not name.strip() or len(name) > NAME_MAX:
        return None
    if not valid_timings(b.get("timings")):
        return None
    freq = b.get("freq", 38000)
    if not valid_freq(freq):
        freq = 38000
    return {"name": name, "freq": freq, "timings": b["timings"]}


MACRO_STEPS_MAX = 50
MACROS_MAX = 30
SCHEDULES_MAX = 50
DELAY_MIN, DELAY_MAX = 0.5, 600   # giây chờ giữa hai bước trong macro


def _clean_step(s):
    """Chuẩn hóa một bước macro: phát một nút, hoặc chờ vài giây."""
    if not isinstance(s, dict):
        return None
    if s.get("type") == "delay":
        sec = s.get("seconds")
        if isinstance(sec, (int, float)) and not isinstance(sec, bool) \
                and DELAY_MIN <= sec <= DELAY_MAX:
            return {"type": "delay", "seconds": sec}
        return None
    if s.get("type") == "send":
        remote, button = s.get("remote"), s.get("button")
        if isinstance(remote, str) and remote and len(remote) <= NAME_MAX \
                and isinstance(button, str) and button \
                and len(button) <= NAME_MAX:
            return {"type": "send", "remote": remote, "button": button}
    return None


def _clean_macro(m):
    if not isinstance(m, dict):
        return None
    name = m.get("name")
    if not isinstance(name, str) or not name.strip() or len(name) > NAME_MAX:
        return None
    steps = []
    for s in m.get("steps") or []:
        cs = _clean_step(s)
        if cs:
            steps.append(cs)
    return {"name": name, "steps": steps[:MACRO_STEPS_MAX]}


def _clean_schedule(s):
    if not isinstance(s, dict):
        return None
    sid = s.get("id")
    if not isinstance(sid, int) or isinstance(sid, bool):
        return None
    t = s.get("time")
    if not isinstance(t, str):
        return None
    try:
        datetime.strptime(t, "%H:%M")
    except ValueError:
        return None
    kind = s.get("kind")
    out = {"id": sid, "kind": kind, "time": t,
           "enabled": bool(s.get("enabled", True)),
           "last_run": s.get("last_run") if isinstance(s.get("last_run"), str) else None,
           "last_ok": s.get("last_ok") if isinstance(s.get("last_ok"), bool) else None}
    if kind == "button":
        remote, button = s.get("remote"), s.get("button")
        if not (isinstance(remote, str) and remote
                and isinstance(button, str) and button):
            return None
        out["remote"], out["button"] = remote, button
    elif kind == "macro":
        macro = s.get("macro")
        if not (isinstance(macro, str) and macro):
            return None
        out["macro"] = macro
    else:
        return None
    once = s.get("once_date")
    if isinstance(once, str):
        try:
            datetime.strptime(once, "%Y-%m-%d")
            out["once_date"] = once
            out["days"] = []
            return out
        except ValueError:
            pass
    days = s.get("days")
    if isinstance(days, list):
        out["days"] = sorted({d for d in days
                              if isinstance(d, int)
                              and not isinstance(d, bool) and 0 <= d <= 6})
    else:
        out["days"] = []
    if not out["days"]:
        return None
    out["once_date"] = None
    return out


def _normalize(data):
    """Chuẩn hóa + kiểm tra schema: bỏ các mục hỏng thay vì làm sập server."""
    if not isinstance(data.get("homes"), list):
        data["homes"] = []
    data["homes"] = [h for h in data["homes"]
                     if isinstance(h, str) and h.strip()
                     and len(h) <= NAME_MAX]
    if not isinstance(data.get("settings"), dict):
        data["settings"] = {}
    remotes = []
    for r in data.get("remotes") or []:
        if not isinstance(r, dict):
            continue
        name = r.get("name")
        if not isinstance(name, str) or not name.strip() \
                or len(name) > NAME_MAX:
            continue
        home = r.get("home")
        if home not in data["homes"]:
            home = None
        buttons = []
        for b in r.get("buttons") or []:
            cb = _clean_button(b)
            if cb:
                buttons.append(cb)
        remotes.append({"name": name, "home": home, "buttons": buttons})
    data["remotes"] = remotes
    macros, seen_m = [], set()
    for m in data.get("macros") or []:
        cm = _clean_macro(m)
        if cm and cm["name"] not in seen_m:
            seen_m.add(cm["name"])
            macros.append(cm)
    data["macros"] = macros[:MACROS_MAX]
    schedules = []
    for s in data.get("schedules") or []:
        cs = _clean_schedule(s)
        if cs:
            schedules.append(cs)
    data["schedules"] = schedules[:SCHEDULES_MAX]
    return data


def load_data():
    with DATA_LOCK:
        if not os.path.exists(DATA_FILE):
            return _empty()
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, ValueError):
            # File hỏng: giữ lại bản sao .bad để xem lại, chạy với dữ liệu trống
            try:
                os.replace(DATA_FILE, DATA_FILE + ".bad")
            except OSError:
                pass
            return _empty()
        if isinstance(raw, dict) and isinstance(raw.get("remotes"), list):
            return _normalize(raw)
        # Chuyển đổi định dạng cũ nhất: {"buttons": [{"device",...}]}
        if isinstance(raw, dict) and isinstance(raw.get("buttons"), list):
            data = _empty()
            by_name = {}
            for b in raw["buttons"]:
                if not isinstance(b, dict):
                    continue
                dev = b.get("device") or "Remote"
                if dev not in by_name:
                    by_name[dev] = {"name": dev, "home": None, "buttons": []}
                    data["remotes"].append(by_name[dev])
                cb = _clean_button({"name": b.get("name") or "Nút",
                                    "freq": b.get("freq", 38000),
                                    "timings": b.get("timings", "")})
                if cb:
                    by_name[dev]["buttons"].append(cb)
            data = _normalize(data)
            save_data(data)
            return data
        return _empty()


def save_data(data):
    """Ghi nguyên tử: ghi vào file tạm rồi thay thế, tránh file nửa vời."""
    with DATA_LOCK:
        tmp = DATA_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)


def find_remote(data, name):
    for r in data["remotes"]:
        if r["name"] == name:
            return r
    return None


def find_button(remote, name):
    for b in remote["buttons"]:
        if b["name"] == name:
            return b
    return None


# ---------------------------------------------------------------------------
# Gọi driver ocrustar.py
# ---------------------------------------------------------------------------

def _short_tail(text, max_lines=4, max_chars=300):
    """Rút gọn kết quả driver khi báo lỗi: bỏ các dòng dump frame dạng
    hex dài (dòng "[1] FF FF ..."), chỉ giữ lại dòng có ý nghĩa để
    thông báo lỗi không phình to che hết màn hình."""
    keep = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("[") and "]" in s[:6]:
            continue
        keep.append(s)
    return "\n".join(keep[-max_lines:])[-max_chars:]


def run_driver(args, timeout):
    """Chạy ocrustar.py, trả về (ok, stdout)."""
    if not os.path.exists(DRIVER):
        return False, ("Không thấy ocrustar.py — hãy đặt web_remote.py "
                       "cùng thư mục với ocrustar.py.")
    try:
        proc = subprocess.run(
            [sys.executable, DRIVER] + args,
            capture_output=True, text=True, errors="replace",
            timeout=timeout, cwd=SCRIPT_DIR,
        )
    except subprocess.TimeoutExpired:
        return False, "Quá thời gian chờ driver."
    out = proc.stdout or ""
    if proc.returncode != 0:
        tail = _short_tail(out + "\n" + (proc.stderr or ""))
        return False, "Driver báo lỗi: " + tail
    return True, out


def driver_learn():
    """Học 1 nút. Trả về (ok, timings_str hoặc thông báo lỗi)."""
    with USB_LOCK:
        ok, out = run_driver(["--learn"], timeout=60)
    if not ok:
        return False, out
    lines = out.splitlines()
    for i, line in enumerate(lines):
        if LEARN_MARKER in line:
            for nxt in lines[i + 1:]:
                nxt = nxt.strip()
                if nxt:
                    if valid_timings(nxt):
                        return True, nxt
                    break
            break
    return False, ("Không bắt được tín hiệu nào. Kiểm tra: remote chĩa thẳng "
                   "vào dongle, bấm nút ngay khi bắt đầu học, pin remote còn tốt.")


def driver_send(timings, freq):
    """
    Phát một lệnh IR. Chỉ báo thành công khi dongle có trả phản hồi
    xác nhận sau khi phát (dòng "← ..." trong kết quả của driver) —
    trước đây driver in "Done" vô điều kiện nên web báo "Đã phát" cả
    khi ghi USB thất bại.

    Lưu ý: tài liệu repo ghi phản hồi là FF FF FF FF, nhưng chiếc
    EKX5S-T (PID 0132) thực tế trả "FA FA FA FA 22 01" sau khi phát
    thành công (đã kiểm chứng: đèn vẫn bật/tắt đúng). Chấp nhận cả hai.
    """
    with USB_LOCK:
        ok, out = run_driver(["--send-raw", timings, "--freq", str(freq)],
                             timeout=30)
    ack = any("←" in ln and ("FF FF FF FF" in ln or "FA FA FA FA" in ln)
              for ln in out.splitlines())
    if ack:
        # Dongle đã trả xác nhận thì coi là phát thành công — kể cả khi
        # driver thoát lỗi oan (bản vá đời đầu của driver chỉ nhận
        # FF FF FF FF nên kết luận sai về phản hồi FA của máy này,
        # trong khi lệnh thực tế đã phát và đèn đã hưởng ứng).
        return True, "Đã phát — dongle đã xác nhận."
    if not ok:
        return False, out
    return False, ("Dongle không xác nhận đã phát. Kiểm tra dongle còn "
                   "cắm, cáp chắc chắn rồi thử lại.")


# ---------------------------------------------------------------------------
# Macro & hẹn giờ
# - Macro: danh sách bước chạy nối tiếp — phát một nút, hoặc chờ vài giây.
# - Hẹn giờ: đến giờ đã hẹn thì phát một nút hoặc chạy một macro. Luồng
#   scheduler kiểm tra mỗi 20 giây; chỉ chạy khi chương trình đang mở.
# ---------------------------------------------------------------------------

MACRO_RUNNING = set()
_MACRO_RUN_LOCK = threading.Lock()


def lookup_button(data, remote_name, button_name):
    for r in data["remotes"]:
        if r["name"] == remote_name:
            for b in r["buttons"]:
                if b["name"] == button_name:
                    return b
    return None


def find_macro(data, name):
    for m in data["macros"]:
        if m["name"] == name:
            return m
    return None


def execute_macro(data, macro):
    """Chạy các bước của macro theo thứ tự. Trả về (ok, msg)."""
    name = macro["name"]
    with _MACRO_RUN_LOCK:
        if name in MACRO_RUNNING:
            return False, f"Macro '{name}' đang chạy rồi."
        MACRO_RUNNING.add(name)
    try:
        sent = 0
        for i, step in enumerate(macro["steps"], 1):
            if step["type"] == "delay":
                time.sleep(step["seconds"])
                continue
            b = lookup_button(data, step["remote"], step["button"])
            if not b:
                return False, (f"Bước {i}: không tìm thấy nút "
                               f"'{step['button']}' của remote "
                               f"'{step['remote']}' (đã bị xóa/đổi tên?).")
            ok, msg = driver_send(b["timings"], b["freq"])
            if not ok:
                return False, (f"Bước {i} ({step['remote']} · "
                               f"{step['button']}): {msg}")
            sent += 1
        return True, f"Macro '{name}' chạy xong ({sent} lệnh đã phát)."
    finally:
        with _MACRO_RUN_LOCK:
            MACRO_RUNNING.discard(name)


def _fire_schedule(sch):
    data = load_data()
    if sch["kind"] == "macro":
        m = find_macro(data, sch["macro"])
        if not m:
            return False, "Macro đã hẹn không còn tồn tại."
        return execute_macro(data, m)
    b = lookup_button(data, sch["remote"], sch["button"])
    if not b:
        return False, "Nút đã hẹn không còn tồn tại."
    return driver_send(b["timings"], b["freq"])


def _fire_and_record(sch):
    ok, _msg = _fire_schedule(sch)
    data = load_data()
    for s2 in data["schedules"]:
        if s2["id"] == sch["id"]:
            s2["last_ok"] = ok
    save_data(data)


def scheduler_loop():
    """Mỗi 20 giây: hẹn giờ nào đến hạn thì phát (trong luồng riêng)."""
    while True:
        try:
            now = datetime.now()
            stamp = now.strftime("%Y-%m-%d %H:%M")
            for sch in load_data()["schedules"]:
                if not sch["enabled"] or sch.get("last_run") == stamp:
                    continue
                if sch["time"] != now.strftime("%H:%M"):
                    continue
                if sch.get("once_date"):
                    if sch["once_date"] != now.strftime("%Y-%m-%d"):
                        continue
                elif now.weekday() not in sch["days"]:
                    continue
                # Đánh dấu đã chạy TRƯỚC khi phát để không phát trùng
                # nếu vòng kiểm tra sau rơi vào cùng một phút.
                data = load_data()
                for s2 in data["schedules"]:
                    if s2["id"] == sch["id"]:
                        s2["last_run"] = stamp
                        if s2.get("once_date"):
                            s2["enabled"] = False
                save_data(data)
                threading.Thread(target=_fire_and_record, args=(sch,),
                                 daemon=True).start()
        except Exception:
            pass
        time.sleep(20)


# ---------------------------------------------------------------------------
# Kiểm tra trạng thái USB của dongle
# ---------------------------------------------------------------------------

USB_VID = 0x045C  # ELKSMART
USB_PIDS = [0x02AA, 0x0132, 0x014A, 0x0134, 0x0195,
            0x0184, 0x0130, 0x0189, 0x018F, 0x0131, 0x0133]


def check_usb():
    """
    Kiểm tra dongle có đang cắm vào PC không. Chỉ liệt kê thiết bị USB,
    không mở dongle nên không ảnh hưởng tới driver.
    Trả về {"state": "connected" | "disconnected" | "error", "msg": ...}
    """
    try:
        import usb.core
    except ImportError:
        return {"state": "error", "msg": "PC chưa cài pyusb"}
    backend = None
    try:
        import libusb_package
        backend = libusb_package.get_libusb1_backend()
    except Exception:
        backend = None
    try:
        devs = list(usb.core.find(find_all=True, idVendor=USB_VID,
                                  backend=backend))
    except Exception:
        return {"state": "error", "msg": "Không kiểm tra được USB"}
    for d in devs:
        if d.idProduct in USB_PIDS:
            return {"state": "connected",
                    "msg": f"Đã kết nối dongle (PID {d.idProduct:04X})"}
    if devs:
        return {"state": "connected",
                "msg": "Đã kết nối thiết bị ELKSMART",
                "pid": f"{devs[0].idProduct:04X}"}
    return {"state": "disconnected", "msg": "Chưa cắm dongle"}


# ---------------------------------------------------------------------------
# Cổng máy chủ web
# ---------------------------------------------------------------------------

def port_is_free(port):
    """Thử bind thử một socket vào cổng — bind được nghĩa là cổng đang trống."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("0.0.0.0", port))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def get_saved_port():
    """Cổng đã lưu trong remotes.json (mục settings), mặc định 8765."""
    try:
        p = int(load_data().get("settings", {}).get("port") or PORT)
    except (TypeError, ValueError):
        return PORT
    return p if 1024 <= p <= 65535 else PORT


# ---------------------------------------------------------------------------
# Giao diện web
# ---------------------------------------------------------------------------

PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>IR Remote</title>
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#0d1020">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="IR Remote">
<link rel="apple-touch-icon" href="/icon-180.png">
<link rel="icon" type="image/png" href="/icon-192.png">
<style>
  :root {
    --bg1: #0d1020; --bg2: #181c36;
    --card: rgba(255,255,255,.055); --card-border: rgba(255,255,255,.09);
    --text: #f2f3fa; --muted: #9aa0c3;
    --accent1: #6a5cff; --accent2: #00c2ff;
    --ok: #2fd67a; --err: #ff6b6b;
    --btn-bg: rgba(255,255,255,.07); --btn-bg-active: rgba(255,255,255,.14);
    --input-bg: rgba(255,255,255,.06);
    --tabbar-bg: rgba(15,18,36,.92); --badge-bg: rgba(22,26,48,.92);
    --icon: #a9c8ff; --icon-soft: #cfe6ff;
    --h1a: #ffffff; --h1b: #bcd7ff; --h2: #dfe4ff; --guide: #d6daf2;
    --ok-text: #b9f4d2; --err-text: #ffc4c4; --danger: #ff9c9c;
    --glow1: rgba(0,194,255,.16); --glow2: rgba(106,92,255,.22);
  }
  html[data-theme="light"] {
    --bg1: #e9edf7; --bg2: #f8faff;
    --card: rgba(255,255,255,.78); --card-border: rgba(23,28,66,.13);
    --text: #1d2138; --muted: #5d637e;
    --btn-bg: rgba(255,255,255,.65); --btn-bg-active: rgba(255,255,255,.95);
    --input-bg: rgba(255,255,255,.85);
    --tabbar-bg: rgba(255,255,255,.9); --badge-bg: rgba(255,255,255,.94);
    --icon: #4668ad; --icon-soft: #4668ad;
    --h1a: #232946; --h1b: #4668ad; --h2: #2a3050; --guide: #333a5c;
    --ok-text: #0d7a43; --err-text: #c62f2f; --danger: #d33a3a;
    --glow1: rgba(0,140,220,.12); --glow2: rgba(106,92,255,.13);
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body { margin: 0; padding: 0; }
  body {
    font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
    color: var(--text); min-height: 100vh;
    padding: calc(18px + env(safe-area-inset-top)) 16px 132px;
    background:
      radial-gradient(600px 300px at 85% -5%, var(--glow1), transparent 60%),
      radial-gradient(700px 380px at -10% 0%, var(--glow2), transparent 60%),
      linear-gradient(160deg, var(--bg2), var(--bg1) 55%);
    background-attachment: fixed;
  }
  .view { animation: viewIn .28s ease both; }
  @keyframes viewIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
  .hidden { display: none !important; }

  .logo { display: flex; align-items: center; gap: 12px; margin: 2px 0 4px; }
  .logo .waves { width: 40px; height: 40px; flex: none; }
  .waves .dot { fill: #ff5470; }
  .waves .w { fill: none; stroke: var(--accent2); stroke-width: 2.4;
              stroke-linecap: round; opacity: .25;
              animation: wavePulse 2.2s ease-in-out infinite; }
  .waves .w2 { animation-delay: .35s; } .waves .w3 { animation-delay: .7s; }
  @keyframes wavePulse { 0%,100% { opacity: .2; } 50% { opacity: 1; } }
  h1 { font-size: 21px; margin: 0; letter-spacing: .2px;
       background: linear-gradient(90deg, var(--h1a), var(--h1b));
       -webkit-background-clip: text; background-clip: text; color: transparent; }
  .sub { color: var(--muted); font-size: 13px; margin: 2px 0 16px; }
  h2 { font-size: 15px; margin: 22px 0 10px; color: var(--h2); }

  /* Thanh trạng thái thiết bị (to, dưới tiêu đề) */
  .usb-bar { display: flex; align-items: center; gap: 10px;
             border: 1px solid var(--card-border); border-radius: 16px;
             background: var(--card); padding: 14px 16px; margin: 14px 0 18px;
             font-size: 15px; backdrop-filter: blur(8px);
             transition: border-color .3s, color .3s; }
  .usb-bar .dot { width: 11px; height: 11px; border-radius: 50%;
                  background: #8a8fa8; flex: none; transition: background .3s; }
  .usb-bar.connected { border-color: rgba(47,214,122,.55); color: var(--ok-text); }
  .usb-bar.connected .dot { background: var(--ok); animation: dotPulse 1.8s ease-out infinite; }
  .usb-bar.disconnected { border-color: rgba(255,107,107,.6); color: var(--err-text); }
  .usb-bar.disconnected .dot { background: var(--err); animation: dotBlink 1s steps(2) infinite; }
  @keyframes dotPulse { 0% { box-shadow: 0 0 0 0 rgba(47,214,122,.5); }
                        100% { box-shadow: 0 0 0 8px rgba(47,214,122,0); } }
  @keyframes dotBlink { 50% { opacity: .35; } }

  /* Ô vuông thiết bị / remote */
  .tiles { display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; }
  .tile { background: var(--card); border: 1px solid var(--card-border);
          border-radius: 20px; padding: 14px 6px 11px; text-align: center;
          cursor: pointer; backdrop-filter: blur(8px);
          display: flex; flex-direction: column; align-items: center; gap: 5px;
          transition: transform .09s ease, border-color .2s; }
  .tile:active { transform: scale(.94); border-color: rgba(0,194,255,.5); }
  .tile .ic svg { width: 30px; height: 30px; stroke: var(--icon); display: block; }
  .tile .nm { font-size: 13.5px; line-height: 1.25; word-break: break-word; }
  .tile .ct { font-size: 11.5px; color: var(--muted); }
  .tile.add { border-style: dashed; justify-content: center; color: var(--muted);
              min-height: 104px; }
  .tile.add .plus { font-size: 30px; line-height: 1; color: var(--accent2); }
  .chip { display: flex; align-items: center; gap: 8px; font-size: 13.5px;
          color: var(--muted); margin: 0 0 12px; }
  .chip b { color: var(--text); }

  .card { background: var(--card); border: 1px solid var(--card-border);
          border-radius: 18px; padding: 14px; margin-bottom: 10px;
          backdrop-filter: blur(8px); }
  .rcard { display: flex; align-items: center; gap: 10px; }
  .ric { width: 46px; height: 46px; flex: none; border-radius: 14px;
         display: flex; align-items: center; justify-content: center;
         background: linear-gradient(135deg, rgba(106,92,255,.35), rgba(0,194,255,.25));
         border: 1px solid var(--card-border); }
  .ric svg { width: 24px; height: 24px; stroke: var(--icon-soft); }
  .rcard .grow { flex: 1; min-width: 0; }
  .rname { font-size: 16px; font-weight: 600; white-space: nowrap;
           overflow: hidden; text-overflow: ellipsis; }
  .rcount { color: var(--muted); font-size: 12.5px; margin-top: 2px; }

  button { font-size: 14.5px; border-radius: 12px; border: 1px solid var(--card-border);
           background: var(--btn-bg); color: var(--text);
           padding: 9px 13px; cursor: pointer; transition: transform .08s ease, background .15s; }
  button:active { transform: scale(.95); background: var(--btn-bg-active); }
  button:disabled { opacity: .35; }
  .primary { background: linear-gradient(135deg, var(--accent1), var(--accent2));
             border: none; color: #fff; font-weight: 600;
             box-shadow: 0 6px 18px rgba(80,110,255,.35); }
  .primary:disabled { background: var(--btn-bg-active); box-shadow: none; }
  .danger { color: var(--danger); border-color: rgba(255,107,107,.35); }

  /* Lưới nút điều khiển */
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); gap: 11px; }
  .btn { position: relative; background: var(--card); border: 1px solid var(--card-border);
         border-radius: 20px; padding: 16px 6px 12px; text-align: center; cursor: pointer;
         backdrop-filter: blur(8px); overflow: hidden;
         transition: transform .09s ease, box-shadow .2s ease, border-color .2s; }
  .btn:active { transform: scale(.93); }
  .btn .ic { display: flex; justify-content: center; margin-bottom: 7px; }
  .btn .ic svg { width: 27px; height: 27px; stroke: var(--icon); transition: stroke .2s; }
  .btn .lb { font-size: 13.5px; line-height: 1.25; word-break: break-word; }
  .btn.sent { border-color: rgba(47,214,122,.8); animation: sentPulse .6s ease; }
  .btn.sent .ic svg { stroke: var(--ok); }
  @keyframes sentPulse {
    0% { box-shadow: 0 0 0 0 rgba(47,214,122,.45); }
    100% { box-shadow: 0 0 0 16px rgba(47,214,122,0); } }
  .btn.errb { border-color: rgba(255,107,107,.8); animation: shake .3s ease; }
  @keyframes shake { 25% { transform: translateX(-3px); } 75% { transform: translateX(3px); } }

  /* Danh sách sửa nút */
  .row { display: flex; align-items: center; gap: 6px; background: var(--card);
         border: 1px solid var(--card-border); border-radius: 14px;
         padding: 8px 10px; margin-bottom: 8px; backdrop-filter: blur(8px); }
  .row .ic svg { width: 20px; height: 20px; stroke: var(--icon); display: block; }
  .row .grow { flex: 1; font-size: 14.5px; word-break: break-word; }
  .row button { padding: 7px 10px; font-size: 13.5px; }

  /* Hàng menu cài đặt */
  .srow { display: flex; align-items: center; gap: 10px; background: var(--card);
          border: 1px solid var(--card-border); border-radius: 14px;
          padding: 15px 14px; margin-bottom: 8px; cursor: pointer;
          backdrop-filter: blur(8px); font-size: 15px; }
  .srow:active { background: var(--btn-bg-active); }
  .srow .grow { flex: 1; }
  .srow .chev svg { width: 18px; height: 18px; stroke: var(--muted); display: block; }
  .srow .chev { display: flex; transition: transform .25s ease; }
  .srow.open .chev { transform: rotate(90deg); }
  .dchip { padding: 8px 13px; border-radius: 999px; font-size: 14px; }
  .dchip.on { background: linear-gradient(135deg, #6a5cff, #00c2ff);
              color: #fff; font-weight: 600; }
  .spanel { animation: viewIn .25s ease both; }
  .stiles { display: grid; grid-template-columns: 1fr 1fr; gap: 11px; margin-top: 14px; }
  .stile { background: var(--card); border: 1px solid var(--card-border);
           border-radius: 18px; padding: 18px 10px 14px; text-align: center;
           cursor: pointer; backdrop-filter: blur(8px); }
  .stile:active { transform: scale(.96); }
  .stile .ic { display: flex; justify-content: center; margin-bottom: 8px; }
  .stile .ic svg { width: 28px; height: 28px; stroke: var(--icon); }
  .guide p, .guide li { font-size: 14px; line-height: 1.55; color: var(--guide); }
  .guide ol { margin: 6px 0; padding-left: 20px; }

  label { display: block; font-size: 13px; color: var(--muted); margin: 10px 0 4px; }
  input, select { width: 100%; font-size: 16px; padding: 11px;
                  border: 1px solid var(--card-border); border-radius: 12px;
                  background: var(--input-bg); color: var(--text); outline: none; }
  input:focus, select:focus { border-color: var(--accent2); }
  select option { color: #111; }
  /* Màn hình remote: chừa trống phía trên cho huy hiệu USB nổi ở góc
     phải, kẻo nó che mất nút Chỉnh sửa ở hàng trên cùng */
  #view-remote, #view-auto, #view-macro, #view-schedule { padding-top: calc(38px + env(safe-area-inset-top)); }
  .topbar { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
  .topbar .grow { flex: 1; }
  .empty { color: var(--muted); font-size: 14px; padding: 6px 0; }

  .learning { animation: learnPulse 1s ease-in-out infinite; }
  @keyframes learnPulse {
    0%,100% { box-shadow: 0 0 0 0 rgba(255,84,112,.5); }
    50% { box-shadow: 0 0 0 12px rgba(255,84,112,0); } }

  /* Thanh tab dưới */
  #tabbar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 60;
            background: var(--tabbar-bg); border-top: 1px solid var(--card-border);
            backdrop-filter: blur(14px);
            padding: 8px 6px calc(8px + env(safe-area-inset-bottom)); }
  #tabbar .tabs-in { display: grid; grid-template-columns: 1fr 1fr 1fr; margin: 0 auto; }
  #tabbar .tab { background: none; border: none; border-radius: 0;
                 display: flex; flex-direction: column; align-items: center; gap: 3px;
                 color: var(--muted); font-size: 11.5px; padding: 4px 0; }
  #tabbar .tab svg { width: 23px; height: 23px; stroke: var(--muted); transition: stroke .2s; }
  #tabbar .tab.active { color: var(--text); }
  #tabbar .tab.active svg { stroke: var(--accent2); }
  #tabbar .tab:active { transform: none; background: none; }

  /* Huy hiệu USB nhỏ (hiện khi không ở tab Điều khiển IR) */
  .usb-badge { position: fixed; top: calc(12px + env(safe-area-inset-top));
    right: 12px; z-index: 60;
    display: flex; align-items: center; gap: 8px;
    background: var(--badge-bg); border: 1px solid var(--card-border);
    border-radius: 999px; padding: 7px 13px; font-size: 12.5px;
    backdrop-filter: blur(10px); transition: border-color .3s, color .3s; }
  .usb-badge .dot { width: 9px; height: 9px; border-radius: 50%;
    background: #8a8fa8; flex: none; transition: background .3s; }
  .usb-badge.connected { border-color: rgba(47,214,122,.55); color: var(--ok-text); }
  .usb-badge.connected .dot { background: var(--ok); animation: dotPulse 1.8s ease-out infinite; }
  .usb-badge.disconnected { border-color: rgba(255,107,107,.6); color: var(--err-text); }
  .usb-badge.disconnected .dot { background: var(--err); animation: dotBlink 1s steps(2) infinite; }

  /* Thông báo nổi: hiện ở mép TRÊN màn hình để không che các nút
     điều khiển ở phía dưới nữa */
  #toast { position: fixed; left: 50%; top: calc(10px + env(safe-area-inset-top));
           transform: translate(-50%, -18px);
           max-width: min(88vw, 560px); max-height: 30vh; overflow: hidden;
           white-space: pre-line; word-break: break-word;
           background: var(--badge-bg); color: var(--text);
           border: 1px solid var(--card-border); border-radius: 20px;
           padding: 11px 18px; font-size: 14px; text-align: center;
           opacity: 0; transition: transform .3s ease, opacity .3s ease;
           pointer-events: none; z-index: 70; backdrop-filter: blur(10px); }
  #toast.show { transform: translate(-50%, 0); opacity: 1; }
  #toast.ok { border-color: rgba(47,214,122,.6); }
  #toast.err { border-color: rgba(255,107,107,.6); }

  /* Nút đổi chủ đề sáng/tối */
  .theme-btn { margin-left: auto; width: 42px; height: 42px; flex: none;
               border-radius: 50%; padding: 0;
               display: flex; align-items: center; justify-content: center; }
  .theme-btn svg { width: 21px; height: 21px; stroke: var(--icon); }

  /* Hiệu ứng chuyển cảnh sáng/tối toàn màn hình (lớp phủ chạy từ vị
     trí nút bấm): sang sáng = mặt trời + tia nắng xoay lan toả như
     nhận vật phẩm mới trong Plants vs Zombies; sang tối = toàn bộ
     ánh sáng thu hẹp dần về phía nút rồi hoá thành ánh trăng */
  .theme-fx { position: fixed; inset: 0; z-index: 300; pointer-events: none;
              background:
                radial-gradient(600px 300px at 85% -5%, rgba(0,140,220,.12), transparent 60%),
                radial-gradient(700px 380px at -10% 0%, rgba(106,92,255,.13), transparent 60%),
                linear-gradient(160deg, #f8faff, #e9edf7 55%); }
  .theme-fx .fx-rays { position: absolute; border-radius: 50%;
    background: repeating-conic-gradient(from 0deg,
      rgba(255,205,105,.34) 0deg 9deg, rgba(255,205,105,0) 9deg 18deg);
    -webkit-mask-image: radial-gradient(closest-side, #000 25%, transparent 72%);
            mask-image: radial-gradient(closest-side, #000 25%, transparent 72%);
    animation: fxSpin 8s linear infinite; }
  @keyframes fxSpin {
    from { transform: translate(-50%,-50%) rotate(0deg); }
    to   { transform: translate(-50%,-50%) rotate(360deg); } }
  .theme-fx .fx-sun { position: absolute; border-radius: 50%;
    background: radial-gradient(circle, #fffbe9 0%, #ffedb0 34%,
      rgba(255,208,110,.55) 58%, rgba(255,208,110,0) 70%);
    transform: translate(-50%,-50%); }
  .fx-moonflash { position: fixed; z-index: 301; pointer-events: none;
    width: 96px; height: 96px; margin: -48px 0 0 -48px;
    display: flex; align-items: center; justify-content: center;
    border-radius: 50%; opacity: 0;
    background: radial-gradient(circle, rgba(215,228,255,.5) 0%,
      rgba(180,200,255,.16) 55%, rgba(180,200,255,0) 72%); }
  .fx-moonflash svg { width: 32px; height: 32px; stroke: #e6eeff;
    filter: drop-shadow(0 0 10px rgba(190,205,255,.95)); }

  /* Màn hình rộng (tablet / máy tính): nội dung vào khung giữa cho
     khỏi dàn trải, lưới thêm cột, thanh tab khớp chiều rộng khung */
  @media (min-width: 700px) {
    .view { max-width: 860px; margin: 0 auto; }
    #tabbar .tabs-in { max-width: 860px; }
    .tiles { grid-template-columns: repeat(4, 1fr); }
    .grid { grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); }
  }
  @media (min-width: 1200px) {
    .view { max-width: 1060px; margin: 0 auto; }
    #tabbar .tabs-in { max-width: 1060px; }
    .tiles { grid-template-columns: repeat(5, 1fr); }
  }
  /* Màn hình hẹp (điện thoại): thẻ nhà cho các nút bấm xuống hàng
     dưới, tránh ép phần tên nhà co lại thành cột chữ hẹp */
  @media (max-width: 600px) {
    .rcard { flex-wrap: wrap; }
    .rcard .grow { flex: 1 1 calc(100% - 62px); }
  }
</style>
<script>try { document.documentElement.setAttribute('data-theme', localStorage.getItem('ir-theme') || 'dark'); } catch (e) { document.documentElement.setAttribute('data-theme', 'dark'); }</script>
</head>
<body>

<div id="usb-badge" class="usb-badge hidden"><span class="dot"></span><span id="usb-text">Đang kiểm tra USB...</span></div>

<!-- ===== TAB: Điều khiển IR ===== -->
<div id="tab-ir" class="view">
  <div class="logo">
    <svg class="waves" viewBox="0 0 40 40">
      <circle class="dot" cx="11" cy="29" r="3.2"/>
      <path class="w w1" d="M17 22a8 8 0 0 1 0 10"/>
      <path class="w w2" d="M22.5 18a14 14 0 0 1 0 18"/>
      <path class="w w3" d="M28 14a20 20 0 0 1 0 26"/>
    </svg>
    <div>
      <h1>IR REMOTE</h1>
      <div class="sub" style="margin:0">Dongle Ocrustar trên PC — chọn remote để điều khiển</div>
    </div>
    <button id="theme-btn" class="theme-btn" title="Đổi giao diện sáng / tối"></button>
  </div>

  <div id="usb-bar" class="usb-bar"><span class="dot"></span><span id="usb-bar-text">Trạng thái: Đang kiểm tra thiết bị...</span></div>

  <div id="filter-chip" class="chip hidden">
    <span>Đang xem thiết bị thuộc: <b id="filter-name"></b></span>
    <button id="filter-clear">Xem tất cả</button>
  </div>

  <div id="tile-grid" class="tiles"></div>

  <div id="add-panel" class="card hidden" style="margin-top:14px">
    <label>Tên remote / thiết bị (ví dụ: TV, Điều hòa, Quạt trần)</label>
    <input id="new-remote-name" placeholder="TV phòng khách">
    <label>Thuộc nhà</label>
    <select id="new-remote-home"></select>
    <button class="primary" id="create-btn" style="width:100%; margin-top:12px">Tạo remote</button>
    <div class="sub" style="margin:8px 0 0">Tạo xong sẽ vào màn hình sửa để học các nút cho remote này.</div>
  </div>
</div>

<!-- ===== Màn hình dùng / sửa một Remote ===== -->
<div id="view-remote" class="view hidden">
  <div class="topbar">
    <button id="back-btn">‹ Tất cả remote</button>
    <div class="grow"></div>
    <button id="mode-btn">Chỉnh sửa</button>
  </div>
  <h1 id="remote-title"></h1>
  <div class="sub" id="remote-sub"></div>

  <div id="use-mode">
    <div class="grid" id="button-grid"></div>
    <div class="empty hidden" id="use-empty">Remote này chưa có nút nào — bấm "Chỉnh sửa" để học nút.</div>
  </div>

  <div id="edit-mode" class="hidden">
    <div id="edit-list"></div>
    <h2>Học nút mới cho remote này</h2>
    <div class="card">
      <label>Tên nút (ví dụ: Nguồn, Tăng âm lượng, Kênh +, 26 độ)</label>
      <input id="btn-name" placeholder="Nguồn">
      <label>Tần số sóng mang</label>
      <select id="btn-freq">
        <option value="38000" selected>38 kHz (phổ biến nhất)</option>
        <option value="36000">36 kHz</option>
        <option value="40000">40 kHz</option>
        <option value="56000">56 kHz</option>
      </select>
      <button class="primary" id="learn-btn" style="width:100%; margin-top:12px">Bắt đầu học</button>
      <div class="sub" style="margin:8px 0 0">Sau khi bấm: chĩa remote thật vào dongle
      (cách vài cm) và bấm nút cần học ngay — dongle chờ tối đa ~15 giây.
      Học trùng tên nút cũ thì nút cũ được ghi đè bằng lệnh mới.</div>
    </div>
    <h2>Remote này</h2>
    <div class="card">
      <label>Thuộc nhà</label>
      <select id="remote-home-select"></select>
      <div style="margin-top:12px; display:flex; gap:8px; flex-wrap:wrap">
        <button id="rename-remote-btn">Đổi tên remote</button>
        <button class="danger" id="delete-remote-btn">Xóa remote này</button>
      </div>
    </div>
  </div>
</div>

<!-- ===== TAB: Nhà thông minh ===== -->
<div id="tab-smart" class="view hidden">
  <h1>Nhà thông minh</h1>
  <div class="sub">Nhóm các remote theo nhà / khu vực cho dễ quản lý</div>
  <div id="home-list"></div>
  <div class="srow" id="auto-entry" style="margin-top:14px">
    <div class="grow">Tự động hoá
      <div class="sub" style="margin:2px 0 0">Macro chạy nhiều lệnh nối tiếp · Hẹn giờ tự phát lệnh</div>
    </div>
    <div class="chev"></div>
  </div>
  <h2>Thêm nhà thông minh</h2>
  <div class="card">
    <label>Tên nhà (ví dụ: Nhà chính, Phòng trọ, Văn phòng)</label>
    <input id="new-home-name" placeholder="Nhà chính">
    <button class="primary" id="create-home-btn" style="width:100%; margin-top:12px">Thêm nhà</button>
  </div>
</div>

<!-- ===== TAB: Cài đặt ===== -->
<div id="tab-settings" class="view hidden">
  <h1>Cài đặt chung</h1>
  <div class="sub">Thông tin và hướng dẫn cho ứng dụng IR Remote</div>
  <div class="srow" id="theme-row">
    <span class="grow">Chủ đề giao diện</span>
    <b id="theme-state">Tối</b>
  </div>
  <div id="settings-rows"></div>

  <div id="guide-box" class="card guide hidden">
    <p><b>Hướng dẫn sử dụng nhanh</b></p>
    <ol>
      <li>Cắm dongle Ocrustar vào PC, mở ứng dụng này — thanh Trạng thái ở tab Điều khiển IR báo xanh là đã nhận dongle.</li>
      <li>Tạo remote: ở tab Điều khiển IR, bấm ô <b>+ Thêm</b>, đặt tên thiết bị (TV, Điều hòa...).</li>
      <li>Học nút: trong màn hình sửa của remote, nhập tên nút rồi bấm <b>Bắt đầu học</b>, chĩa remote thật vào dongle và bấm nút cần học.</li>
      <li>Điều khiển: mở remote, chạm vào nút là lệnh được phát qua dongle. Điện thoại và PC phải cùng mạng Wi-Fi.</li>
      <li>Nhóm theo nhà: ở tab Nhà thông minh, tạo nhà rồi bấm <b>Thêm điều khiển</b> để đưa các remote đã học vào nhà đó. Mỗi remote chỉ thuộc một nhà — muốn chuyển nhà thì bỏ ra khỏi nhà cũ trước.</li>
      <li>Tự động hoá: mở mục <b>Tự động hoá</b> trong tab Nhà thông minh, tạo macro để ghép nhiều lệnh chạy nối tiếp (ví dụ: bật TV → chờ 2 giây → mở điều hòa), và đặt hẹn giờ để app tự phát lệnh vào giờ đã chọn. Hẹn giờ chỉ chạy khi chương trình đang mở trên PC.</li>
    </ol>
    <p>Nếu trạng thái cứ báo đỏ: kiểm tra dongle đã cắm chặt chưa và đã ép driver WinUSB bằng Zadig cho "Smart IR Blaster" chưa.</p>
  </div>

  <div id="about-box" class="card guide hidden">
    <p><b>Về ứng dụng này</b></p>
    <p>IR Remote — điều khiển hồng ngoại qua dongle Ocrustar EKX5S-T cắm trên PC,
    chạy driver mã nguồn mở Ocrustar-USB-IR. Dữ liệu remote lưu ngay trên PC
    trong file remotes.json, không gửi đi đâu.</p>
    <p>Trạng thái dongle hiện tại: <b id="about-usb">đang kiểm tra...</b></p>
  </div>

  <div class="stiles">
    <div class="stile" id="support-tile">
      <div class="ic"></div><div>Hỗ trợ</div>
    </div>
    <div class="stile" id="mail-tile">
      <div class="ic"></div><div>Gửi mail</div>
    </div>
  </div>
</div>

<!-- ===== Màn hình Tự động hoá (Macro & Hẹn giờ) ===== -->
<div id="view-auto" class="view hidden">
  <div class="topbar">
    <button id="auto-back-btn">‹ Nhà thông minh</button>
  </div>
  <h1>Tự động hoá</h1>
  <div class="sub">Macro chạy nhiều lệnh nối tiếp, hẹn giờ tự phát lệnh khi đến giờ</div>
  <h2>Macro</h2>
  <div id="macro-list"></div>
  <div class="card" style="margin-top:12px">
    <label>Tên macro mới (ví dụ: Xem phim, Đi ngủ, Buổi sáng)</label>
    <input id="new-macro-name" placeholder="Xem phim">
    <button class="primary" id="create-macro-btn" style="width:100%; margin-top:12px">Tạo macro</button>
    <div class="sub" style="margin:8px 0 0">Tạo xong sẽ vào màn hình sửa để ghép các bước: phát nút của các remote theo thứ tự, chèn bước chờ ở giữa.</div>
  </div>
  <h2>Hẹn giờ</h2>
  <div id="schedule-list"></div>
  <button class="primary" id="add-schedule-btn" style="width:100%; margin-top:12px">+ Thêm hẹn giờ</button>
  <div class="sub" style="margin-top:8px">Hẹn giờ chỉ chạy khi chương trình web remote đang mở trên PC.</div>
</div>

<!-- ===== Màn hình sửa một Macro ===== -->
<div id="view-macro" class="view hidden">
  <div class="topbar">
    <button id="macro-back-btn">‹ Tự động hoá</button>
    <div class="grow"></div>
    <button id="macro-run-btn">Chạy macro</button>
  </div>
  <h1 id="macro-title"></h1>
  <div class="sub" id="macro-sub"></div>
  <div id="macro-steps"></div>
  <h2>Thêm bước</h2>
  <div class="card">
    <label>Phát nút của remote</label>
    <select id="step-remote"></select>
    <select id="step-button"></select>
    <button id="step-add-send" style="width:100%; margin-top:10px">Thêm bước phát lệnh</button>
    <label style="margin-top:16px">Hoặc chờ giữa hai lệnh (giây)</label>
    <input id="step-delay" type="number" min="1" max="600" step="1" value="2">
    <button id="step-add-delay" style="width:100%; margin-top:10px">Thêm bước chờ</button>
  </div>
  <h2>Macro này</h2>
  <div class="card">
    <div style="display:flex; gap:8px; flex-wrap:wrap">
      <button id="macro-rename-btn">Đổi tên macro</button>
      <button class="danger" id="macro-delete-btn">Xóa macro này</button>
    </div>
  </div>
</div>

<!-- ===== Màn hình thêm Hẹn giờ ===== -->
<div id="view-schedule" class="view hidden">
  <div class="topbar">
    <button id="sched-back-btn">‹ Tự động hoá</button>
  </div>
  <h1>Thêm hẹn giờ</h1>
  <div class="sub">Đến giờ đã hẹn, app tự phát lệnh đã chọn</div>
  <div class="card">
    <label>Phát cái gì</label>
    <select id="sched-kind">
      <option value="button">Một nút của remote</option>
      <option value="macro">Một macro</option>
    </select>
    <div id="sched-button-pick">
      <label>Remote</label>
      <select id="sched-remote"></select>
      <label>Nút</label>
      <select id="sched-button"></select>
    </div>
    <div id="sched-macro-pick" class="hidden">
      <label>Macro</label>
      <select id="sched-macro"></select>
    </div>
    <label>Giờ phát</label>
    <input id="sched-time" type="time">
    <label>Lặp lại</label>
    <select id="sched-repeat">
      <option value="once">Chỉ một lần</option>
      <option value="daily">Hằng ngày</option>
      <option value="custom">Chọn thứ…</option>
    </select>
    <div id="sched-date-row">
      <label>Ngày phát</label>
      <input id="sched-date" type="date">
    </div>
    <div id="sched-days" class="hidden" style="margin-top:10px; display:flex; gap:6px; flex-wrap:wrap"></div>
    <button class="primary" id="sched-save-btn" style="width:100%; margin-top:14px">Lưu hẹn giờ</button>
  </div>
</div>

<!-- ===== Thanh tab dưới ===== -->
<nav id="tabbar">
  <div class="tabs-in">
    <button class="tab active" data-tab="ir"><span class="tic"></span><span>Điều khiển IR</span></button>
    <button class="tab" data-tab="smart"><span class="tic"></span><span>Nhà thông minh</span></button>
    <button class="tab" data-tab="settings"><span class="tic"></span><span>Cài đặt</span></button>
  </div>
</nav>

<div id="toast"></div>

<script>
// ---------- Icon (SVG nét mảnh) ----------
function svgIcon(paths) {
  return '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" ' +
         'stroke-linecap="round" stroke-linejoin="round">' + paths + '</svg>';
}
const IC = {
  power: svgIcon('<path d="M18.36 6.64a9 9 0 1 1-12.72 0"/><line x1="12" y1="2" x2="12" y2="12"/>'),
  vol: svgIcon('<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.6 5.4a9 9 0 0 1 0 13.2"/>'),
  volMute: svgIcon('<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/>'),
  plus: svgIcon('<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>'),
  minus: svgIcon('<line x1="5" y1="12" x2="19" y2="12"/>'),
  up: svgIcon('<polyline points="18 15 12 9 6 15"/>'),
  down: svgIcon('<polyline points="6 9 12 15 18 9"/>'),
  left: svgIcon('<polyline points="15 18 9 12 15 6"/>'),
  right: svgIcon('<polyline points="9 18 15 12 9 6"/>'),
  thermo: svgIcon('<path d="M14 14.76V5a2 2 0 1 0-4 0v9.76a4.5 4.5 0 1 0 4 0z"/>'),
  snow: svgIcon('<line x1="12" y1="2" x2="12" y2="22"/><line x1="3.3" y1="7" x2="20.7" y2="17"/><line x1="20.7" y1="7" x2="3.3" y2="17"/>'),
  wind: svgIcon('<path d="M9.59 4.59A2 2 0 1 1 11 8H2"/><path d="M17.73 7.73A2.5 2.5 0 1 1 19.5 12H2"/><path d="M12.59 19.41A2 2 0 1 0 14 16H2"/>'),
  bulb: svgIcon('<path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.3h6c0-1 .4-1.8 1-2.3A7 7 0 0 0 12 2z"/>'),
  tv: svgIcon('<rect x="2" y="4" width="20" height="13" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/>'),
  play: svgIcon('<polygon points="6 3 20 12 6 21 6 3"/>'),
  pause: svgIcon('<line x1="9" y1="4" x2="9" y2="20"/><line x1="15" y1="4" x2="15" y2="20"/>'),
  menu: svgIcon('<line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>'),
  home: svgIcon('<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.8V21h14V9.8"/>'),
  back: svgIcon('<polyline points="9 14 4 9 9 4"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/>'),
  check: svgIcon('<polyline points="20 6 9 17 4 12"/>'),
  remote: svgIcon('<rect x="7" y="2" width="10" height="20" rx="3"/><circle cx="12" cy="8" r="1.4"/><line x1="10" y1="14" x2="14" y2="14"/><line x1="10" y1="17.5" x2="14" y2="17.5"/>'),
  sliders: svgIcon('<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/>'),
  help: svgIcon('<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/>'),
  mail: svgIcon('<rect x="2" y="4" width="20" height="16" rx="2"/><polyline points="22,6 12,13 2,6"/>'),
  dot: svgIcon('<circle cx="12" cy="12" r="4"/>'),
  sun: svgIcon('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),
  clock: svgIcon('<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>'),
  moon: svgIcon('<path d="M20 13.5A8.5 8.5 0 1 1 10.5 4 6.8 6.8 0 0 0 20 13.5z"/>')
};
function iconFor(name) {
  const n = ' ' + name.toLowerCase() + ' ';
  if (/nguồn|power|on\/off/.test(n)) return IC.power;
  if (/mute|câm|tắt tiếng/.test(n)) return IC.volMute;
  if (/âm lượng|volume| vol |tiếng/.test(n)) return IC.vol;
  if (/nhiệt|temp|độ/.test(n)) return IC.thermo;
  if (/lạnh|cool|tuyết/.test(n)) return IC.snow;
  if (/quạt|fan|gió/.test(n)) return IC.wind;
  if (/đèn|light|sáng/.test(n)) return IC.bulb;
  if (/kênh|channel/.test(n)) return IC.tv;
  if (/phát|play|chạy/.test(n)) return IC.play;
  if (/pause|tạm dừng|dừng/.test(n)) return IC.pause;
  if (/menu/.test(n)) return IC.menu;
  if (/home|trang chủ/.test(n)) return IC.home;
  if (/back|quay lại|trở lại|thoát|exit/.test(n)) return IC.back;
  if (/^ ok |chọn|enter/.test(n)) return IC.check;
  if (/\+|tăng/.test(n)) return IC.plus;
  if (/-|giảm/.test(n)) return IC.minus;
  if (/lên|up/.test(n)) return IC.up;
  if (/xuống|down/.test(n)) return IC.down;
  if (/trái|left/.test(n)) return IC.left;
  if (/phải|right/.test(n)) return IC.right;
  return IC.dot;
}
function remoteIconFor(name) {
  const n = name.toLowerCase();
  if (/điều hòa|ac|máy lạnh/.test(n)) return IC.snow;
  if (/quạt|fan/.test(n)) return IC.wind;
  if (/đèn|light/.test(n)) return IC.bulb;
  if (/tv|tivi|màn hình/.test(n)) return IC.tv;
  return IC.remote;
}

// ---------- Trạng thái & API ----------
let state = {homes: [], remotes: [], macros: [], schedules: []};
let currentTab = 'ir';
let current = null;      // remote đang mở
let editing = false;
let filterHome = undefined;  // undefined = xem tất cả; null = chưa phân nhóm; "tên nhà"
let toastTimer = null;

function toast(msg, kind, sticky) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'show ' + (kind || '');
  clearTimeout(toastTimer);
  if (!sticky) toastTimer = setTimeout(() => { t.className = ''; }, 2600);
}
async function api(path, body) {
  const r = await fetch(path, {method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body || {})});
  return r.json();
}
async function refresh() {
  const r = await fetch('/api/state');
  state = await r.json();
}
function getRemote(name) { return state.remotes.find(r => r.name === name); }
function restartAnim(el) { el.classList.remove('view'); void el.offsetWidth; el.classList.add('view'); }

// ---------- Điều hướng tab ----------
const VIEWS = {ir: 'tab-ir', smart: 'tab-smart', settings: 'tab-settings'};
function hideSubs() {
  ['view-remote', 'view-auto', 'view-macro', 'view-schedule'].forEach(id =>
    document.getElementById(id).classList.add('hidden'));
}
function showTab(tab) {
  currentTab = tab; current = null;
  Object.values(VIEWS).forEach(id => document.getElementById(id).classList.add('hidden'));
  hideSubs();
  const v = document.getElementById(VIEWS[tab]);
  v.classList.remove('hidden'); restartAnim(v);
  document.querySelectorAll('#tabbar .tab').forEach(b =>
    b.classList.toggle('active', b.dataset.tab === tab));
  document.getElementById('usb-badge').classList.toggle('hidden', tab === 'ir');
  if (tab === 'ir') renderTiles();
  if (tab === 'smart') renderHomes();
  if (tab === 'settings') fillSettingsDynamic();
}
document.querySelectorAll('#tabbar .tab').forEach(b => {
  b.querySelector('.tic').innerHTML =
    b.dataset.tab === 'ir' ? IC.remote : b.dataset.tab === 'smart' ? IC.home : IC.sliders;
  b.addEventListener('click', () => showTab(b.dataset.tab));
});

// ---------- TAB Điều khiển IR: ô vuông thiết bị ----------
function renderTiles() {
  const grid = document.getElementById('tile-grid');
  grid.innerHTML = '';
  const chip = document.getElementById('filter-chip');
  if (filterHome === undefined) chip.classList.add('hidden');
  else {
    chip.classList.remove('hidden');
    document.getElementById('filter-name').textContent =
      filterHome === null ? 'Chưa phân nhóm' : filterHome;
  }
  const list = state.remotes.filter(r =>
    filterHome === undefined || (r.home || null) === filterHome);
  if (!list.length && filterHome === undefined) {
    const d = document.createElement('div');
    d.className = 'empty'; d.style.gridColumn = '1 / -1';
    d.textContent = 'Chưa có remote nào — bấm ô + Thêm để tạo remote đầu tiên.';
    grid.appendChild(d);
  }
  if (!list.length && filterHome !== undefined) {
    const d = document.createElement('div');
    d.className = 'empty'; d.style.gridColumn = '1 / -1';
    d.textContent = 'Nhóm này chưa có remote nào.';
    grid.appendChild(d);
  }
  list.forEach(rm => {
    const t = document.createElement('div');
    t.className = 'tile';
    const ic = document.createElement('div');
    ic.className = 'ic'; ic.innerHTML = remoteIconFor(rm.name);
    const nm = document.createElement('div');
    nm.className = 'nm'; nm.textContent = rm.name;
    const ct = document.createElement('div');
    ct.className = 'ct'; ct.textContent = rm.buttons.length + ' nút';
    t.appendChild(ic); t.appendChild(nm); t.appendChild(ct);
    t.addEventListener('click', () => showRemote(rm.name, false));
    grid.appendChild(t);
  });
  const add = document.createElement('div');
  add.className = 'tile add';
  add.innerHTML = '<div class="plus">+</div><div class="nm">Thêm</div>';
  add.addEventListener('click', () => {
    const p = document.getElementById('add-panel');
    p.classList.toggle('hidden');
    if (!p.classList.contains('hidden')) {
      fillHomeSelect(document.getElementById('new-remote-home'),
                     filterHome ? filterHome : '');
      document.getElementById('new-remote-name').focus();
      p.scrollIntoView({behavior: 'smooth', block: 'center'});
    }
  });
  grid.appendChild(add);
}
document.getElementById('filter-clear').addEventListener('click', () => {
  filterHome = undefined; renderTiles();
});
function fillHomeSelect(sel, selected) {
  sel.innerHTML = '';
  const o0 = document.createElement('option');
  o0.value = ''; o0.textContent = 'Chưa phân nhóm';
  sel.appendChild(o0);
  state.homes.forEach(h => {
    const o = document.createElement('option');
    o.value = h; o.textContent = h; sel.appendChild(o);
  });
  sel.value = selected || '';
}
document.getElementById('create-btn').addEventListener('click', async () => {
  const name = document.getElementById('new-remote-name').value.trim();
  const home = document.getElementById('new-remote-home').value || null;
  if (!name) { toast('Nhập tên remote trước đã.', 'err'); return; }
  const res = await api('/api/create_remote', {name, home});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) {
    document.getElementById('new-remote-name').value = '';
    document.getElementById('add-panel').classList.add('hidden');
    await refresh(); showRemote(name, true);
  }
});

// ---------- Màn hình một Remote ----------
function showRemote(name, edit) {
  current = name; editing = edit;
  Object.values(VIEWS).forEach(id => document.getElementById(id).classList.add('hidden'));
  hideSubs();
  const v = document.getElementById('view-remote');
  v.classList.remove('hidden'); restartAnim(v);
  document.getElementById('usb-badge').classList.remove('hidden');
  renderRemote();
}
function renderRemote() {
  const rm = getRemote(current);
  if (!rm) { showTab('ir'); return; }
  document.getElementById('remote-title').textContent = rm.name;
  document.getElementById('remote-sub').textContent =
    rm.buttons.length + ' nút' + (rm.home ? ' — thuộc ' + rm.home : '') +
    (editing ? ' — đang chỉnh sửa' : ' — chạm vào nút để phát lệnh');
  document.getElementById('mode-btn').textContent = editing ? 'Xong — dùng remote' : 'Chỉnh sửa';
  document.getElementById('use-mode').classList.toggle('hidden', editing);
  document.getElementById('edit-mode').classList.toggle('hidden', !editing);

  const grid = document.getElementById('button-grid');
  grid.innerHTML = '';
  document.getElementById('use-empty').classList.toggle('hidden', rm.buttons.length > 0);
  rm.buttons.forEach(b => {
    const el = document.createElement('div');
    el.className = 'btn';
    const ic = document.createElement('div');
    ic.className = 'ic'; ic.innerHTML = iconFor(b.name);
    const lb = document.createElement('div');
    lb.className = 'lb'; lb.textContent = b.name;
    el.appendChild(ic); el.appendChild(lb);
    el.addEventListener('click', async () => {
      el.classList.remove('sent', 'errb');
      const res = await api('/api/send', {remote: current, name: b.name});
      if (res.ok) { el.classList.add('sent'); toast('Đã phát: ' + b.name, 'ok'); }
      else { el.classList.add('errb'); toast(res.msg, 'err'); }
      setTimeout(() => el.classList.remove('sent', 'errb'), 700);
    });
    grid.appendChild(el);
  });

  const list = document.getElementById('edit-list');
  list.innerHTML = '';
  if (!rm.buttons.length) {
    list.innerHTML = '<div class="empty">Chưa có nút nào — học nút ở form bên dưới.</div>';
  }
  rm.buttons.forEach((b, i) => {
    const row = document.createElement('div'); row.className = 'row';
    const ic = document.createElement('div');
    ic.className = 'ic'; ic.innerHTML = iconFor(b.name);
    const label = document.createElement('div');
    label.className = 'grow'; label.textContent = b.name;
    row.appendChild(ic); row.appendChild(label);
    const up = document.createElement('button'); up.textContent = '↑';
    up.disabled = i === 0;
    up.addEventListener('click', async () => {
      await api('/api/move', {remote: current, name: b.name, dir: -1});
      await refresh(); renderRemote();
    });
    const down = document.createElement('button'); down.textContent = '↓';
    down.disabled = i === rm.buttons.length - 1;
    down.addEventListener('click', async () => {
      await api('/api/move', {remote: current, name: b.name, dir: 1});
      await refresh(); renderRemote();
    });
    const ren = document.createElement('button'); ren.textContent = 'Đổi tên';
    ren.addEventListener('click', async () => {
      const nn = prompt('Tên mới cho nút:', b.name);
      if (!nn || !nn.trim() || nn.trim() === b.name) return;
      const res = await api('/api/rename_button',
        {remote: current, name: b.name, new_name: nn.trim()});
      toast(res.msg, res.ok ? 'ok' : 'err');
      await refresh(); renderRemote();
    });
    const del = document.createElement('button');
    del.className = 'danger'; del.textContent = 'Xóa';
    del.addEventListener('click', async () => {
      if (!confirm('Xóa nút "' + b.name + '"?')) return;
      const res = await api('/api/delete_button', {remote: current, name: b.name});
      toast(res.msg, res.ok ? 'ok' : 'err');
      await refresh(); renderRemote();
    });
    row.appendChild(up); row.appendChild(down);
    row.appendChild(ren); row.appendChild(del);
    list.appendChild(row);
  });

  const hsel = document.getElementById('remote-home-select');
  fillHomeSelect(hsel, rm.home || '');
  hsel.onchange = async () => {
    const res = await api('/api/set_home',
      {remote: current, home: hsel.value || null});
    toast(res.msg, res.ok ? 'ok' : 'err');
    await refresh(); renderRemote();
  };
}
document.getElementById('back-btn').addEventListener('click', async () => {
  await refresh(); showTab('ir');
});
document.getElementById('mode-btn').addEventListener('click', () => {
  editing = !editing; renderRemote();
});
document.getElementById('learn-btn').addEventListener('click', async () => {
  const name = document.getElementById('btn-name').value.trim();
  const freq = parseInt(document.getElementById('btn-freq').value, 10);
  if (!name) { toast('Nhập tên nút trước đã.', 'err'); return; }
  const btn = document.getElementById('learn-btn');
  btn.disabled = true; btn.classList.add('learning');
  btn.textContent = 'Đang chờ tín hiệu...';
  toast('Chĩa remote vào dongle và bấm nút "' + name + '" NGAY bây giờ!', '', true);
  const res = await api('/api/learn', {remote: current, name, freq});
  btn.disabled = false; btn.classList.remove('learning');
  btn.textContent = 'Bắt đầu học';
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { document.getElementById('btn-name').value = ''; await refresh(); renderRemote(); }
});
document.getElementById('rename-remote-btn').addEventListener('click', async () => {
  const nn = prompt('Tên mới cho remote:', current);
  if (!nn || !nn.trim() || nn.trim() === current) return;
  const res = await api('/api/rename_remote', {name: current, new_name: nn.trim()});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { current = nn.trim(); await refresh(); renderRemote(); }
});
document.getElementById('delete-remote-btn').addEventListener('click', async () => {
  if (!confirm('Xóa hẳn remote "' + current + '" và mọi nút trong đó?')) return;
  const res = await api('/api/delete_remote', {name: current});
  await refresh(); showTab('ir');
  toast(res.msg, res.ok ? 'ok' : 'err');
});

// ---------- TAB Nhà thông minh ----------
let pickerHome = null;  // nhà đang mở bảng "Thêm điều khiển"

function homeCard(name, count, deletable) {
  const card = document.createElement('div');
  card.className = 'card rcard';
  const ic = document.createElement('div');
  ic.className = 'ric'; ic.innerHTML = IC.home;
  const grow = document.createElement('div'); grow.className = 'grow';
  const nm = document.createElement('div');
  nm.className = 'rname'; nm.textContent = name;
  const ct = document.createElement('div');
  ct.className = 'rcount'; ct.textContent = count + ' remote / thiết bị';
  grow.appendChild(nm); grow.appendChild(ct);
  card.appendChild(ic); card.appendChild(grow);
  const view = document.createElement('button');
  view.className = 'primary'; view.textContent = 'Xem';
  view.addEventListener('click', () => {
    filterHome = deletable ? name : null;
    showTab('ir');
  });
  card.appendChild(view);
  if (deletable) {
    const add = document.createElement('button');
    add.textContent = pickerHome === name ? 'Đóng' : 'Thêm điều khiển';
    add.addEventListener('click', () => {
      pickerHome = (pickerHome === name) ? null : name;
      renderHomes();
      if (pickerHome) {
        const pk = document.getElementById('picker');
        if (pk) pk.scrollIntoView({behavior: 'smooth', block: 'nearest'});
      }
    });
    card.appendChild(add);
    const del = document.createElement('button');
    del.className = 'danger'; del.textContent = 'Xóa';
    del.addEventListener('click', async () => {
      if (!confirm('Xóa nhà "' + name + '"? Các remote trong nhà này sẽ thành "Chưa phân nhóm", không bị xóa.')) return;
      const res = await api('/api/delete_home', {name});
      toast(res.msg, res.ok ? 'ok' : 'err');
      if (pickerHome === name) pickerHome = null;
      await refresh(); renderHomes();
    });
    card.appendChild(del);
  }
  return card;
}

function renderPicker() {
  const panel = document.createElement('div');
  panel.className = 'card'; panel.id = 'picker';
  const title = document.createElement('div');
  title.style.cssText = 'font-weight:600; font-size:15.5px; margin-bottom:2px';
  title.textContent = 'Thêm điều khiển vào "' + pickerHome + '"';
  panel.appendChild(title);
  const note = document.createElement('div');
  note.className = 'sub'; note.style.margin = '0 0 10px';
  note.textContent = 'Chọn trong các điều khiển đã học. Mỗi điều khiển chỉ thuộc một nhà — đã ở nhà khác thì phải bỏ ra khỏi nhà đó trước.';
  panel.appendChild(note);
  if (!state.remotes.length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = 'Chưa có điều khiển nào — tạo và học remote ở tab Điều khiển IR trước.';
    panel.appendChild(d);
    return panel;
  }
  state.remotes.forEach(rm => {
    const row = document.createElement('div'); row.className = 'row';
    const ic = document.createElement('div');
    ic.className = 'ic'; ic.innerHTML = remoteIconFor(rm.name);
    const label = document.createElement('div');
    label.className = 'grow'; label.textContent = rm.name;
    row.appendChild(ic); row.appendChild(label);
    const mine = (rm.home || null) === pickerHome;
    if (mine) {
      const badge = document.createElement('span');
      badge.style.cssText = 'color:var(--ok); font-size:13px; white-space:nowrap';
      badge.textContent = 'Đang ở nhà này';
      const out = document.createElement('button');
      out.textContent = 'Bỏ ra';
      out.addEventListener('click', async () => {
        const res = await api('/api/set_home', {remote: rm.name, home: null});
        toast(res.msg, res.ok ? 'ok' : 'err');
        await refresh(); renderHomes();
      });
      row.appendChild(badge); row.appendChild(out);
    } else if (!rm.home) {
      const into = document.createElement('button');
      into.className = 'primary'; into.textContent = 'Thêm vào';
      into.addEventListener('click', async () => {
        const res = await api('/api/set_home', {remote: rm.name, home: pickerHome});
        toast(res.msg, res.ok ? 'ok' : 'err');
        await refresh(); renderHomes();
      });
      row.appendChild(into);
    } else {
      const tag = document.createElement('span');
      tag.style.cssText = 'color:var(--muted); font-size:13px; white-space:nowrap';
      tag.textContent = 'Đã thuộc "' + rm.home + '"';
      row.appendChild(tag);
    }
    panel.appendChild(row);
  });
  return panel;
}

function renderHomes() {
  const list = document.getElementById('home-list');
  list.innerHTML = '';
  if (pickerHome && !state.homes.includes(pickerHome)) pickerHome = null;
  if (!state.homes.length) {
    list.innerHTML = '<div class="empty">Chưa có nhà nào — thêm nhà đầu tiên ở form bên dưới.</div>';
  }
  state.homes.forEach(h => {
    const count = state.remotes.filter(r => (r.home || null) === h).length;
    list.appendChild(homeCard(h, count, true));
    if (pickerHome === h) list.appendChild(renderPicker());
  });
  const loose = state.remotes.filter(r => !r.home).length;
  if (loose) list.appendChild(homeCard('Chưa phân nhóm', loose, false));
}
document.getElementById('create-home-btn').addEventListener('click', async () => {
  const name = document.getElementById('new-home-name').value.trim();
  if (!name) { toast('Nhập tên nhà trước đã.', 'err'); return; }
  const res = await api('/api/create_home', {name});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) {
    document.getElementById('new-home-name').value = '';
    pickerHome = name;  // vừa tạo nhà xong thì mở luôn bảng thêm điều khiển
    await refresh(); renderHomes();
    const pk = document.getElementById('picker');
    if (pk) pk.scrollIntoView({behavior: 'smooth', block: 'nearest'});
  }
});

// ---------- TAB Cài đặt (các hàng sổ xuống kiểu accordion) ----------
const SETTING_ROWS = [
  {label: 'Ngôn ngữ - Language', act: 'lang'},
  {label: 'Câu hỏi', act: 'faq'},
  {label: 'Hướng dẫn sử dụng', act: 'guide'},
  {label: 'Cài đặt nâng cao', act: 'advanced'},
  {label: 'Cài đặt quyền riêng tư', act: 'privacy'},
  {label: 'Về ứng dụng này', act: 'about'}
];
const PANEL_HTML = {
  lang: '<p><b>Tiếng Việt</b> — đang sử dụng</p>' +
        '<p style="color:var(--muted)">English — sẽ bổ sung khi đóng gói app Windows.</p>',
  faq: '<p><b>Dongle không được phát hiện (trạng thái đỏ)?</b><br>' +
       'Cắm chặt dongle vào PC, kiểm tra đã ép WinUSB bằng Zadig cho "Smart IR Blaster" (045C:0132) chưa, đợi vài giây để trạng thái tự cập nhật.</p>' +
       '<p><b>Học lệnh mà dongle không bắt được?</b><br>' +
       'Chĩa remote thật thẳng vào mặt dongle, cách vài cm, bấm nút ngay khi bắt đầu học; tránh ánh nắng/đèn mạnh chiếu trực tiếp và kiểm tra pin remote.</p>' +
       '<p><b>Điện thoại mở không được trang điều khiển?</b><br>' +
       'Điện thoại và PC phải cùng một mạng Wi-Fi. Nếu Windows Firewall có hỏi, chọn cho phép Python trên mạng Private.</p>' +
       '<p><b>Phát lệnh mà thiết bị không phản hồi?</b><br>' +
       'Thử học lại nút đó và đặt dongle hướng thẳng về thiết bị, không bị che khuất. Một số thiết bị dùng sóng mang 56 kHz — chọn lại tần số lúc học.</p>' +
       '<p><b>Dữ liệu của tôi lưu ở đâu?</b><br>' +
       'Ngay trên PC, trong file remotes.json cạnh chương trình. Không tài khoản, không gửi đi đâu.</p>',
  advanced: '<p>Cổng máy chủ hiện tại: <b id="adv-port"></b></p>' +
            '<label>Đổi sang cổng khác (1024 – 65535)</label>' +
            '<div style="display:flex; gap:8px">' +
            '<input id="new-port" type="number" min="1024" max="65535" style="flex:1">' +
            '<button id="save-port-btn" style="white-space:nowrap">Kiểm tra &amp; lưu</button></div>' +
            '<div id="adv-port-msg" style="margin-top:8px; font-size:13.5px"></div>' +
            '<p style="margin-top:14px">Địa chỉ đang mở: <b id="adv-host"></b></p>' +
            '<p>Trạng thái dongle: <b id="adv-usb">đang kiểm tra...</b></p>' +
            '<p>Dữ liệu đã lưu: <b id="adv-count"></b></p>' +
            '<button id="adv-recheck">Kiểm tra lại trạng thái dongle</button>' +
            '<div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px">' +
            '<p>Bảo vệ truy cập: <b id="prot-status"></b></p>' +
            '<p style="color:var(--muted); font-size:13.5px">Khi bật, mở trang điều khiển ' +
            'phải có token. Nên bật nếu mạng Wi-Fi nhà có người ngoài dùng chung.</p>' +
            '<div id="prot-info" style="font-size:13.5px; word-break:break-all"></div>' +
            '<div style="display:flex; gap:8px; margin-top:8px">' +
            '<button id="prot-enable">Bật bảo vệ</button>' +
            '<button id="prot-disable" class="danger">Tắt bảo vệ</button></div></div>' +
            '<div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px">' +
            '<p>Mật khẩu đăng nhập: <b id="pw-status"></b></p>' +
            '<p style="color:var(--muted); font-size:13.5px">Đặt mật khẩu thì mở trang điều khiển phải đăng nhập — ' +
            'bắt buộc nên đặt trước khi mở cổng ra internet. Cũng đặt được ngay trên PC bằng lệnh: ' +
            'python web_remote.py --set-password</p>' +
            '<input id="pw-current" type="password" placeholder="Mật khẩu hiện tại (chưa đặt thì bỏ trống)" autocomplete="current-password">' +
            '<input id="pw-new" type="password" placeholder="Mật khẩu mới (ít nhất 6 ký tự)" autocomplete="new-password">' +
            '<div style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap">' +
            '<button id="pw-save">Lưu mật khẩu</button>' +
            '<button id="pw-clear" class="danger">Xóa mật khẩu</button>' +
            '<button id="logout-btn">Đăng xuất</button></div>' +
            '<div id="pw-msg" style="margin-top:8px; font-size:13.5px"></div></div>',
  privacy: '<p>Ứng dụng chạy hoàn toàn trên PC của bạn, trong mạng nhà của bạn: ' +
           'không cần tài khoản, không kết nối máy chủ bên ngoài, dữ liệu remote ' +
           'chỉ lưu trong file remotes.json trên PC.</p>' +
           '<p>Bạn đặt được mật khẩu đăng nhập trong mục Cài đặt nâng cao. ' +
           'Nếu mở cổng của ứng dụng ra internet thì bắt buộc đặt mật khẩu trước — ' +
           'và lưu ý dữ liệu truyền qua HTTP không được mã hóa.</p>'
};
const settingPanels = {};  // act -> {row, panel}

function closePanels() {
  Object.values(settingPanels).forEach(({row, panel}) => {
    panel.classList.add('hidden');
    row.classList.remove('open');
  });
}
function openPanel(act) {
  const item = settingPanels[act];
  if (!item) return;
  const willOpen = item.panel.classList.contains('hidden');
  closePanels();
  if (willOpen) {
    item.panel.classList.remove('hidden');
    item.row.classList.add('open');
  }
}
function fillSettingsDynamic() {
  const host = document.getElementById('adv-host');
  if (host) host.textContent = location.host;
  const curPort = location.port || '8765';
  const ap = document.getElementById('adv-port');
  if (ap) ap.textContent = curPort;
  const np = document.getElementById('new-port');
  if (np && !np.value) np.value = curPort;
  const cnt = document.getElementById('adv-count');
  if (cnt) {
    const nb = state.remotes.reduce((s, r) => s + r.buttons.length, 0);
    cnt.textContent = state.remotes.length + ' remote, ' + nb + ' nút, ' +
                      state.homes.length + ' nhà';
  }
  const pws = document.getElementById('pw-status');
  if (pws) pws.textContent = (state.settings && state.settings.pw_set) ? 'Đã đặt' : 'Chưa đặt';
  const ps = document.getElementById('prot-status');
  if (ps) {
    const tok = (state.settings && state.settings.token) || '';
    ps.textContent = tok ? 'Đang bật' : 'Đang tắt';
    const info = document.getElementById('prot-info');
    if (info) {
      if (tok) {
        let link = 'http://' + location.host + '/?t=' + tok;
        info.innerHTML = 'Link mở trên điện thoại: <b>' + link + '</b>' +
          ((location.hostname === '127.0.0.1' || location.hostname === 'localhost')
            ? '<br><span style="color:var(--muted)">Trong link đang là ' +
              '127.0.0.1 — thay bằng địa chỉ IP của PC trong mạng nhà khi mở trên điện thoại.</span>'
            : '');
      } else info.innerHTML = '';
    }
  }
}
function renderSettings() {
  const box = document.getElementById('settings-rows');
  box.innerHTML = '';
  SETTING_ROWS.forEach(r => {
    const row = document.createElement('div');
    row.className = 'srow';
    const g = document.createElement('div');
    g.className = 'grow'; g.textContent = r.label;
    const ch = document.createElement('div');
    ch.className = 'chev'; ch.innerHTML = IC.right;
    row.appendChild(g); row.appendChild(ch);
    let panel;
    if (r.act === 'guide') panel = document.getElementById('guide-box');
    else if (r.act === 'about') panel = document.getElementById('about-box');
    else {
      panel = document.createElement('div');
      panel.innerHTML = PANEL_HTML[r.act] || '';
    }
    panel.classList.add('card', 'guide', 'spanel', 'hidden');
    settingPanels[r.act] = {row, panel};
    row.addEventListener('click', () => openPanel(r.act));
    box.appendChild(row);
    box.appendChild(panel);
  });
  const rc = document.getElementById('adv-recheck');
  if (rc) rc.addEventListener('click', async () => {
    await pollUsb();
    toast('Đã kiểm tra lại trạng thái dongle.', 'ok');
  });
  const sp = document.getElementById('save-port-btn');
  if (sp) sp.addEventListener('click', async () => {
    const val = parseInt(document.getElementById('new-port').value, 10);
    const msg = document.getElementById('adv-port-msg');
    if (!val) { toast('Nhập số cổng trước đã.', 'err'); return; }
    sp.disabled = true;
    if (msg) { msg.textContent = 'Đang kiểm tra cổng ' + val + '...'; msg.style.color = ''; }
    const res = await api('/api/set_port', {port: val});
    sp.disabled = false;
    toast(res.msg, res.ok ? 'ok' : 'err');
    if (msg) {
      msg.textContent = res.msg;
      msg.style.color = res.ok ? 'var(--ok)' : 'var(--err)';
    }
  });
  const pe = document.getElementById('prot-enable');
  if (pe) pe.addEventListener('click', async () => {
    const res = await api('/api/set_token', {action: 'enable'});
    toast(res.msg, res.ok ? 'ok' : 'err');
    await refresh(); fillSettingsDynamic();
  });
  const pd = document.getElementById('prot-disable');
  if (pd) pd.addEventListener('click', async () => {
    if (!confirm('Tắt bảo vệ truy cập? Ai ở trong cùng mạng Wi-Fi cũng mở được trang điều khiển.')) return;
    const res = await api('/api/set_token', {action: 'disable'});
    toast(res.msg, res.ok ? 'ok' : 'err');
    await refresh(); fillSettingsDynamic();
  });
  const pwb = document.getElementById('pw-save');
  if (pwb) pwb.addEventListener('click', async () => {
    const cur = document.getElementById('pw-current').value;
    const nw = document.getElementById('pw-new').value;
    const msg = document.getElementById('pw-msg');
    const res = await api('/api/set_password', {current: cur, new: nw});
    toast(res.msg, res.ok ? 'ok' : 'err');
    if (msg) { msg.textContent = res.msg; msg.style.color = res.ok ? 'var(--ok)' : 'var(--err)'; }
    if (res.ok) {
      document.getElementById('pw-current').value = '';
      document.getElementById('pw-new').value = '';
      await refresh(); fillSettingsDynamic();
    }
  });
  const pwc = document.getElementById('pw-clear');
  if (pwc) pwc.addEventListener('click', async () => {
    const cur = document.getElementById('pw-current').value;
    if (!cur) { toast('Nhập mật khẩu hiện tại vào ô trên trước đã.', 'err'); return; }
    if (!confirm('Xóa mật khẩu đăng nhập? Sau khi xóa, ai mở được địa chỉ này cũng vào thẳng được.')) return;
    const res = await api('/api/set_password', {action: 'clear', current: cur});
    toast(res.msg, res.ok ? 'ok' : 'err');
    if (res.ok) { await refresh(); fillSettingsDynamic(); }
  });
  const lo = document.getElementById('logout-btn');
  if (lo) lo.addEventListener('click', () => { location.href = '/logout'; });
  document.querySelector('#support-tile .ic').innerHTML = IC.help;
  document.querySelector('#mail-tile .ic').innerHTML = IC.mail;
  document.getElementById('support-tile').addEventListener('click', () => {
    closePanels();
    const item = settingPanels['guide'];
    if (item) {
      item.panel.classList.remove('hidden');
      item.row.classList.add('open');
      item.row.scrollIntoView({behavior: 'smooth'});
    }
  });
  document.getElementById('mail-tile').addEventListener('click', () => {
    toast('Mục này đang phát triển — sẽ hoàn thiện khi đóng gói app Windows.', '');
  });
}

// ---------- TAB Tự động hoá: Macro & Hẹn giờ ----------
let currentMacro = null;
let schedDays = new Set();
const DAY_LABELS = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']; // T2 = 0 ... CN = 6
function todayStr() {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') +
         '-' + String(d.getDate()).padStart(2, '0');
}

function showAuto() {
  Object.values(VIEWS).forEach(id => document.getElementById(id).classList.add('hidden'));
  hideSubs();
  const v = document.getElementById('view-auto');
  v.classList.remove('hidden'); restartAnim(v);
  document.getElementById('usb-badge').classList.remove('hidden');
  renderAuto();
}
document.getElementById('auto-back-btn').addEventListener('click', () => showTab('smart'));
document.getElementById('auto-entry').addEventListener('click', () => showAuto());
document.querySelector('#auto-entry .chev').innerHTML = IC.right;

function getMacro(name) { return (state.macros || []).find(m => m.name === name); }
function stepLabel(st) {
  return st.type === 'delay' ? 'Chờ ' + st.seconds + ' giây'
                             : 'Phát: ' + st.remote + ' · ' + st.button;
}
function schedTargetLabel(s) {
  return s.kind === 'macro' ? 'Macro: ' + s.macro : s.remote + ' · ' + s.button;
}
function schedRepeatLabel(s) {
  if (s.once_date) return 'Một lần · ' + s.once_date;
  if (s.days && s.days.length === 7) return 'Hằng ngày';
  return (s.days || []).map(d => DAY_LABELS[d]).join(' ');
}
function renderAuto() {
  const ml = document.getElementById('macro-list');
  ml.innerHTML = '';
  if (!(state.macros || []).length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = 'Chưa có macro nào — tạo macro để chạy nhiều lệnh nối tiếp bằng một chạm.';
    ml.appendChild(d);
  }
  (state.macros || []).forEach(m => {
    const row = document.createElement('div');
    row.className = 'srow';
    const g = document.createElement('div');
    g.className = 'grow';
    const b = document.createElement('b'); b.textContent = m.name;
    const sub = document.createElement('div');
    sub.className = 'sub'; sub.style.margin = '2px 0 0';
    sub.textContent = m.steps.length + ' bước';
    g.appendChild(b); g.appendChild(sub);
    const run = document.createElement('button');
    run.textContent = 'Chạy';
    run.addEventListener('click', async () => {
      const res = await api('/api/run_macro', {name: m.name});
      toast(res.msg, res.ok ? 'ok' : 'err');
    });
    const edit = document.createElement('button');
    edit.textContent = 'Sửa';
    edit.addEventListener('click', () => showMacro(m.name));
    row.appendChild(g); row.appendChild(run); row.appendChild(edit);
    ml.appendChild(row);
  });
  const sl = document.getElementById('schedule-list');
  sl.innerHTML = '';
  if (!(state.schedules || []).length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = 'Chưa có hẹn giờ nào.';
    sl.appendChild(d);
  }
  (state.schedules || []).forEach(s => {
    const row = document.createElement('div');
    row.className = 'srow';
    const g = document.createElement('div');
    g.className = 'grow';
    const title = document.createElement('div');
    const tb = document.createElement('b');
    tb.style.fontSize = '17px'; tb.textContent = s.time + ' ';
    const tt = document.createElement('span');
    tt.textContent = schedTargetLabel(s);
    title.appendChild(tb); title.appendChild(tt);
    const sub = document.createElement('div');
    sub.className = 'sub'; sub.style.margin = '2px 0 0';
    sub.textContent = schedRepeatLabel(s) +
      (s.last_run ? ' · Đã chạy ' + s.last_run +
        (s.last_ok === true ? ' ✓' : s.last_ok === false ? ' ✗' : '') : '');
    g.appendChild(title); g.appendChild(sub);
    const tg = document.createElement('input');
    tg.type = 'checkbox'; tg.checked = !!s.enabled;
    tg.style.width = '26px'; tg.style.height = '26px'; tg.style.flex = 'none';
    tg.addEventListener('change', async () => {
      const res = await api('/api/toggle_schedule', {id: s.id, enabled: tg.checked});
      toast(res.msg, res.ok ? 'ok' : 'err');
      if (!res.ok) tg.checked = !tg.checked;
    });
    const del = document.createElement('button');
    del.className = 'danger'; del.textContent = 'Xóa';
    del.addEventListener('click', async () => {
      if (!confirm('Xóa hẹn giờ ' + s.time + ' — ' + schedTargetLabel(s) + '?')) return;
      const res = await api('/api/delete_schedule', {id: s.id});
      toast(res.msg, res.ok ? 'ok' : 'err');
      if (res.ok) { await refresh(); renderAuto(); }
    });
    row.appendChild(g); row.appendChild(tg); row.appendChild(del);
    sl.appendChild(row);
  });
}
document.getElementById('create-macro-btn').addEventListener('click', async () => {
  const name = document.getElementById('new-macro-name').value.trim();
  if (!name) { toast('Nhập tên macro trước đã.', 'err'); return; }
  const res = await api('/api/create_macro', {name});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) {
    document.getElementById('new-macro-name').value = '';
    await refresh(); showMacro(name);
  }
});
document.getElementById('add-schedule-btn').addEventListener('click', () => showScheduleNew());

// ---------- Màn hình sửa Macro ----------
function showMacro(name) {
  currentMacro = name;
  Object.values(VIEWS).forEach(id => document.getElementById(id).classList.add('hidden'));
  hideSubs();
  const v = document.getElementById('view-macro');
  v.classList.remove('hidden'); restartAnim(v);
  document.getElementById('usb-badge').classList.remove('hidden');
  renderMacroEditor();
}
function renderMacroEditor() {
  const m = getMacro(currentMacro);
  if (!m) { showAuto(); return; }
  document.getElementById('macro-title').textContent = m.name;
  document.getElementById('macro-sub').textContent =
    m.steps.length + ' bước — chạy theo thứ tự từ trên xuống';
  const box = document.getElementById('macro-steps');
  box.innerHTML = '';
  if (!m.steps.length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = 'Chưa có bước nào — thêm bước phát lệnh hoặc bước chờ ở dưới.';
    box.appendChild(d);
  }
  m.steps.forEach((st, i) => {
    const row = document.createElement('div');
    row.className = 'srow';
    const g = document.createElement('div');
    g.className = 'grow'; g.textContent = (i + 1) + '. ' + stepLabel(st);
    const up = document.createElement('button');
    up.textContent = '↑'; up.disabled = i === 0;
    up.addEventListener('click', () => macroMove(i, -1));
    const dn = document.createElement('button');
    dn.textContent = '↓'; dn.disabled = i === m.steps.length - 1;
    dn.addEventListener('click', () => macroMove(i, 1));
    const del = document.createElement('button');
    del.className = 'danger'; del.textContent = '✕';
    del.addEventListener('click', async () => {
      const res = await api('/api/macro_del_step', {macro: currentMacro, index: i});
      toast(res.msg, res.ok ? 'ok' : 'err');
      if (res.ok) { await refresh(); renderMacroEditor(); }
    });
    row.appendChild(g); row.appendChild(up); row.appendChild(dn); row.appendChild(del);
    box.appendChild(row);
  });
  fillStepSelects();
}
async function macroMove(i, dir) {
  const res = await api('/api/macro_move_step', {macro: currentMacro, index: i, dir});
  if (res.ok) { await refresh(); renderMacroEditor(); } else toast(res.msg, 'err');
}
function fillStepSelects() {
  const rs = document.getElementById('step-remote');
  const prev = rs.value;
  rs.innerHTML = '';
  state.remotes.forEach(r => {
    const o = document.createElement('option');
    o.value = r.name; o.textContent = r.name; rs.appendChild(o);
  });
  if (prev && getRemote(prev)) rs.value = prev;
  fillStepButtons();
}
function fillStepButtons() {
  const bs = document.getElementById('step-button');
  bs.innerHTML = '';
  const rm = getRemote(document.getElementById('step-remote').value);
  (rm ? rm.buttons : []).forEach(b => {
    const o = document.createElement('option');
    o.value = b.name; o.textContent = b.name; bs.appendChild(o);
  });
}
document.getElementById('step-remote').addEventListener('change', fillStepButtons);
document.getElementById('step-add-send').addEventListener('click', async () => {
  const remote = document.getElementById('step-remote').value;
  const button = document.getElementById('step-button').value;
  if (!remote || !button) { toast('Chưa có remote/nút nào để thêm.', 'err'); return; }
  const res = await api('/api/macro_add_step',
    {macro: currentMacro, step: {type: 'send', remote, button}});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); renderMacroEditor(); }
});
document.getElementById('step-add-delay').addEventListener('click', async () => {
  const sec = parseFloat(document.getElementById('step-delay').value);
  if (!sec) { toast('Nhập số giây chờ trước đã.', 'err'); return; }
  const res = await api('/api/macro_add_step',
    {macro: currentMacro, step: {type: 'delay', seconds: sec}});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); renderMacroEditor(); }
});
document.getElementById('macro-back-btn').addEventListener('click', () => showAuto());
document.getElementById('macro-run-btn').addEventListener('click', async () => {
  const res = await api('/api/run_macro', {name: currentMacro});
  toast(res.msg, res.ok ? 'ok' : 'err');
});
document.getElementById('macro-rename-btn').addEventListener('click', async () => {
  const nn = prompt('Tên mới cho macro:', currentMacro);
  if (!nn || !nn.trim() || nn.trim() === currentMacro) return;
  const res = await api('/api/rename_macro', {name: currentMacro, new_name: nn.trim()});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { currentMacro = nn.trim(); await refresh(); renderMacroEditor(); }
});
document.getElementById('macro-delete-btn').addEventListener('click', async () => {
  if (!confirm('Xóa macro "' + currentMacro + '"? Các hẹn giờ trỏ vào macro này cũng bị xóa.')) return;
  const res = await api('/api/delete_macro', {name: currentMacro});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); showAuto(); }
});

// ---------- Màn hình thêm Hẹn giờ ----------
function showScheduleNew() {
  Object.values(VIEWS).forEach(id => document.getElementById(id).classList.add('hidden'));
  hideSubs();
  const v = document.getElementById('view-schedule');
  v.classList.remove('hidden'); restartAnim(v);
  document.getElementById('usb-badge').classList.remove('hidden');
  document.getElementById('sched-kind').value = 'button';
  document.getElementById('sched-button-pick').classList.remove('hidden');
  document.getElementById('sched-macro-pick').classList.add('hidden');
  document.getElementById('sched-repeat').value = 'once';
  document.getElementById('sched-days').classList.add('hidden');
  document.getElementById('sched-date-row').classList.remove('hidden');
  const di = document.getElementById('sched-date');
  di.min = todayStr(); di.value = todayStr();
  fillScheduleSelects();
  schedDays = new Set([0, 1, 2, 3, 4]);
  const days = document.getElementById('sched-days');
  days.innerHTML = '';
  DAY_LABELS.forEach((lb, d) => {
    const c = document.createElement('button');
    c.type = 'button';
    c.className = 'dchip' + (schedDays.has(d) ? ' on' : '');
    c.textContent = lb;
    c.addEventListener('click', () => {
      if (schedDays.has(d)) schedDays.delete(d); else schedDays.add(d);
      c.classList.toggle('on', schedDays.has(d));
    });
    days.appendChild(c);
  });
}
function fillScheduleSelects() {
  const rs = document.getElementById('sched-remote');
  rs.innerHTML = '';
  state.remotes.forEach(r => {
    const o = document.createElement('option');
    o.value = r.name; o.textContent = r.name; rs.appendChild(o);
  });
  fillScheduleButtons();
  const ms = document.getElementById('sched-macro');
  ms.innerHTML = '';
  (state.macros || []).forEach(m => {
    const o = document.createElement('option');
    o.value = m.name; o.textContent = m.name; ms.appendChild(o);
  });
}
function fillScheduleButtons() {
  const bs = document.getElementById('sched-button');
  bs.innerHTML = '';
  const rm = getRemote(document.getElementById('sched-remote').value);
  (rm ? rm.buttons : []).forEach(b => {
    const o = document.createElement('option');
    o.value = b.name; o.textContent = b.name; bs.appendChild(o);
  });
}
document.getElementById('sched-remote').addEventListener('change', fillScheduleButtons);
document.getElementById('sched-kind').addEventListener('change', e => {
  const isBtn = e.target.value === 'button';
  document.getElementById('sched-button-pick').classList.toggle('hidden', !isBtn);
  document.getElementById('sched-macro-pick').classList.toggle('hidden', isBtn);
});
document.getElementById('sched-repeat').addEventListener('change', e => {
  document.getElementById('sched-days').classList.toggle('hidden',
    e.target.value !== 'custom');
  document.getElementById('sched-date-row').classList.toggle('hidden',
    e.target.value !== 'once');
});
document.getElementById('sched-back-btn').addEventListener('click', () => showAuto());
document.getElementById('sched-save-btn').addEventListener('click', async () => {
  const kind = document.getElementById('sched-kind').value;
  const time = document.getElementById('sched-time').value;
  const repeat = document.getElementById('sched-repeat').value;
  if (!time) { toast('Chọn giờ hẹn trước đã.', 'err'); return; }
  const body = {kind, time, repeat, days: [...schedDays]};
  if (repeat === 'once') {
    body.date = document.getElementById('sched-date').value;
    if (body.date && new Date(body.date + 'T' + time) <= new Date()) {
      toast('Không đặt lịch vào quá khứ được — chọn ngày giờ trong tương lai.', 'err');
      return;
    }
  }
  if (kind === 'button') {
    body.remote = document.getElementById('sched-remote').value;
    body.button = document.getElementById('sched-button').value;
    if (!body.remote || !body.button) {
      toast('Chưa có remote/nút nào để hẹn.', 'err'); return;
    }
  } else {
    body.macro = document.getElementById('sched-macro').value;
    if (!body.macro) {
      toast('Chưa có macro nào để hẹn — tạo macro trước đã.', 'err'); return;
    }
  }
  const res = await api('/api/create_schedule', body);
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); showAuto(); }
});

// ---------- Trạng thái USB (tự kiểm tra mỗi 3 giây) ----------
async function pollUsb() {
  const badge = document.getElementById('usb-badge');
  const txt = document.getElementById('usb-text');
  const bar = document.getElementById('usb-bar');
  const barTxt = document.getElementById('usb-bar-text');
  const about = document.getElementById('about-usb');
  try {
    const r = await fetch('/api/usb_status');
    const s = await r.json();
    badge.className = 'usb-badge ' + s.state +
      (currentTab === 'ir' && !current ? ' hidden' : '');
    bar.className = 'usb-bar ' + s.state;
    if (s.state === 'connected') {
      txt.textContent = 'USB: Đã kết nối';
      barTxt.textContent = 'Trạng thái: Đã phát hiện thiết bị';
      about.textContent = s.msg;
    } else if (s.state === 'disconnected') {
      txt.textContent = 'USB: Không có kết nối';
      barTxt.textContent = 'Trạng thái: Chưa phát hiện thiết bị';
      about.textContent = 'Chưa cắm dongle';
    } else {
      txt.textContent = 'USB: ' + s.msg;
      barTxt.textContent = 'Trạng thái: ' + s.msg;
      about.textContent = s.msg;
    }
    const adv = document.getElementById('adv-usb');
    if (adv) adv.textContent = about.textContent;
    badge.title = s.msg || '';
  } catch (e) {
    badge.className = 'usb-badge error' + (currentTab === 'ir' && !current ? ' hidden' : '');
    txt.textContent = 'USB: Không kiểm tra được';
    bar.className = 'usb-bar disconnected';
    barTxt.textContent = 'Trạng thái: Không kiểm tra được thiết bị';
  }
}
setInterval(pollUsb, 3000);

// ---------- Chủ đề sáng / tối (lưu trên trình duyệt của từng máy) ----------
function applyTheme(t) {
  document.documentElement.setAttribute('data-theme', t);
  try { localStorage.setItem('ir-theme', t); } catch (e) {}
  const tc = document.querySelector('meta[name="theme-color"]');
  if (tc) tc.setAttribute('content', t === 'light' ? '#f8faff' : '#0d1020');
  const btn = document.getElementById('theme-btn');
  if (btn) btn.innerHTML = t === 'light' ? IC.moon : IC.sun;
  const st = document.getElementById('theme-state');
  if (st) st.textContent = t === 'light' ? 'Sáng' : 'Tối';
}
let fxBusy = false;
function toggleThemeFx(srcEl) {
  if (fxBusy) return;
  const goingLight =
    document.documentElement.getAttribute('data-theme') !== 'light';
  if (window.matchMedia &&
      matchMedia('(prefers-reduced-motion: reduce)').matches) {
    applyTheme(goingLight ? 'light' : 'dark');
    return;
  }
  // Tâm hiệu ứng = vị trí phần tử vừa bấm (nút mặt trời, hoặc chữ
  // Sáng/Tối ở cuối hàng Chủ đề trong Cài đặt)
  let x = innerWidth - 44, y = 40;
  if (srcEl) {
    const t = srcEl.querySelector('b') || srcEl;
    const r = t.getBoundingClientRect();
    x = r.left + r.width / 2;
    y = r.top + r.height / 2;
  }
  const R = Math.hypot(Math.max(x, innerWidth - x),
                       Math.max(y, innerHeight - y)) + 30;
  const fx = document.createElement('div');
  fx.className = 'theme-fx';
  fxBusy = true;
  if (goingLight) {
    // Mặt trời bung ra từ nút: đĩa nắng lớn dần + quạt tia xoay,
    // lớp sáng lan theo vòng tròn phủ kín màn hình
    const rays = document.createElement('div');
    rays.className = 'fx-rays';
    rays.style.left = x + 'px'; rays.style.top = y + 'px';
    rays.style.width = rays.style.height = (R * 2.3) + 'px';
    const sun = document.createElement('div');
    sun.className = 'fx-sun';
    sun.style.left = x + 'px'; sun.style.top = y + 'px';
    sun.style.width = sun.style.height = (R * 1.15) + 'px';
    fx.appendChild(rays); fx.appendChild(sun);
    fx.style.clipPath = 'circle(0px at ' + x + 'px ' + y + 'px)';
    document.body.appendChild(fx);
    sun.animate(
      [{ transform: 'translate(-50%,-50%) scale(.25)', opacity: .9 },
       { transform: 'translate(-50%,-50%) scale(1)', opacity: 1 }],
      { duration: 950, easing: 'ease-out', fill: 'forwards' });
    requestAnimationFrame(() => requestAnimationFrame(() => {
      fx.style.transition = 'clip-path .95s cubic-bezier(.22,.75,.3,1)';
      fx.style.clipPath = 'circle(' + R + 'px at ' + x + 'px ' + y + 'px)';
    }));
    setTimeout(() => { applyTheme('light'); fx.remove(); fxBusy = false; },
               990);
  } else {
    // Ánh sáng toàn màn hình thu hẹp dần về phía nút, cuối cùng
    // chỉ còn lại một vầng trăng nhỏ loé lên rồi tắt
    applyTheme('dark');
    fx.style.clipPath = 'circle(' + R + 'px at ' + x + 'px ' + y + 'px)';
    document.body.appendChild(fx);
    requestAnimationFrame(() => requestAnimationFrame(() => {
      fx.style.transition = 'clip-path .85s cubic-bezier(.55,.06,.68,.4)';
      fx.style.clipPath = 'circle(0px at ' + x + 'px ' + y + 'px)';
    }));
    setTimeout(() => { fx.remove(); moonFlash(x, y); fxBusy = false; }, 890);
  }
}
function moonFlash(x, y) {
  const m = document.createElement('div');
  m.className = 'fx-moonflash';
  m.style.left = x + 'px'; m.style.top = y + 'px';
  m.innerHTML = IC.moon;
  document.body.appendChild(m);
  m.animate(
    [{ opacity: 0, transform: 'scale(.5)' },
     { opacity: 1, transform: 'scale(1.12)', offset: .35 },
     { opacity: 0, transform: 'scale(1)' }],
    { duration: 900, easing: 'ease-out' });
  setTimeout(() => m.remove(), 920);
}
document.getElementById('theme-btn').addEventListener(
  'click', e => toggleThemeFx(e.currentTarget));
document.getElementById('theme-row').addEventListener(
  'click', e => toggleThemeFx(e.currentTarget));
applyTheme(document.documentElement.getAttribute('data-theme') || 'dark');

// Đăng ký service worker để đủ điều kiện ghim như PWA (không cache gì)
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js').catch(() => {});
}

(async () => { await refresh(); renderSettings(); showTab('ir'); pollUsb(); })();
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# PWA: manifest, service worker và icon (để ghim lên màn hình chính
# điện thoại như một app thật)
# ---------------------------------------------------------------------------

MANIFEST_JSON = """{
  "name": "IR Remote — Điều khiển hồng ngoại",
  "short_name": "IR Remote",
  "start_url": "/",
  "scope": "/",
  "display": "standalone",
  "background_color": "#0d1020",
  "theme_color": "#0d1020",
  "icons": [
    {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png",
     "purpose": "maskable"}
  ]
}"""

# Service worker tối thiểu để app đủ điều kiện "cài đặt" như PWA.
# Cố ý KHÔNG cache gì: mọi request đi thẳng ra mạng để giao diện và
# dữ liệu luôn mới, không bao giờ bị kẹt bản cũ trong máy.
SW_JS = """// IR Remote - service worker (network-only, khong cache)
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => self.clients.claim());
self.addEventListener('fetch', e => { e.respondWith(fetch(e.request)); });
"""


def _png_chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


_icon_cache = {}


def make_icon(size):
    """Vẽ icon app (nền navy, chấm đỏ + sóng IR xanh như logo) thành
    PNG bằng thư viện chuẩn — chấm và cung sóng có viền mềm chống răng cưa."""
    if size in _icon_cache:
        return _icon_cache[size]
    cx, cy = size * 0.30, size * 0.70
    dot_r = size * 0.085
    arcs = (size * 0.17, size * 0.28, size * 0.39)
    arc_hw = size * 0.026  # nửa bề dày nét sóng
    rows = []
    for y in range(size):
        t = y / max(1, size - 1)
        br = int(24 + (13 - 24) * t)
        bg = int(28 + (16 - 28) * t)
        bb = int(54 + (32 - 54) * t)
        row = bytearray()
        for x in range(size):
            r, g, b = br, bg, bb
            dx, dy = x - cx, y - cy
            if -0.11 * size < dx < 0.45 * size and -0.45 * size < dy < 0.11 * size:
                d = math.hypot(dx, dy)
                ang = math.degrees(math.atan2(-dy, dx))  # 90 = lên, 0 = phải
                if 8 <= ang <= 82:
                    for rad in arcs:
                        dd = abs(d - rad)
                        if dd < arc_hw:
                            a = 1 - dd / arc_hw
                            r = int(r + (0 - r) * a)
                            g = int(g + (194 - g) * a)
                            b = int(b + (255 - b) * a)
                if d < dot_r + 1.5:
                    a = max(0.0, min(1.0, (dot_r - d) / 1.5 + 0.5))
                    r = int(r + (255 - r) * a)
                    g = int(g + (84 - g) * a)
                    b = int(b + (112 - b) * a)
            row += bytes((r, g, b))
        rows.append(b"\x00" + bytes(row))
    png = (b"\x89PNG\r\n\x1a\n" +
           _png_chunk(b"IHDR",
                      struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
           _png_chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) +
           _png_chunk(b"IEND", b""))
    _icon_cache[size] = png
    return png


# ---------------------------------------------------------------------------
# Mật khẩu đăng nhập (người dùng tự chọn)
# - Chỉ lưu dạng băm PBKDF2 trong settings["pw"] của remotes.json,
#   không bao giờ lưu hay gửi mật khẩu gốc.
# - Cookie phiên là chuỗi "hết hạn + chữ ký HMAC" tính theo chính bản băm,
#   nên đổi mật khẩu là mọi phiên cũ tự hết hiệu lực, server không phải
#   lưu danh sách phiên.
# - Sai mật khẩu 5 lần liên tiếp từ một IP: khóa IP đó 5 phút.
# ---------------------------------------------------------------------------
PW_ITERATIONS = 200_000
SESSION_DAYS = 30
_login_fails = {}          # ip -> [số lần sai, mốc hết khóa]
_login_lock = threading.Lock()


def pw_hash(password):
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt,
                             PW_ITERATIONS)
    return f"pbkdf2${PW_ITERATIONS}${salt.hex()}${dk.hex()}"


def pw_verify(password, stored):
    try:
        algo, iters, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                 bytes.fromhex(salt_hex), int(iters))
        return hmac.compare_digest(dk.hex(), hash_hex)
    except (ValueError, AttributeError):
        return False


def get_pw_hash():
    try:
        return load_data().get("settings", {}).get("pw") or ""
    except Exception:
        return ""


def make_session_value(pw_stored):
    exp = int(time.time()) + SESSION_DAYS * 86400
    sig = hmac.new(pw_stored.encode("utf-8"), str(exp).encode("utf-8"),
                   hashlib.sha256).hexdigest()
    return f"{exp}.{sig}"


def session_value_valid(value, pw_stored):
    try:
        exp_s, sig = value.split(".", 1)
        exp = int(exp_s)
    except (ValueError, AttributeError):
        return False
    if exp < int(time.time()):
        return False
    expect = hmac.new(pw_stored.encode("utf-8"), str(exp).encode("utf-8"),
                      hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, expect)


def login_locked_seconds(ip):
    with _login_lock:
        _count, until = _login_fails.get(ip, (0, 0))
        left = int(until - time.time())
        return left if left > 0 else 0


def login_failed(ip):
    with _login_lock:
        count, _until = _login_fails.get(ip, (0, 0))
        count += 1
        if count >= 5:
            _login_fails[ip] = (0, time.time() + 300)
        else:
            _login_fails[ip] = (count, 0)


def login_succeeded(ip):
    with _login_lock:
        _login_fails.pop(ip, None)


def is_private_ip(ip):
    """True nếu là địa chỉ máy này / mạng LAN nhà (không phải internet)."""
    if ip in ("127.0.0.1", "::1", "localhost"):
        return True
    parts = ip.split(".")
    if len(parts) == 4:
        try:
            a, b = int(parts[0]), int(parts[1])
        except ValueError:
            return False
        return (a == 10 or (a == 172 and 16 <= b <= 31)
                or (a == 192 and b == 168) or (a == 169 and b == 254))
    return ip.startswith("fe80:") or ip.startswith("fd")


LOGIN_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IR Remote — Đăng nhập</title>
<style>
  body { font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
         background: #12142a; color: #f2f3fa; margin: 0;
         min-height: 100vh; display: flex; align-items: center;
         justify-content: center; padding: 20px; box-sizing: border-box; }
  .box { width: 100%; max-width: 360px; background: rgba(255,255,255,.06);
         border: 1px solid rgba(255,255,255,.12); border-radius: 18px;
         padding: 22px; }
  h1 { font-size: 19px; margin: 0 0 6px; }
  p { color: #9aa0c3; font-size: 14px; line-height: 1.5; }
  .err { color: #ff7b7b; min-height: 20px; }
  input { width: 100%; box-sizing: border-box; font-size: 16px; padding: 11px;
          border-radius: 12px; border: 1px solid rgba(255,255,255,.2);
          background: rgba(255,255,255,.07); color: #fff; margin: 10px 0; }
  button { width: 100%; font-size: 16px; padding: 12px; border: none;
           border-radius: 12px; color: #fff; font-weight: 600;
           background: linear-gradient(135deg, #6a5cff, #00c2ff); }
  details { margin-top: 14px; }
  summary { color: #9aa0c3; font-size: 13.5px; cursor: pointer; }
</style>
</head>
<body>
<div class="box">
  <h1>IR Remote — Đăng nhập</h1>
  <p>Nhập mật khẩu để vào trang điều khiển.</p>
  <p class="err">__ERR__</p>
  <form method="post" action="/login">
    <input name="pw" type="password" placeholder="Mật khẩu"
           autocomplete="current-password" autofocus>
    <button type="submit">Đăng nhập</button>
  </form>
  <details>
    <summary>Hoặc mở bằng token truy cập</summary>
    <input id="tok" type="password" placeholder="Token truy cập" autocomplete="off">
    <button id="go" type="button">Vào bằng token</button>
  </details>
</div>
<script>
document.getElementById('go').addEventListener('click', function () {
  const v = document.getElementById('tok').value.trim();
  if (v) location.href = '/?t=' + encodeURIComponent(v);
});
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# HTTP server
# ---------------------------------------------------------------------------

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
        elif path == "/manifest.webmanifest":
            # Manifest và icon không chứa dữ liệu gì nhạy cảm — cho
            # phép tải không cần đăng nhập để điện thoại ghim app được
            # kể cả khi đang bật token bảo vệ.
            self._raw(MANIFEST_JSON.encode("utf-8"),
                      "application/manifest+json; charset=utf-8")
        elif path == "/sw.js":
            self._raw(SW_JS.encode("utf-8"),
                      "text/javascript; charset=utf-8")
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
            self._json(st)
        elif path == "/api/usb_status":
            if not self._authorized():
                self._json({"ok": False, "msg": "Chưa đăng nhập."}, 401)
                return
            self._json(check_usb())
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

        elif self.path == "/api/set_port":
            try:
                port = int(p.get("port"))
            except (TypeError, ValueError):
                port = -1
            if not (1024 <= port <= 65535):
                self._json({"ok": False,
                            "msg": "Cổng không hợp lệ — nhập số từ 1024 đến 65535."})
            elif port == SERVER_PORT:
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
            kind = p.get("kind")
            t = p.get("time") or ""
            try:
                due = datetime.strptime(t, "%H:%M")
                time_ok = True
            except (ValueError, TypeError):
                time_ok = False
            target_ok = True
            sch = {"kind": kind, "time": t, "enabled": True,
                   "last_run": None, "last_ok": None}
            if kind == "button":
                sch["remote"] = p.get("remote") or ""
                sch["button"] = p.get("button") or ""
                target_ok = bool(lookup_button(data, sch["remote"],
                                             sch["button"]))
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
                            d = datetime.strptime(date_str,
                                                  "%Y-%m-%d").date()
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
                self._json({"ok": False, "msg": "Giờ hẹn không hợp lệ."})
            elif date_err:
                self._json({"ok": False, "msg": date_err})
            elif not target_ok:
                self._json({"ok": False,
                            "msg": "Nút/macro đã chọn không còn tồn tại."})
            elif repeat == "custom" and not sch["days"]:
                self._json({"ok": False,
                            "msg": "Chọn ít nhất một thứ trong tuần."})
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
                            "msg": f"Đã thêm hẹn giờ {t} ({when})."})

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


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def cli_password():
    """Xử lý --set-password / --clear-password. Trả về True nếu đã xử lý."""
    if "--set-password" in sys.argv:
        import getpass
        print("Đặt mật khẩu đăng nhập cho web remote.")
        print("(Mật khẩu chỉ lưu dạng băm trong remotes.json, không lưu gốc.)")
        pw1 = getpass.getpass("Mật khẩu mới (ít nhất 6 ký tự): ")
        if len(pw1) < 6:
            print("Mật khẩu quá ngắn — cần ít nhất 6 ký tự. Chưa lưu gì.")
            return True
        pw2 = getpass.getpass("Nhập lại mật khẩu: ")
        if pw1 != pw2:
            print("Hai lần nhập không khớp. Chưa lưu gì.")
            return True
        data = load_data()
        data.setdefault("settings", {})["pw"] = pw_hash(pw1)
        save_data(data)
        print("Đã lưu mật khẩu. Khởi động lại web remote để áp dụng —")
        print("từ giờ mở trang điều khiển sẽ phải đăng nhập.")
        return True
    if "--clear-password" in sys.argv:
        data = load_data()
        if data.get("settings", {}).get("pw"):
            data["settings"]["pw"] = ""
            save_data(data)
            print("Đã xóa mật khẩu đăng nhập.")
        else:
            print("Chưa có mật khẩu nào để xóa.")
        return True
    return False


def main():
    global SERVER_PORT
    if cli_password():
        return
    if not os.path.exists(DRIVER):
        print("LỖI: Không thấy ocrustar.py trong thư mục này.")
        print("Hãy đặt web_remote.py cùng thư mục với ocrustar.py rồi chạy lại.")
        sys.exit(1)
    SERVER_PORT = get_saved_port()
    try:
        server = ThreadingHTTPServer(("0.0.0.0", SERVER_PORT), Handler)
    except OSError:
        print(f"LỖI: Cổng {SERVER_PORT} đang bị ứng dụng khác chiếm, "
              "không mở được web remote.")
        print("Cách xử lý: tắt ứng dụng đang dùng cổng đó, hoặc mở file "
              "remotes.json sửa số trong \"port\" thành một cổng khác "
              "(ví dụ 8877) rồi chạy lại.")
        sys.exit(1)
    print("=" * 56)
    print("  Web remote IR đang chạy.")
    print(f"  Mở trên điện thoại (cùng Wi-Fi với PC):  http://{lan_ip()}:{SERVER_PORT}")
    print(f"  Mở trên PC này:                          http://127.0.0.1:{SERVER_PORT}")
    try:
        settings = load_data().get("settings", {})
        if settings.get("pw"):
            print("  Đăng nhập bằng mật khẩu: ĐANG BẬT.")
        elif settings.get("token"):
            print("  Bảo vệ truy cập: ĐANG BẬT — điện thoại mở lần đầu bằng")
            print("  link có ?t=<token> (xem trong Cài đặt nâng cao).")
        else:
            print("  LƯU Ý: chưa đặt mật khẩu/token — ai mở được địa chỉ")
            print("  này cũng điều khiển được. Đặt mật khẩu bằng lệnh:")
            print("      python web_remote.py --set-password")
    except Exception:
        pass
    threading.Thread(target=scheduler_loop, daemon=True).start()
    print("  Bấm Ctrl+C để tắt.")
    print("=" * 56)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã tắt web remote.")


if __name__ == "__main__":
    main()
