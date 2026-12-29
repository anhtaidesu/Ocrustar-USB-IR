"""
ir_model.py — Tầng Model của web remote IR.

Chứa toàn bộ dữ liệu và logic: đọc/ghi remotes.json, kiểm tra dữ liệu,
gọi driver ocrustar.py (học/phát IR), macro, hẹn giờ, kiểm tra USB,
mật khẩu/token bảo vệ. Không phụ thuộc vào tầng View hay Controller.
"""

import hashlib
import hmac
import json
import os
import queue
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta


PORT = 8765

SERVER_PORT = PORT  # cổng thực tế đang chạy, main() sẽ cập nhật


# Khi đóng gói thành EXE (PyInstaller), dữ liệu (remotes.json) nằm cạnh
# file EXE, còn ocrustar.py được gói bên trong EXE (thư mục tạm _MEIPASS);
# chạy bằng Python thường thì cả hai nằm cạnh file .py này.
if getattr(sys, "frozen", False):
    SCRIPT_DIR = os.path.dirname(os.path.abspath(sys.executable))

    def _extract_driver():
        """
        Chép ocrustar.py đóng gói trong EXE ra thư mục .ir_driver cạnh
        EXE và chạy bản chép đó. KHÔNG chạy trực tiếp bản trong
        _MEIPASS: thư mục đó chứa các file .pyd của Python 3.12 (vd
        _ctypes.pyd), mà Python hệ thống (3.15) khi chạy driver sẽ thấy
        thư mục chứa script là sys.path[0] và nạp nhầm _ctypes bản 3.12
        → ImportError "Module use of python312.dll conflicts".
        """
        src = os.path.join(getattr(sys, "_MEIPASS", SCRIPT_DIR),
                           "ocrustar.py")
        dst = os.path.join(SCRIPT_DIR, ".ir_driver", "ocrustar.py")
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(src, "rb") as f:
                data = f.read()
            old = None
            if os.path.exists(dst):
                with open(dst, "rb") as f:
                    old = f.read()
            if old != data:
                with open(dst, "wb") as f:
                    f.write(data)
            return dst
        except Exception:
            return src

    DRIVER = _extract_driver()
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    DRIVER = os.path.join(SCRIPT_DIR, "ocrustar.py")

DATA_FILE = os.path.join(SCRIPT_DIR, "remotes.json")
# --- Phiên bản phát hành ---
# Bản phát hành chính thức đầu tiên: v1.0.0 (trước đó là các bản thử
# nghiệm exe-thu-nghiem). Tăng số này mỗi khi xuất bản release mới.
APP_VERSION = "1.6.0"
APP_AUTHOR = "Anh Tài (anhtaidesu)"


def _read_build():
    """Số build do GitHub Actions ghi vào build_info.txt khi đóng gói
    EXE (chính là số thứ tự lần chạy workflow). Chạy bằng Python thường
    hoặc khi không có file thì là 'dev'."""
    for base in (SCRIPT_DIR, getattr(sys, "_MEIPASS", "")):
        if not base:
            continue
        try:
            with open(os.path.join(base, "build_info.txt"),
                      encoding="utf-8") as f:
                v = f.read().strip()
                if v:
                    return v
        except Exception:
            pass
    return "dev"


APP_BUILD = _read_build()

USB_LOCK = threading.Lock()  # dongle chỉ phục vụ 1 lệnh tại 1 thời điểm

LEARN_MARKER = "Captured signal (paste this into --send-raw):"

DATA_LOCK = threading.RLock()  # khóa mọi lần đọc/ghi remotes.json

NAME_MAX = 60                       # độ dài tối đa của tên nhà / remote / nút

FREQ_MIN, FREQ_MAX = 20000, 60000   # khoảng tần số sóng mang hợp lệ (Hz)

TIMING_COUNT_MAX = 2000             # số giá trị timing tối đa trong 1 lệnh

