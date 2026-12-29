"""
ir_gui.py — Cửa sổ điều khiển trên PC cho web remote IR (dùng cho bản EXE).

Giao diện tối đồng bộ với trang web, hỗ trợ 2 ngôn ngữ Việt / English
(chọn ở góc phải trên, lựa chọn được lưu trong remotes.json). Hiện trạng
thái dongle USB (tự kiểm tra mỗi 5 giây), nút kiểm tra sâu driver/libusb,
nút bật/tắt server web, mở giao diện web trong trình duyệt, đặt/đổi mật
khẩu đăng nhập, mở thư mục dữ liệu và nhật ký hoạt động. Dùng tkinter
(có sẵn trong Python). Server web vẫn là Handler ở ir_handlers, chạy
trong luồng riêng khi bấm Bật server.
"""

import io
import os
import sys
import queue
import threading
import time
import tkinter as tk
import webbrowser
from http.server import ThreadingHTTPServer
from tkinter import messagebox, simpledialog

import ir_model
from ir_handlers import Handler
from ir_model import (APP_BUILD, APP_VERSION, DRIVER, SCRIPT_DIR,
                      diagnose_usb, get_saved_port, lan_ip, load_data,
                      pw_hash, save_data, scheduler_loop, warm_worker)

POLL_MS = 5000

# --- Bảng màu (đồng bộ giao diện web) ---
BG = "#0d1020"
CARD = "#171b36"
BORDER = "#2a3060"
TEXT = "#eef0ff"
MUTED = "#9aa3c7"
ACCENT = "#22d3ee"
ACCENT_FG = "#06202b"
BTN_BG = "#232850"
BTN_HOVER = "#2f3670"
GREEN = "#2ee6a8"
RED = "#ff5d73"
LOG_BG = "#0a0c1a"
BAR_BG = "#080a16"

def _set_win_startup(enabled):
    """Đăng ký / hủy IRWebRemote ở khóa Run (HKCU) của Windows."""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE)
        try:
            if enabled:
                winreg.SetValueEx(key, "IRWebRemote", 0, winreg.REG_SZ,
                                  '"' + sys.executable + '"')
            else:
                try:
                    winreg.DeleteValue(key, "IRWebRemote")
                except FileNotFoundError:
                    pass
        finally:
            winreg.CloseKey(key)
        return True
    except Exception:
        return False