# Bản EXE chạy dạng cửa sổ (không console): tiến trình Python con sẽ làm
# lóe một khung đen mỗi lần được gọi nếu không ẩn cửa sổ của nó đi.
_NO_WINDOW = ({"creationflags": subprocess.CREATE_NO_WINDOW}
              if os.name == "nt" and hasattr(subprocess, "CREATE_NO_WINDOW")
              else {})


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
    out = {"name": name, "freq": freq, "timings": b["timings"]}
    pos = b.get("pos")
    if isinstance(pos, dict):
        x, y = pos.get("x"), pos.get("y")
        if (isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 3
                and isinstance(y, int) and not isinstance(y, bool)
                and 0 <= y <= 99):
            out["pos"] = {"x": x, "y": y}
    w = b.get("w") if (isinstance(b.get("w"), int)
                       and not isinstance(b.get("w"), bool)
                       and 1 <= b.get("w") <= 4) else 1
    hh = b.get("h") if (isinstance(b.get("h"), int)
                        and not isinstance(b.get("h"), bool)
                        and 1 <= b.get("h") <= 4) else 1
    if (w, hh) != (1, 1):
        out["w"], out["h"] = w, hh
    if b.get("shape") in ("circle", "pill"):
        out["shape"] = b["shape"]
    return out


CLUSTER_DIRS = ("up", "down", "left", "right", "center")


def _clean_cluster(c, btn_names):
    """
    Chuẩn hóa một cụm điều hướng (vòng khuyết tâm: 4 hướng + nút giữa).
    Tên nút gắn vào phải tồn tại trong remote, không thì để trống.
    """
    if not isinstance(c, dict):
        return None
    cid = c.get("id")
    if not isinstance(cid, str) or not cid or len(cid) > 40:
        return None
    x, y = c.get("x"), c.get("y")
    if not (isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 3):
        return None
    if not (isinstance(y, int) and not isinstance(y, bool) and 0 <= y <= 99):
        return None
    size = c.get("size")
    if size not in (2, 3):
        size = 3
    if x + size > 4:
        return None
    out = {"id": cid, "x": x, "y": y, "size": size}
    for d in CLUSTER_DIRS:
        nm = c.get(d)
        out[d] = nm if isinstance(nm, str) and nm in btn_names else None
    return out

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


def _clean_slot(s, btn_names):
    """Chuẩn hóa một ô nút (slot) đã đặt trên mặt remote."""
    if not isinstance(s, dict):
        return None
    sid = s.get("id")
    if not isinstance(sid, str) or not sid or len(sid) > 40:
        return None
    x, y = s.get("x"), s.get("y")
    if not (isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 3):
        return None
    if not (isinstance(y, int) and not isinstance(y, bool) and 0 <= y <= 99):
        return None
    out = {"id": sid, "x": x, "y": y}
    btn = s.get("btn")
    out["btn"] = btn if isinstance(btn, str) and btn in btn_names else None
    w = s.get("w") if (isinstance(s.get("w"), int)
                       and not isinstance(s.get("w"), bool)
                       and 1 <= s.get("w") <= 4) else 1
    hh = s.get("h") if (isinstance(s.get("h"), int)
                        and not isinstance(s.get("h"), bool)
                        and 1 <= s.get("h") <= 4) else 1
    if (w, hh) != (1, 1):
        out["w"], out["h"] = w, hh
    if s.get("shape") in ("circle", "pill"):
        out["shape"] = s["shape"]
    return out


def _legacy_slots(buttons, clusters):
    """
    Sinh slots từ dữ liệu v1.4 trở về trước (chưa có slots): nút có
    pos thì giữ vị trí, nút còn lại xếp lần lượt — đúng như giao diện
    cũ vẫn hiển thị, để nâng cấp không làm mất nút nào khỏi màn hình.
    """
    taken = []

    def free(r):
        if r["x"] + r["w"] > 4:
            return False
        return all(not (r["x"] < t["x"] + t["w"] and t["x"] < r["x"] + r["w"]
                        and r["y"] < t["y"] + t["h"]
                        and t["y"] < r["y"] + r["h"]) for t in taken)

    for c in clusters:
        taken.append({"x": c["x"], "y": c["y"],
                      "w": c["size"], "h": c["size"]})
    slots = []

    def add(b, r):
        s = {"id": f"lg{len(slots)}", "btn": b["name"],
             "x": r["x"], "y": r["y"]}
        if (r["w"], r["h"]) != (1, 1):
            s["w"], s["h"] = r["w"], r["h"]
        if b.get("shape"):
            s["shape"] = b["shape"]
        slots.append(s)
        taken.append(r)

    rest = []
    for b in buttons:
        if b.get("pos"):
            r = {"x": b["pos"]["x"], "y": b["pos"]["y"],
                 "w": b.get("w", 1), "h": b.get("h", 1)}
            if free(r):
                add(b, r)
                continue
        rest.append(b)
    for b in rest:
        w, h = b.get("w", 1), b.get("h", 1)
        placed = False
        y = 0
        while not placed:
            for x in range(0, 4 - w + 1):
                r = {"x": x, "y": y, "w": w, "h": h}
                if free(r):
                    add(b, r)
                    placed = True
                    break
            y += 1
    return slots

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
        btn_names = {b["name"] for b in buttons}
        clusters, seen_c = [], set()
        for c in r.get("clusters") or []:
            cc = _clean_cluster(c, btn_names)
            if cc and cc["id"] not in seen_c:
                seen_c.add(cc["id"])
                clusters.append(cc)
        if "slots" in r:
            slots, seen_s = [], set()
            for s in r.get("slots") or []:
                cs = _clean_slot(s, btn_names)
                if cs and cs["id"] not in seen_s:
                    seen_s.add(cs["id"])
                    slots.append(cs)
        else:
            slots = _legacy_slots(buttons, clusters)
            for b in buttons:
                b.pop("pos", None)
                b.pop("w", None)
                b.pop("h", None)
                b.pop("shape", None)
        remotes.append({"name": name, "home": home, "buttons": buttons,
                        "clusters": clusters, "slots": slots})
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

def _clean_env():
    """
    Môi trường sạch để gọi Python hệ thống từ trong bản EXE. EXE đóng gói
    kèm Python riêng (3.12) và để lại biến PYTHONHOME/PYTHONPATH + thư mục
    bundle trong PATH; Python trên máy (3.15) mà thừa hưởng chúng sẽ nạp
    nhầm DLL python312.dll và báo 'conflicts with this version of Python'.
    """
    env = os.environ.copy()
    for key in ("PYTHONHOME", "PYTHONPATH", "PYTHONEXECUTABLE"):
        env.pop(key, None)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass and env.get("PATH"):
        parts = [p for p in env["PATH"].split(os.pathsep)
                 if os.path.normcase(p) != os.path.normcase(meipass)]
        env["PATH"] = os.pathsep.join(parts)
    return env


def _python_exe():
    """Python dùng để chạy driver. Khi đóng gói EXE, sys.executable là
    chính file EXE nên phải dùng Python đã cài trên máy; bình thường dùng
    chính Python đang chạy web remote."""
    if getattr(sys, "frozen", False):
        return shutil.which("python") or shutil.which("py") or "python"
    return sys.executable


def run_driver(args, timeout):
    """Chạy ocrustar.py, trả về (ok, stdout)."""
    if not os.path.exists(DRIVER):
        return False, ("Không thấy ocrustar.py — hãy đặt web_remote.py "
                       "cùng thư mục với ocrustar.py.")
    try:
        proc = subprocess.run(
            [_python_exe(), DRIVER] + args,
            capture_output=True, text=True, errors="replace",
            timeout=timeout, cwd=SCRIPT_DIR, env=_clean_env(),
            **_NO_WINDOW,
        )
    except subprocess.TimeoutExpired:
        return False, "Quá thời gian chờ driver."
    out = proc.stdout or ""
    if proc.returncode != 0:
        tail = _short_tail(out + "\n" + (proc.stderr or ""))
        return False, "Driver báo lỗi: " + tail
    return True, out


# ---------------------------------------------------------------------------
# Tiến trình driver thường trực (worker)
#
# Trước đây mỗi lần bấm nút là một lần khởi động Python + driver mới:
# nạp pyusb/libusb, quét PID, mở dongle, bắt tay lại từ đầu — chậm
# khoảng 1 giây và thỉnh thoảng hụt mã xác nhận (ACK) vì driver cũ chỉ
# đọc phản hồi đúng 1 lần trong 200ms, trong khi dongle có thể trả lời
# muộn hơn (phát xong tín hiệu dài mới đáp) → thiết bị vẫn hưởng ứng
# nhưng app báo "dongle không xác nhận".
#
# Worker giữ một tiến trình Python hệ thống sống lâu, dongle mở sẵn và
# đã bắt tay; mỗi lệnh chỉ ghi frame rồi chờ ACK tối đa 2 giây (đọc lặp
# tới khi thấy mã FA/FF). Worker chết/treo/không kết nối được thì tự
# quay về cách cũ (chạy ocrustar.py một lần) cho lệnh đó.
# ---------------------------------------------------------------------------