STRINGS = {
    "vi": {
        "win_title": "IR Web Remote — Điều khiển hồng ngoại",
        "subtitle": "Dongle Ocrustar EKX5S-T · điều khiển từ iPhone qua web",
        "usb_box": " Dongle USB ",
        "usb_checking": "Đang kiểm tra USB...",
        "usb_ok": "USB: Đã nhận dongle — sẵn sàng",
        "usb_bad": "USB: Chưa nhận dongle / driver",
        "btn_check": "Kiểm tra driver / libusb",
        "server_box": " Server web ",
        "server_on": "Server: ĐANG CHẠY",
        "server_off": "Server: đang tắt",
        "addr": "Điện thoại (cùng Wi-Fi): {url1}\nTrên PC này:  {url2}",
        "btn_start": "Bật server",
        "btn_stop": "Tắt server",
        "btn_web": "Mở giao diện web",
        "tools_box": " Công cụ ",
        "btn_pw": "Đặt / đổi mật khẩu",
        "btn_dir": "Mở thư mục dữ liệu",
        "autostart": "Tự bật server khi mở app",
        "winstart": "Khởi động cùng Windows (bản EXE)",
        "log_winstart": "Khởi động cùng Windows: {state}",
        "winstart_exe_only": "Khởi động cùng Windows chỉ áp dụng cho bản EXE.",
        "log_label": "Nhật ký",
        "ready": "Sẵn sàng",
        "log_open": "App đã mở. Bấm 'Bật server' để bắt đầu (hoặc tick "
                    "'Tự bật server khi mở app' cho lần sau).",
        "log_usb_in": "USB: dongle đã được cắm vào.",
        "log_usb_out": "USB: dongle đã bị rút / mất kết nối.",
        "log_checking": "Đang kiểm tra driver / libusb...",
        "log_check_ok": "Kiểm tra driver xong: mọi thứ OK.",
        "log_check_bad": "Kiểm tra driver xong: còn vấn đề — xem dòng "
                         "✗ ở trên.",
        "log_started": "Server đã bật tại cổng {port}.",
        "log_stopped": "Đã tắt server.",
        "log_pw_on": "Đăng nhập bằng mật khẩu: đang bật.",
        "log_token_on": "Bảo vệ bằng token: đang bật.",
        "log_pw_off": "LƯU Ý: chưa đặt mật khẩu/token — nên đặt mật khẩu "
                      "ở mục Công cụ.",
        "log_pw_saved": "Đã lưu mật khẩu đăng nhập (áp dụng ngay, không "
                        "cần khởi động lại).",
        "log_autostart": "Tự bật server khi mở app: {state}",
        "on": "BẬT",
        "off": "TẮT",
        "log_busy": "LỖI: cổng {port} đang bị ứng dụng khác chiếm.",
        "err_busy_title": "Cổng bận",
        "err_busy": "Cổng {port} đang bị ứng dụng khác dùng. Hãy tắt ứng "
                    "dụng đó, hoặc đổi cổng trong Cài đặt của giao diện "
                    "web rồi bật lại.",
        "log_driver_missing": "LỖI: không thấy driver ocrustar.py.",
        "err_driver_title": "Thiếu driver",
        "err_driver": "Không thấy ocrustar.py. Bản chạy bằng Python cần "
                      "đặt các file cùng thư mục với ocrustar.py; bản "
                      "EXE đã gói sẵn driver.",
        "dlg_pw_title": "Đặt mật khẩu",
        "dlg_pw_new": "Mật khẩu mới (ít nhất 6 ký tự):",
        "dlg_pw_again": "Nhập lại mật khẩu:",
        "dlg_short_title": "Mật khẩu ngắn",
        "dlg_short": "Cần ít nhất 6 ký tự. Chưa lưu gì.",
        "dlg_mismatch_title": "Không khớp",
        "dlg_mismatch": "Hai lần nhập không khớp. Chưa lưu gì.",
        "dlg_done_title": "Xong",
        "dlg_done": "Đã đặt mật khẩu đăng nhập.",
        "version_line": "Phiên bản {ver} · build {build} · "
                        "Tác giả: Anh Tài (anhtaidesu)",
        "tray_chk": "Chạy nền: đóng cửa sổ thì thu xuống khay hệ thống",
        "log_tray_on": "Chạy nền (khay hệ thống): {state}",
        "log_tray_hide": "Đã thu app xuống khay hệ thống — app vẫn chạy "
                         "nền, bấm icon ở khay để mở lại.",
        "log_tray_missing": "Bản này chưa dùng được khay hệ thống "
                            "(thiếu thư viện {lib}: {detail}).",
        "exit_title": "Server vẫn đang chạy",
        "exit_warn": "Server web vẫn đang chạy. Nếu thoát hẳn, điện "
                     "thoại sẽ không điều khiển được nữa.\n\nBạn muốn "
                     "thu app xuống khay hệ thống (chạy nền, server vẫn "
                     "chạy), hay tắt server rồi thoát hẳn?",
        "exit_btn_tray": "Thu xuống khay",
        "exit_btn_quit": "Tắt server & thoát",
        "exit_btn_cancel": "Hủy",
        "tray_open": "Mở cửa sổ",
        "tray_start": "Bật server",
        "tray_stop": "Tắt server",
        "tray_quit": "Thoát (tắt server)",
        "tray_tip": "IR Web Remote vẫn đang chạy nền. Bấm đúp icon "
                    "khay để mở lại cửa sổ.",
        "sched_start": "Hẹn giờ {time}: bắt đầu chạy {target}",
        "sched_done": "Hẹn giờ {time} đã chạy: {target} — thành công",
        "sched_fail": "Hẹn giờ {time} đã chạy: {target} — THẤT BẠI",
    },
    "en": {
        "win_title": "IR Web Remote — Infrared control",
        "subtitle": "Ocrustar EKX5S-T dongle · control from iPhone via web",
        "usb_box": " USB dongle ",
        "usb_checking": "Checking USB...",
        "usb_ok": "USB: Dongle detected — ready",
        "usb_bad": "USB: Dongle / driver not detected",
        "btn_check": "Check driver / libusb",
        "server_box": " Web server ",
        "server_on": "Server: RUNNING",
        "server_off": "Server: off",
        "addr": "Phone (same Wi-Fi):  {url1}\nOn this PC:  {url2}",
        "btn_start": "Start server",
        "btn_stop": "Stop server",
        "btn_web": "Open web UI",
        "tools_box": " Tools ",
        "btn_pw": "Set / change password",
        "btn_dir": "Open data folder",
        "autostart": "Start server automatically when the app opens",
        "winstart": "Start with Windows (EXE build)",
        "log_winstart": "Start with Windows: {state}",
        "winstart_exe_only": "Start with Windows only applies to the EXE build.",
        "log_label": "Activity log",
        "ready": "Ready",
        "log_open": "App opened. Press 'Start server' to begin (or tick "
                    "auto-start for next time).",
        "log_usb_in": "USB: dongle plugged in.",
        "log_usb_out": "USB: dongle unplugged / connection lost.",
        "log_checking": "Checking driver / libusb...",
        "log_check_ok": "Driver check finished: everything OK.",
        "log_check_bad": "Driver check finished: problems found — see "
                         "the ✗ lines above.",
        "log_started": "Server started on port {port}.",
        "log_stopped": "Server stopped.",
        "log_pw_on": "Password login: on.",
        "log_token_on": "Token protection: on.",
        "log_pw_off": "NOTE: no password/token set — consider setting a "
                      "password in Tools.",
        "log_pw_saved": "Login password saved (takes effect immediately, "
                        "no restart needed).",
        "log_autostart": "Auto-start server on launch: {state}",
        "on": "ON",
        "off": "OFF",
        "log_busy": "ERROR: port {port} is already used by another app.",
        "err_busy_title": "Port busy",
        "err_busy": "Port {port} is used by another app. Close that app, "
                    "or change the port in the web UI Settings and start "
                    "again.",
        "log_driver_missing": "ERROR: ocrustar.py driver not found.",
        "err_driver_title": "Driver missing",
        "err_driver": "ocrustar.py not found. The Python version must sit "
                      "in the same folder as ocrustar.py; the EXE bundles "
                      "the driver already.",
        "dlg_pw_title": "Set password",
        "dlg_pw_new": "New password (at least 6 characters):",
        "dlg_pw_again": "Repeat the password:",
        "dlg_short_title": "Password too short",
        "dlg_short": "At least 6 characters required. Nothing saved.",
        "dlg_mismatch_title": "Mismatch",
        "dlg_mismatch": "The two entries do not match. Nothing saved.",
        "dlg_done_title": "Done",
        "dlg_done": "Login password set.",
        "version_line": "Version {ver} · build {build} · "
                        "Author: Anh Tài (anhtaidesu)",
        "tray_chk": "Run in background: closing the window minimizes "
                    "to the system tray",
        "log_tray_on": "Background mode (system tray): {state}",
        "log_tray_hide": "Minimized to the system tray — the app keeps "
                         "running in the background; click the tray "
                         "icon to reopen.",
        "log_tray_missing": "The system tray is unavailable in this "
                            "build (missing library {lib}: {detail}).",
        "exit_title": "The server is still running",
        "exit_warn": "The web server is still running. If you quit, "
                     "the phone can no longer control anything.\n\n"
                     "Minimize to the system tray instead (background, "
                     "server keeps running), or stop the server and "
                     "quit?",
        "exit_btn_tray": "Minimize to tray",
        "exit_btn_quit": "Stop server & quit",
        "exit_btn_cancel": "Cancel",
        "tray_open": "Open window",
        "tray_start": "Start server",
        "tray_stop": "Stop server",
        "tray_quit": "Quit (stop server)",
        "tray_tip": "IR Web Remote is still running in the background. "
                    "Double-click the tray icon to reopen the window.",
        "sched_start": "Schedule {time}: starting {target}",
        "sched_done": "Schedule {time} fired: {target} — success",
        "sched_fail": "Schedule {time} fired: {target} — FAILED",
    },
}