_WORKER_SCRIPT = r"""
import json
import os
import sys
import time

# Kênh giao thức là stdout gốc; mọi print của driver chuyển sang stderr
# để không làm hỏng giao thức JSON từng dòng.
_proto = os.fdopen(os.dup(1), "w", encoding="utf-8", buffering=1)
sys.stdout = sys.stderr

_driver_path = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(_driver_path)))


def reply(obj):
    _proto.write(json.dumps(obj) + "\n")
    _proto.flush()


try:
    import ocrustar
except SystemExit:
    reply({"ok": False, "err": "driver thiếu thư viện pyusb/libusb-package"})
    sys.exit(1)
except Exception as e:
    reply({"ok": False, "err": "không nạp được driver: %s" % e})
    sys.exit(1)

_dev = ocrustar.OcrustarDevice()
_ready = False


def ensure():
    global _ready
    if _ready:
        return True
    try:
        if _dev.connect() and _dev.handshake():
            _ready = True
            return True
    except Exception:
        pass
    _ready = False
    return False


def drop():
    global _ready
    _ready = False
    try:
        _dev.close()
    except Exception:
        pass


def do_send(timings_str, freq):
    # Trả về: chuỗi ACK / False (đã ghi frame, không thấy ACK) /
    # None (ghi USB thất bại, frame chưa tới dongle)
    timings = [int(x) for x in timings_str.split(",") if x.strip()]
    frames = ocrustar.encode_ir(freq, timings, _dev.device_type)
    try:
        _dev._flush()
    except Exception:
        pass
    for frame in frames:
        if not _dev._write(frame):
            return None
        time.sleep(0.002)
    deadline = time.time() + 2.0
    while time.time() < deadline:
        resp = _dev._read(200)
        if resp and resp[:4] in (b"\xff\xff\xff\xff", b"\xfa\xfa\xfa\xfa"):
            return " ".join("%02X" % b for b in resp)
    return False


while True:
    line = sys.stdin.readline()
    if not line:
        break
    line = line.strip()
    if not line:
        continue
    try:
        req = json.loads(line)
    except Exception:
        continue
    cmd = req.get("cmd")
    try:
        if cmd == "quit":
            break
        elif cmd == "ping":
            reply({"ok": True, "ready": ensure()})
        elif cmd == "send":
            if not ensure():
                reply({"ok": False, "err": "không kết nối được dongle"})
                continue
            freq = int(req.get("freq") or 38000)
            r = do_send(req["timings"], freq)
            if r is None:
                # Frame chưa tới dongle: kết nối lại, phát lại 1 lần
                drop()
                if ensure():
                    r = do_send(req["timings"], freq)
            if r is None:
                drop()
                reply({"ok": False, "err": "ghi USB thất bại"})
            elif r is False:
                reply({"ok": False, "err": "noack"})
            else:
                reply({"ok": True, "ack": r})
        elif cmd == "learn":
            if not ensure():
                reply({"ok": False, "err": "không kết nối được dongle"})
                continue
            timings = _dev.learn(timeout=20)
            if timings:
                reply({"ok": True,
                       "timings": ",".join(str(v) for v in timings)})
            else:
                reply({"ok": False, "err": "nosignal"})
        else:
            reply({"ok": False, "err": "lệnh lạ"})
    except Exception as e:
        drop()
        reply({"ok": False, "err": str(e)})
"""

_worker = {"proc": None, "queue": None, "err": []}


def _worker_start():
    proc = subprocess.Popen(
        [_python_exe(), "-u", "-c", _WORKER_SCRIPT, DRIVER],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, errors="replace", bufsize=1,
        cwd=SCRIPT_DIR, env=_clean_env(), **_NO_WINDOW)
    q = queue.Queue()

    def _reader():
        try:
            for line in proc.stdout:
                q.put(line)
        except Exception:
            pass
        q.put(None)

    err_lines = []

    def _drain_err():
        try:
            for line in proc.stderr:
                err_lines.append(line.rstrip())
                del err_lines[:-20]
        except Exception:
            pass

    threading.Thread(target=_reader, daemon=True).start()
    threading.Thread(target=_drain_err, daemon=True).start()
    _worker.update(proc=proc, queue=q, err=err_lines)
    return proc


def _worker_stop():
    proc = _worker.get("proc")
    _worker.update(proc=None, queue=None, err=[])
    if proc is not None:
        try:
            proc.stdin.write('{"cmd": "quit"}\n')
            proc.stdin.flush()
        except Exception:
            pass
        try:
            proc.terminate()
        except Exception:
            pass


def _worker_cmd(req, timeout):
    """
    Gửi một lệnh cho worker thường trực, trả về dict phản hồi, hoặc
    None nếu worker không dùng được (caller tự fallback cách cũ).
    Phải gọi trong USB_LOCK để các lệnh không chồng nhau.
    """
    if not os.path.exists(DRIVER):
        return None
    proc = _worker.get("proc")
    if proc is None or proc.poll() is not None:
        try:
            proc = _worker_start()
        except Exception:
            return None
    try:
        proc.stdin.write(json.dumps(req) + "\n")
        proc.stdin.flush()
    except Exception:
        _worker_stop()
        return None
    try:
        line = _worker["queue"].get(timeout=timeout)
    except queue.Empty:
        _worker_stop()  # worker treo: giết đi, lần sau khởi động lại
        return None
    if line is None:
        _worker_stop()
        return None
    try:
        return json.loads(line)
    except Exception:
        _worker_stop()
        return None


def warm_worker():
    """
    Khởi động worker + bắt tay dongle ở nền khi server bắt đầu, để lần
    bấm đầu tiên cũng nhanh. Dongle chưa cắm cũng không sao: worker ở
    lại và tự kết nối khi có lệnh.
    """
    def _go():
        with USB_LOCK:
            _worker_cmd({"cmd": "ping"}, timeout=15)

    threading.Thread(target=_go, daemon=True).start()

def driver_learn():
    """Học 1 nút. Trả về (ok, timings_str hoặc thông báo lỗi)."""
    with USB_LOCK:
        res = _worker_cmd({"cmd": "learn"}, timeout=35)
        if res is not None and res.get("ok") \
                and valid_timings(res.get("timings") or ""):
            return True, res["timings"]
        if res is not None and res.get("err") == "nosignal":
            return False, ("Không bắt được tín hiệu nào. Kiểm tra: remote "
                           "chĩa thẳng vào dongle, bấm nút ngay khi bắt "
                           "đầu học, pin remote còn tốt.")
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
        res = _worker_cmd({"cmd": "send", "timings": timings,
                           "freq": freq}, timeout=15)
        if res is not None and res.get("ok"):
            return True, "Đã phát — dongle đã xác nhận."
        if res is not None and res.get("err") == "noack":
            # Frame đã ghi xuống dongle nhưng không thấy ACK trong 2s.
            # Không phát lại (tránh bật/tắt trùng), báo đúng sự thật.
            return False, ("Dongle không xác nhận đã phát. Kiểm tra dongle "
                           "còn cắm, cáp chắc chắn rồi thử lại.")
        # Worker không dùng được hoặc frame chưa phát: cách cũ.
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

# ---------- Kênh sự kiện (thông báo khi hẹn giờ chạy) ----------
# Server-Sent Events cho trình duyệt + callback cho GUI Windows.
EVENT_SUBS = []
EVENT_CALLBACKS = []
_EVENT_LOCK = threading.Lock()
_event_seq = [0]


def subscribe_events():
    q = queue.Queue(maxsize=50)
    with _EVENT_LOCK:
        EVENT_SUBS.append(q)
    return q


def unsubscribe_events(q):
    with _EVENT_LOCK:
        if q in EVENT_SUBS:
            EVENT_SUBS.remove(q)


def publish_event(evt):
    with _EVENT_LOCK:
        _event_seq[0] += 1
        evt = dict(evt, id=_event_seq[0])
        subs = list(EVENT_SUBS)
        cbs = list(EVENT_CALLBACKS)
    for q in subs:
        try:
            q.put_nowait(evt)
        except Exception:
            pass
    for cb in cbs:
        try:
            cb(evt)
        except Exception:
            pass


def _sched_label(sch):
    if sch.get("kind") == "macro":
        return "Macro: " + str(sch.get("macro", ""))
    return "{} · {}".format(sch.get("remote", ""), sch.get("button", ""))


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
    label = _sched_label(sch)
    if sch.get("kind") == "macro":
        # Macro có thể chạy lâu (có bước chờ) — báo ngay khi bắt đầu,
        # vì lệnh đầu tiên phát ra ngay lúc này.
        publish_event({"type": "schedule", "phase": "start",
                       "time": sch["time"], "target": label,
                       "ok": None, "ts": time.time()})
    ok, _msg = _fire_schedule(sch)
    data = load_data()
    for s2 in data["schedules"]:
        if s2["id"] == sch["id"]:
            s2["last_ok"] = ok
    save_data(data)
    # Báo ngay khi lệnh vừa phát xong — trình duyệt/GUI nhận <0.5 giây.
    publish_event({"type": "schedule", "phase": "done",
                   "time": sch["time"], "target": label,
                   "ok": bool(ok), "ts": time.time()})