def _btn(parent, text, command, primary=False):
    bg = ACCENT if primary else BTN_BG
    fg = ACCENT_FG if primary else TEXT
    b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                  activebackground=BTN_HOVER if not primary else "#5ee7f7",
                  activeforeground=fg, relief="flat", bd=0,
                  font=("Segoe UI", 10, "bold" if primary else "normal"),
                  padx=14, pady=6, cursor="hand2")
    if not primary:
        b.bind("<Enter>", lambda e: b.config(bg=BTN_HOVER))
        b.bind("<Leave>", lambda e: b.config(bg=BTN_BG))
    return b


def _card(parent, title):
    return tk.LabelFrame(parent, text=title, bg=CARD, fg=MUTED,
                         font=("Segoe UI", 9, "bold"), relief="flat", bd=0,
                         highlightbackground=BORDER, highlightthickness=1,
                         padx=12, pady=10)


class App:
    def __init__(self, root):
        self.root = root
        self.server = None
        self.scheduler_started = False
        self.events = queue.Queue()
        ir_model.EVENT_CALLBACKS.append(
            lambda evt: self.events.put(("sched", evt)))
        self.usb_state = "checking"
        self.port = get_saved_port()
        settings = load_data().get("settings", {})
        self.lang = settings.get("gui_lang") \
            if settings.get("gui_lang") in ("vi", "en") else "vi"

        root.title(self.t("win_title"))
        root.configure(bg=BG)
        root.geometry("560x650")
        root.minsize(520, 600)

        # --- Đầu trang: logo + tiêu đề + chọn ngôn ngữ ---
        head = tk.Frame(root, bg=BG)
        head.pack(fill="x", padx=14, pady=(12, 2))
        tk.Label(head, text="●", bg=BG, fg="#ff4757",
                 font=("Segoe UI", 18)).pack(side="left")
        title_box = tk.Frame(head, bg=BG)
        title_box.pack(side="left", padx=8)
        tk.Label(title_box, text="IR Web Remote", bg=BG, fg=TEXT,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        self.sub_lbl = tk.Label(title_box, text="", bg=BG, fg=MUTED,
                                font=("Segoe UI", 9))
        self.sub_lbl.pack(anchor="w")
        self.ver_lbl = tk.Label(title_box, text="", bg=BG, fg=MUTED,
                                font=("Segoe UI", 8))
        self.ver_lbl.pack(anchor="w")
        lang_box = tk.Frame(head, bg=BG)
        lang_box.pack(side="right")
        self.btn_vi = tk.Button(lang_box, text="VI", relief="flat", bd=0,
                                padx=10, pady=3, font=("Segoe UI", 9, "bold"),
                                cursor="hand2",
                                command=lambda: self.set_lang("vi"))
        self.btn_vi.pack(side="left")
        self.btn_en = tk.Button(lang_box, text="EN", relief="flat", bd=0,
                                padx=10, pady=3, font=("Segoe UI", 9, "bold"),
                                cursor="hand2",
                                command=lambda: self.set_lang("en"))
        self.btn_en.pack(side="left", padx=(4, 0))

        # --- Thẻ USB ---
        self.usb_card = _card(root, "")
        self.usb_card.pack(fill="x", padx=14, pady=(10, 6))
        row = tk.Frame(self.usb_card, bg=CARD)
        row.pack(fill="x")
        self.usb_dot = tk.Label(row, text="●", bg=CARD, fg="#999",
                                font=("Segoe UI", 15))
        self.usb_dot.pack(side="left")
        self.usb_text = tk.Label(row, text="", bg=CARD, fg=TEXT,
                                 font=("Segoe UI", 11, "bold"))
        self.usb_text.pack(side="left", padx=8)
        self.btn_check = _btn(self.usb_card, "", self.check_driver)
        self.btn_check.pack(anchor="w", pady=(10, 0))

        # --- Thẻ server ---
        self.sv_card = _card(root, "")
        self.sv_card.pack(fill="x", padx=14, pady=6)
        self.sv_text = tk.Label(self.sv_card, text="", bg=CARD, fg=TEXT,
                                font=("Segoe UI", 11, "bold"))
        self.sv_text.pack(anchor="w")
        self.addr_text = tk.Label(self.sv_card, text="", bg=CARD, fg=MUTED,
                                  font=("Consolas", 9), justify="left")
        self.addr_text.pack(anchor="w", pady=(2, 0))
        brow = tk.Frame(self.sv_card, bg=CARD)
        brow.pack(anchor="w", pady=(10, 0))
        self.btn_start = _btn(brow, "", self.start_server, primary=True)
        self.btn_start.pack(side="left")
        self.btn_stop = _btn(brow, "", self.stop_server)
        self.btn_stop.pack(side="left", padx=8)
        self.btn_web = _btn(brow, "", self.open_web)
        self.btn_web.pack(side="left")

        # --- Thẻ công cụ ---
        self.tool_card = _card(root, "")
        self.tool_card.pack(fill="x", padx=14, pady=6)
        trow = tk.Frame(self.tool_card, bg=CARD)
        trow.pack(anchor="w")
        self.btn_pw = _btn(trow, "", self.set_password)
        self.btn_pw.pack(side="left")
        self.btn_dir = _btn(trow, "", self.open_data_dir)
        self.btn_dir.pack(side="left", padx=8)
        self.autostart_var = tk.BooleanVar(
            value=bool(settings.get("gui_autostart")))
        self.chk_auto = tk.Checkbutton(
            self.tool_card, text="", variable=self.autostart_var,
            command=self.save_autostart, bg=CARD, fg=TEXT,
            activebackground=CARD, activeforeground=TEXT,
            selectcolor=BTN_BG, font=("Segoe UI", 10))
        self.chk_auto.pack(anchor="w", pady=(10, 0))
        self.tray_var = tk.BooleanVar(
            value=bool(settings.get("gui_tray")))
        self.chk_tray = tk.Checkbutton(
            self.tool_card, text="", variable=self.tray_var,
            command=self.save_tray, bg=CARD, fg=TEXT,
            activebackground=CARD, activeforeground=TEXT,
            selectcolor=BTN_BG, font=("Segoe UI", 10))
        self.chk_tray.pack(anchor="w", pady=(4, 0))
        self.winstart_var = tk.BooleanVar(
            value=bool(settings.get("gui_winstart")))
        self.chk_winstart = tk.Checkbutton(
            self.tool_card, text="", variable=self.winstart_var,
            command=self.save_winstart, bg=CARD, fg=TEXT,
            activebackground=CARD, activeforeground=TEXT,
            selectcolor=BTN_BG, font=("Segoe UI", 10))
        self.chk_winstart.pack(anchor="w", pady=(4, 0))
        self.tray_icon = None
        self._tray_ok = None
        self._tray_tip_shown = False

        # --- Nhật ký ---
        self.log_lbl = tk.Label(root, text="", bg=BG, fg=MUTED,
                                font=("Segoe UI", 9))
        self.log_lbl.pack(anchor="w", padx=14, pady=(8, 2))
        self.log_box = tk.Text(root, height=9, state="disabled",
                               bg=LOG_BG, fg="#c9cdf0",
                               font=("Consolas", 9), relief="flat", bd=0,
                               highlightbackground=BORDER,
                               highlightthickness=1)
        self.log_box.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        self.status = tk.Label(root, text="", bg=BAR_BG, fg=MUTED,
                               anchor="w", font=("Segoe UI", 9), padx=10)
        self.status.pack(fill="x", side="bottom")

        self._apply_lang()
        self._render_server()
        if self.tray_var.get():
            self._ensure_tray()
        self.log(self.t("log_open"))
        self.root.after(200, self._drain)
        self.root.after(500, self.poll_usb)
        if self.autostart_var.get():
            self.start_server()
        root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- Ngôn ngữ ----------
    def t(self, key):
        return STRINGS[self.lang][key]

    def set_lang(self, lang):
        if lang == self.lang:
            return
        self.lang = lang
        data = load_data()
        data.setdefault("settings", {})["gui_lang"] = lang
        save_data(data)
        self._apply_lang()
        self._render_usb()
        self._render_server()

    def _apply_lang(self):
        self.root.title(self.t("win_title"))
        self.sub_lbl.config(text=self.t("subtitle"))
        self.usb_card.config(text=self.t("usb_box"))
        self.sv_card.config(text=self.t("server_box"))
        self.tool_card.config(text=self.t("tools_box"))
        self.log_lbl.config(text=self.t("log_label"))
        self.btn_check.config(text=self.t("btn_check"))
        self.btn_start.config(text=self.t("btn_start"))
        self.btn_stop.config(text=self.t("btn_stop"))
        self.btn_web.config(text=self.t("btn_web"))
        self.btn_pw.config(text=self.t("btn_pw"))
        self.btn_dir.config(text=self.t("btn_dir"))
        self.chk_auto.config(text=self.t("autostart"))
        self.chk_tray.config(text=self.t("tray_chk"))
        self.chk_winstart.config(text=self.t("winstart"))
        self.ver_lbl.config(text=self.t("version_line").format(
            ver="v" + APP_VERSION, build=APP_BUILD))
        self.status.config(text=self.t("ready"))
        for btn, code in ((self.btn_vi, "vi"), (self.btn_en, "en")):
            if code == self.lang:
                btn.config(bg=ACCENT, fg=ACCENT_FG)
            else:
                btn.config(bg=BTN_BG, fg=TEXT)

    # ---------- Nhật ký & hàng đợi sự kiện ----------
    def log(self, text):
        stamp = time.strftime("%H:%M:%S")
        self.log_box.config(state="normal")
        self.log_box.insert("end", "[" + stamp + "] " + text + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")
        self.status.config(text=text)

    def _drain(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "tray":
                    if payload == "show":
                        self.show_window()
                    elif payload == "toggle":
                        if self.server is None:
                            self.start_server()
                        else:
                            self.stop_server()
                    elif payload == "quit":
                        self._quit()
                elif kind == "sched":
                    if payload.get("phase") == "start":
                        msg = self.t("sched_start").format(
                            time=payload.get("time", ""),
                            target=payload.get("target", ""))
                    elif payload.get("ok"):
                        msg = self.t("sched_done").format(
                            time=payload.get("time", ""),
                            target=payload.get("target", ""))
                    else:
                        msg = self.t("sched_fail").format(
                            time=payload.get("time", ""),
                            target=payload.get("target", ""))
                    self.log(msg)
                    if self.tray_icon is not None:
                        try:
                            self.tray_icon.notify(msg, "IR Web Remote")
                        except Exception:
                            pass
                elif kind in ("usb", "diag"):
                    ok, steps = payload
                    self._apply_usb(ok)
                    if kind == "diag":
                        for good, line in steps:
                            self.log(("✓ " if good else "✗ ") + line)
                        self.log(self.t("log_check_ok" if ok
                                        else "log_check_bad"))
        except queue.Empty:
            pass
        self.root.after(250, self._drain)

    # ---------- USB ----------
    def _apply_usb(self, ok):
        prev = self.usb_state
        self.usb_state = "ok" if ok else "bad"
        self._render_usb()
        if prev != "checking" and self.usb_state != prev:
            self.log(self.t("log_usb_in" if ok else "log_usb_out"))

    def _render_usb(self):
        if self.usb_state == "ok":
            self.usb_dot.config(fg=GREEN)
            self.usb_text.config(text=self.t("usb_ok"))
        elif self.usb_state == "bad":
            self.usb_dot.config(fg=RED)
            self.usb_text.config(text=self.t("usb_bad"))
        else:
            self.usb_dot.config(fg="#999")
            self.usb_text.config(text=self.t("usb_checking"))

    def poll_usb(self):
        threading.Thread(target=self._poll_worker, daemon=True).start()
        self.root.after(POLL_MS, self.poll_usb)

    def _poll_worker(self):
        try:
            self.events.put(("usb", diagnose_usb(self.lang)))
        except Exception:
            pass

    def check_driver(self):
        self.log(self.t("log_checking"))

        def work():
            try:
                self.events.put(("diag", diagnose_usb(self.lang)))
            except Exception as e:
                self.events.put(("diag", (False, [(False, str(e))])))
        threading.Thread(target=work, daemon=True).start()

    # ---------- Server ----------
    def _render_server(self):
        if self.server is not None:
            self.sv_text.config(text=self.t("server_on"), fg=GREEN)
            self.addr_text.config(text=self.t("addr").format(
                url1="http://" + lan_ip() + ":" + str(self.port),
                url2="http://127.0.0.1:" + str(self.port)))
            self.btn_start.config(state="disabled")
            self.btn_stop.config(state="normal")
            self.btn_web.config(state="normal")
        else:
            self.sv_text.config(text=self.t("server_off"), fg=TEXT)
            self.addr_text.config(text="")
            self.btn_start.config(state="normal")
            self.btn_stop.config(state="disabled")
            self.btn_web.config(state="disabled")

    def _sync_tray_menu(self):
        if self.tray_icon is not None:
            try:
                self.tray_icon.menu = self._tray_menu()
                self.tray_icon.update_menu()
            except Exception:
                pass

    def start_server(self):
        if self.server is not None:
            return
        if not os.path.exists(DRIVER):
            self.log(self.t("log_driver_missing"))
            messagebox.showerror(self.t("err_driver_title"),
                                 self.t("err_driver"))
            return
        self.port = get_saved_port()
        try:
            self.server = ThreadingHTTPServer(("0.0.0.0", self.port),
                                              Handler)
        except OSError:
            self.server = None
            self.log(self.t("log_busy").format(port=self.port))
            messagebox.showerror(
                self.t("err_busy_title"),
                self.t("err_busy").format(port=self.port))
            return
        ir_model.SERVER_PORT = self.port
        threading.Thread(target=self.server.serve_forever,
                         daemon=True).start()
        warm_worker()
        if not self.scheduler_started:
            threading.Thread(target=scheduler_loop, daemon=True).start()
            self.scheduler_started = True
        self._render_server()
        self._sync_tray_menu()
        self.log(self.t("log_started").format(port=self.port))
        try:
            settings = load_data().get("settings", {})
            if settings.get("pw"):
                self.log(self.t("log_pw_on"))
            elif settings.get("token"):
                self.log(self.t("log_token_on"))
            else:
                self.log(self.t("log_pw_off"))
        except Exception:
            pass

    def stop_server(self):
        if self.server is None:
            return
        srv = self.server
        self.server = None
        threading.Thread(target=self._shutdown, args=(srv,),
                         daemon=True).start()
        self._render_server()
        self._sync_tray_menu()
        self.log(self.t("log_stopped"))

    @staticmethod
    def _shutdown(srv):
        try:
            srv.shutdown()
            srv.server_close()
        except Exception:
            pass

    def open_web(self):
        webbrowser.open("http://127.0.0.1:" + str(self.port))

    # ---------- Công cụ ----------
    def set_password(self):
        pw1 = simpledialog.askstring(
            self.t("dlg_pw_title"), self.t("dlg_pw_new"),
            show="*", parent=self.root)
        if pw1 is None:
            return
        if len(pw1) < 6:
            messagebox.showwarning(self.t("dlg_short_title"),
                                   self.t("dlg_short"))
            return
        pw2 = simpledialog.askstring(
            self.t("dlg_pw_title"), self.t("dlg_pw_again"),
            show="*", parent=self.root)
        if pw1 != pw2:
            messagebox.showwarning(self.t("dlg_mismatch_title"),
                                   self.t("dlg_mismatch"))
            return
        data = load_data()
        data.setdefault("settings", {})["pw"] = pw_hash(pw1)
        save_data(data)
        self.log(self.t("log_pw_saved"))
        messagebox.showinfo(self.t("dlg_done_title"), self.t("dlg_done"))

    def open_data_dir(self):
        try:
            os.startfile(SCRIPT_DIR)  # Windows
        except Exception:
            webbrowser.open("file://" + SCRIPT_DIR)

    def save_autostart(self):
        data = load_data()
        data.setdefault("settings", {})["gui_autostart"] = bool(
            self.autostart_var.get())
        save_data(data)
        self.log(self.t("log_autostart").format(
            state=self.t("on" if self.autostart_var.get() else "off")))

    # ---------- Chạy nền / khay hệ thống ----------
    def save_winstart(self):
        on = bool(self.winstart_var.get())
        data = load_data()
        data.setdefault("settings", {})["gui_winstart"] = on
        save_data(data)
        if getattr(sys, "frozen", False):
            if not _set_win_startup(on):
                self.log(self.t("winstart_exe_only"))
        else:
            self.log(self.t("winstart_exe_only"))
        self.log(self.t("log_winstart").format(
            state=self.t("on" if on else "off")))

    def save_tray(self):
        data = load_data()
        data.setdefault("settings", {})["gui_tray"] = bool(
            self.tray_var.get())
        save_data(data)
        self.log(self.t("log_tray_on").format(
            state=self.t("on" if self.tray_var.get() else "off")))
        if self.tray_var.get():
            self._ensure_tray()

    def _tray_available(self):
        if self._tray_ok is None:
            self._tray_missing = None
            self._tray_err = ""
            try:
                import pystray  # noqa: F401
            except Exception as e:
                self._tray_missing = "pystray"
                self._tray_err = str(e)
            if self._tray_missing is None:
                try:
                    from PIL import Image  # noqa: F401
                except Exception as e:
                    self._tray_missing = "Pillow"
                    self._tray_err = str(e)
            self._tray_ok = self._tray_missing is None
        return self._tray_ok

    def _tray_menu(self):
        import pystray
        return pystray.Menu(
            pystray.MenuItem(self.t("tray_open"),
                             lambda icon, item: self.events.put(
                                 ("tray", "show")), default=True),
            pystray.MenuItem(
                self.t("tray_stop" if self.server is not None
                         else "tray_start"),
                lambda icon, item: self.events.put(("tray", "toggle"))),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(self.t("tray_quit"),
                             lambda icon, item: self.events.put(
                                 ("tray", "quit"))))

    def _ensure_tray(self):
        if self.tray_icon is not None:
            return True
        if not self._tray_available():
            self.log(self.t("log_tray_missing").format(lib=getattr(self, "_tray_missing", None) or "pystray/Pillow", detail=getattr(self, "_tray_err", "") or "?"))
            return False
        try:
            import pystray
            from PIL import Image
            from ir_views import make_icon
            img = Image.open(io.BytesIO(make_icon(64)))
            self.tray_icon = pystray.Icon("ir-web-remote", img,
                                          "IR Web Remote",
                                          self._tray_menu())
            self.tray_icon.run_detached()
            return True
        except Exception:
            self.tray_icon = None
            self.log(self.t("log_tray_missing").format(lib=getattr(self, "_tray_missing", None) or "pystray/Pillow", detail=getattr(self, "_tray_err", "") or "?"))
            return False

    def hide_to_tray(self):
        if not self._ensure_tray():
            return False
        self.root.withdraw()
        self.log(self.t("log_tray_hide"))
        if not self._tray_tip_shown:
            self._tray_tip_shown = True
            try:
                self.tray_icon.notify(self.t("tray_tip"),
                                      "IR Web Remote")
            except Exception:
                pass
        return True

    def show_window(self):
        self.root.deiconify()
        self.root.lift()
        try:
            self.root.focus_force()
        except Exception:
            pass

    # ---------- Đóng cửa sổ / thoát ----------
    def on_close(self):
        # Đang bật chạy nền: đóng cửa sổ = thu xuống khay, không hỏi.
        if self.tray_var.get() and self.hide_to_tray():
            return
        # Server đang chạy mà chưa bật chạy nền: cảnh báo trước.
        if self.server is not None:
            self._ask_exit()
            return
        self._quit()

    def _ask_exit(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(self.t("exit_title"))
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.transient(self.root)
        tk.Label(dlg, text=self.t("exit_warn"), bg=BG, fg=TEXT,
                 font=("Segoe UI", 10), justify="left", wraplength=430,
                 padx=16, pady=14).pack(anchor="w")
        row = tk.Frame(dlg, bg=BG)
        row.pack(fill="x", padx=16, pady=(0, 14))
        if self._tray_available():
            def to_tray():
                dlg.destroy()
                self.tray_var.set(True)
                self.save_tray()
                self.hide_to_tray()
            _btn(row, self.t("exit_btn_tray"), to_tray,
                 primary=True).pack(side="left")
        def do_quit():
            dlg.destroy()
            self._quit()
        _btn(row, self.t("exit_btn_quit"), do_quit).pack(side="left",
                                                         padx=8)
        _btn(row, self.t("exit_btn_cancel"),
             dlg.destroy).pack(side="left")
        dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
        dlg.grab_set()
        dlg.lift()
        try:
            dlg.focus_force()
        except Exception:
            pass

    def _quit(self):
        # Thoát hẳn: tắt server trước rồi mới đóng app.
        if self.tray_icon is not None:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
            self.tray_icon = None
        if self.server is not None:
            srv, self.server = self.server, None
            try:
                srv.shutdown()
                srv.server_close()
            except Exception:
                pass
        self.root.destroy()


def launch():
    root = tk.Tk()
    App(root)
    root.mainloop()