def scheduler_loop():
    """Mỗi 5 giây: hẹn giờ nào đến hạn thì phát (trong luồng riêng)."""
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
        time.sleep(5)

USB_VID = 0x045C  # ELKSMART

USB_PIDS = [0x02AA, 0x0132, 0x014A, 0x0134, 0x0195,
            0x0184, 0x0130, 0x0189, 0x018F, 0x0131, 0x0133]

_usb_fb_cache = {"t": 0.0, "res": None}


def _check_usb_via_system_python():
    """
    Dự phòng cho check_usb khi Python hiện tại không có pyusb (điển
    hình là bản EXE đóng gói): hỏi chính Python hệ thống — Python sẽ
    chạy driver — qua _DIAG_SCRIPT. Lưu đệm 8 giây để nhịp poll 3-5
    giây không spawn tiến trình liên tục.
    """
    now = time.time()
    if _usb_fb_cache["res"] is not None and now - _usb_fb_cache["t"] < 8:
        return _usb_fb_cache["res"]
    res = {"state": "error", "msg": "Không kiểm tra được USB"}
    try:
        exe = _python_exe()
        proc = subprocess.run([exe, "-c", _DIAG_SCRIPT],
                              capture_output=True, text=True,
                              errors="replace", timeout=15, cwd=SCRIPT_DIR,
                              env=_clean_env(), **_NO_WINDOW)
        info = None
        for line in (proc.stdout or "").splitlines():
            if line.startswith("DIAG:"):
                try:
                    info = json.loads(line[5:])
                except Exception:
                    info = None
        if info and info.get("pyusb") and info.get("backend"):
            pids = info.get("pids") or []
            known = [p for p in pids if p in USB_PIDS]
            if known:
                res = {"state": "connected",
                       "msg": f"Đã kết nối dongle (PID {known[0]:04X})"}
            elif pids:
                res = {"state": "connected",
                       "msg": "Đã kết nối thiết bị ELKSMART",
                       "pid": f"{pids[0]:04X}"}
            else:
                res = {"state": "disconnected", "msg": "Chưa cắm dongle"}
    except Exception:
        pass
    _usb_fb_cache.update(t=now, res=res)
    return res


def check_usb():
    """
    Kiểm tra dongle có đang cắm vào PC không. Chỉ liệt kê thiết bị USB,
    không mở dongle nên không ảnh hưởng tới driver.
    Trả về {"state": "connected" | "disconnected" | "error", "msg": ...}
    """
    try:
        import usb.core
    except ImportError:
        return _check_usb_via_system_python()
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
        return _check_usb_via_system_python()
    for d in devs:
        if d.idProduct in USB_PIDS:
            return {"state": "connected",
                    "msg": f"Đã kết nối dongle (PID {d.idProduct:04X})"}
    if devs:
        return {"state": "connected",
                "msg": "Đã kết nối thiết bị ELKSMART",
                "pid": f"{devs[0].idProduct:04X}"}
    return {"state": "disconnected", "msg": "Chưa cắm dongle"}


_DIAG_SCRIPT = r'''
import json
out = {"pyusb": False, "backend": False, "pids": [], "error": ""}
try:
    import usb.core
    out["pyusb"] = True
except Exception as e:
    out["error"] = "import usb: " + str(e)
if out["pyusb"]:
    backend = None
    try:
        import libusb_package
        backend = libusb_package.get_libusb1_backend()
    except Exception:
        backend = None
    try:
        devs = list(usb.core.find(find_all=True, idVendor=0x045C,
                                  backend=backend))
        out["backend"] = True
        out["pids"] = [d.idProduct for d in devs]
    except Exception as e:
        out["error"] = "find: " + str(e)
print("DIAG:" + json.dumps(out))
'''


_DIAG_MSGS = {
    "vi": {
        "no_python": "Không tìm thấy Python trên máy — bản EXE cần Python "
                     "để chạy driver. Hãy cài Python từ python.org, nhớ "
                     "tick 'Add to PATH'.",
        "python": "Python: {exe}",
        "run_fail": "Không chạy được Python: {err}",
        "unreadable": "Không đọc được kết quả kiểm tra từ Python.",
        "no_pyusb": "Chưa cài pyusb — chạy lệnh: "
                    "pip install pyusb libusb-package",
        "pyusb_ok": "pyusb: đã cài",
        "libusb_fail": "libusb chưa sẵn sàng ({err}) — thử cài lại: "
                       "pip install libusb-package",
        "libusb_ok": "libusb: OK",
        "dongle_ok": "Dongle: đã nhận (PID {pid}) — sẵn sàng phát/học IR.",
        "unknown_pid": "Thấy thiết bị ELKSMART nhưng PID lạ ({pids}) — "
                       "có thể là bản dongle khác.",
        "no_dongle": "Chưa thấy dongle: kiểm tra cáp/cổng USB; mở Device "
                     "Manager — nếu báo lỗi Problem 28 thì cài WinUSB "
                     "bằng Zadig cho thiết bị VID 045C rồi cắm lại.",
    },
    "en": {
        "no_python": "Python not found on this PC — the EXE needs Python "
                     "to run the driver. Install Python from python.org "
                     "and tick 'Add to PATH'.",
        "python": "Python: {exe}",
        "run_fail": "Could not run Python: {err}",
        "unreadable": "Could not read the check result from Python.",
        "no_pyusb": "pyusb is not installed — run: "
                    "pip install pyusb libusb-package",
        "pyusb_ok": "pyusb: installed",
        "libusb_fail": "libusb is not ready ({err}) — try reinstalling: "
                       "pip install libusb-package",
        "libusb_ok": "libusb: OK",
        "dongle_ok": "Dongle: detected (PID {pid}) — ready to send/learn IR.",
        "unknown_pid": "Found an ELKSMART device but with an unknown PID "
                       "({pids}) — it may be a different dongle model.",
        "no_dongle": "Dongle not found: check the cable/USB port; open "
                     "Device Manager — if it shows Problem 28, install "
                     "WinUSB with Zadig for the VID 045C device and plug "
                     "it in again.",
    },
}


def diagnose_usb(lang="vi"):
    """
    Kiểm tra chuỗi driver bằng chính Python hệ thống (Python sẽ chạy
    ocrustar.py): có Python không, có pyusb/libusb không, dongle có được
    nhận không. Trả về (ok, [(đạt?, dòng mô tả), ...]) để GUI hiển thị.
    lang: "vi" hoặc "en" — ngôn ngữ của các dòng mô tả.
    """
    M = _DIAG_MSGS.get(lang, _DIAG_MSGS["vi"])
    steps = []
    if getattr(sys, "frozen", False) and not shutil.which("python") \
            and not shutil.which("py"):
        steps.append((False, M["no_python"]))
        return False, steps
    exe = _python_exe()
    steps.append((True, M["python"].format(exe=exe)))
    try:
        proc = subprocess.run([exe, "-c", _DIAG_SCRIPT],
                              capture_output=True, text=True,
                              errors="replace", timeout=20, cwd=SCRIPT_DIR,
                              env=_clean_env(), **_NO_WINDOW)
    except Exception as e:
        steps.append((False, M["run_fail"].format(err=e)))
        return False, steps
    info = None
    for line in (proc.stdout or "").splitlines():
        if line.startswith("DIAG:"):
            try:
                info = json.loads(line[5:])
            except Exception:
                info = None
    if info is None:
        steps.append((False, M["unreadable"]))
        return False, steps
    if not info.get("pyusb"):
        steps.append((False, M["no_pyusb"]))
        return False, steps
    steps.append((True, M["pyusb_ok"]))
    if not info.get("backend"):
        steps.append((False, M["libusb_fail"].format(
            err=info.get("error") or "?")))
        return False, steps
    steps.append((True, M["libusb_ok"]))
    pids = info.get("pids") or []
    known = [p for p in pids if p in USB_PIDS]
    if known:
        steps.append((True, M["dongle_ok"].format(
            pid=format(known[0], "04X"))))
        return True, steps
    if pids:
        steps.append((False, M["unknown_pid"].format(
            pids=", ".join(format(p, "04X") for p in pids))))
        return False, steps
    steps.append((False, M["no_dongle"]))
    return False, steps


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

def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"
