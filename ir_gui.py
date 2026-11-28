"""
ir_gui.py — Cửa sổ điều khiển trên PC cho web remote IR (dùng cho bản EXE).

Hiện trạng thái dongle USB (tự kiểm tra mỗi 5 giây), nút kiểm tra sâu
driver/libusb, nút bật/tắt server web, mở giao diện web trong trình
duyệt, đặt/đổi mật khẩu đăng nhập, mở thư mục dữ liệu và nhật ký hoạt
động. Dùng tkinter (có sẵn trong Python). Server web vẫn là Handler ở
ir_handlers, chạy trong luồng riêng khi bấm Bật server.
"""

import os
import queue
import threading
import time
import tkinter as tk
import webbrowser
from http.server import ThreadingHTTPServer
from tkinter import messagebox, simpledialog

import ir_model
from ir_handlers import Handler
from ir_model import (DRIVER, SCRIPT_DIR, diagnose_usb, get_saved_port,
                      lan_ip, load_data, pw_hash, save_data, scheduler_loop)

POLL_MS = 5000


class App:
    def __init__(self, root):
        self.root = root
        self.server = None
        self.scheduler_started = False
        self.events = queue.Queue()
        self.usb_ok = None
        self.port = get_saved_port()

        root.title("IR Web Remote — Điều khiển hồng ngoại")
        root.geometry("540x580")
        root.minsize(500, 540)

        tk.Label(root, text="IR Web Remote", font=("Segoe UI", 16, "bold")
                 ).pack(pady=(12, 0))
        tk.Label(root, text="Dongle Ocrustar EKX5S-T · điều khiển từ iPhone "
                            "qua web", fg="#666").pack()

        # --- Khung USB ---
        usb_box = tk.LabelFrame(root, text="Dongle USB", padx=10, pady=8)
        usb_box.pack(fill="x", padx=12, pady=(12, 6))
        row = tk.Frame(usb_box)
        row.pack(fill="x")
        self.usb_dot = tk.Label(row, text="●", font=("Segoe UI", 14),
                                fg="#999")
        self.usb_dot.pack(side="left")
        self.usb_text = tk.Label(row, text="Đang kiểm tra USB...",
                                 font=("Segoe UI", 10))
        self.usb_text.pack(side="left", padx=6)
        tk.Button(usb_box, text="Kiểm tra driver / libusb",
                  command=self.check_driver).pack(anchor="w", pady=(8, 0))

        # --- Khung server ---
        sv_box = tk.LabelFrame(root, text="Server web", padx=10, pady=8)
        sv_box.pack(fill="x", padx=12, pady=6)
        self.sv_text = tk.Label(sv_box, text="Server: đang tắt",
                                font=("Segoe UI", 10, "bold"))
        self.sv_text.pack(anchor="w")
        self.addr_text = tk.Label(sv_box, text="", fg="#444",
                                  font=("Consolas", 9))
        self.addr_text.pack(anchor="w")
        brow = tk.Frame(sv_box)
        brow.pack(anchor="w", pady=(8, 0))
        self.btn_start = tk.Button(brow, text="Bật server",
                                   command=self.start_server)
        self.btn_start.pack(side="left")
        self.btn_stop = tk.Button(brow, text="Tắt server",
                                  command=self.stop_server, state="disabled")
        self.btn_stop.pack(side="left", padx=6)
        self.btn_web = tk.Button(brow, text="Mở giao diện web",
                                 command=self.open_web, state="disabled")
        self.btn_web.pack(side="left")

        # --- Khung công cụ ---
        tool_box = tk.LabelFrame(root, text="Công cụ", padx=10, pady=8)
        tool_box.pack(fill="x", padx=12, pady=6)
        trow = tk.Frame(tool_box)
        trow.pack(anchor="w")
        tk.Button(trow, text="Đặt / đổi mật khẩu",
                  command=self.set_password).pack(side="left")
        tk.Button(trow, text="Mở thư mục dữ liệu",
                  command=self.open_data_dir).pack(side="left", padx=6)
        self.autostart_var = tk.BooleanVar(
            value=bool(load_data().get("settings", {}).get("gui_autostart")))
        tk.Checkbutton(tool_box, text="Tự bật server khi mở app",
                       variable=self.autostart_var,
                       command=self.save_autostart).pack(anchor="w",
                                                         pady=(8, 0))

        # --- Nhật ký ---
        tk.Label(root, text="Nhật ký", fg="#666").pack(anchor="w", padx=12)
        self.log_box = tk.Text(root, height=9, state="disabled",
                               font=("Consolas", 9))
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(2, 10))

        self.status = tk.Label(root, text="Sẵn sàng", relief="sunken",
                               anchor="w")
        self.status.pack(fill="x", side="bottom")

        self.log("App đã mở. Bấm 'Bật server' để bắt đầu (hoặc tick "
                 "'Tự bật server khi mở app' cho lần sau).")
        self.root.after(200, self._drain)
        self.root.after(500, self.poll_usb)
        if self.autostart_var.get():
            self.start_server()
        root.protocol("WM_DELETE_WINDOW", self.on_close)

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
                if kind in ("usb", "diag"):
                    ok, steps = payload
                    self._apply_usb(ok)
                    if kind == "diag":
                        for good, line in steps:
                            self.log(("✓ " if good else "✗ ") + line)
                        self.log("Kiểm tra driver xong: "
                                 + ("mọi thứ OK." if ok
                                    else "còn vấn đề — xem dòng ✗ ở trên."))
        except queue.Empty:
            pass
        self.root.after(250, self._drain)

    # ---------- USB ----------
    def _apply_usb(self, ok):
        if ok:
            self.usb_dot.config(fg="#27ae60")
            self.usb_text.config(text="USB: Đã nhận dongle — sẵn sàng")
        else:
            self.usb_dot.config(fg="#e74c3c")
            self.usb_text.config(text="USB: Chưa nhận dongle/driver")
        if self.usb_ok is not None and ok != self.usb_ok:
            self.log("USB: " + ("dongle đã được cắm vào." if ok
                                else "dongle đã bị rút / mất kết nối."))
        self.usb_ok = ok

    def poll_usb(self):
        threading.Thread(target=self._poll_worker, daemon=True).start()
        self.root.after(POLL_MS, self.poll_usb)

    def _poll_worker(self):
        try:
            self.events.put(("usb", diagnose_usb()))
        except Exception:
            pass

    def check_driver(self):
        self.log("Đang kiểm tra driver / libusb...")

        def work():
            try:
                self.events.put(("diag", diagnose_usb()))
            except Exception as e:
                self.events.put(("diag", (False, [(False, str(e))])))
        threading.Thread(target=work, daemon=True).start()

    # ---------- Server ----------
    def start_server(self):
        if self.server is not None:
            return
        if not os.path.exists(DRIVER):
            self.log("LỖI: không thấy driver ocrustar.py.")
            messagebox.showerror(
                "Thiếu driver",
                "Không thấy ocrustar.py. Bản thường cần đặt các file cùng "
                "thư mục với ocrustar.py; bản EXE đã gói sẵn driver.")
            return
        self.port = get_saved_port()
        try:
            self.server = ThreadingHTTPServer(("0.0.0.0", self.port),
                                              Handler)
        except OSError:
            self.server = None
            self.log("LỖI: cổng " + str(self.port) + " đang bị ứng dụng "
                     "khác chiếm.")
            messagebox.showerror(
                "Cổng bận",
                "Cổng " + str(self.port) + " đang bị ứng dụng khác dùng. "
                "Hãy tắt ứng dụng đó, hoặc đổi cổng trong Cài đặt của "
                "giao diện web rồi bật lại.")
            return
        ir_model.SERVER_PORT = self.port
        threading.Thread(target=self.server.serve_forever,
                         daemon=True).start()
        if not self.scheduler_started:
            threading.Thread(target=scheduler_loop, daemon=True).start()
            self.scheduler_started = True
        self.sv_text.config(text="Server: ĐANG CHẠY")
        self.addr_text.config(
            text="Điện thoại (cùng Wi-Fi): http://" + lan_ip() + ":"
            + str(self.port) + "\nTrên PC này: http://127.0.0.1:"
            + str(self.port))
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.btn_web.config(state="normal")
        self.log("Server đã bật tại cổng " + str(self.port) + ".")
        try:
            settings = load_data().get("settings", {})
            if settings.get("pw"):
                self.log("Đăng nhập bằng mật khẩu: đang bật.")
            elif settings.get("token"):
                self.log("Bảo vệ bằng token: đang bật.")
            else:
                self.log("LƯU Ý: chưa đặt mật khẩu/token — nên đặt mật "
                         "khẩu ở mục Công cụ.")
        except Exception:
            pass

    def stop_server(self):
        if self.server is None:
            return
        srv = self.server
        self.server = None
        threading.Thread(target=self._shutdown, args=(srv,),
                         daemon=True).start()
        self.sv_text.config(text="Server: đang tắt")
        self.addr_text.config(text="")
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.btn_web.config(state="disabled")
        self.log("Đã tắt server.")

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
            "Đặt mật khẩu", "Mật khẩu mới (ít nhất 6 ký tự):",
            show="*", parent=self.root)
        if pw1 is None:
            return
        if len(pw1) < 6:
            messagebox.showwarning("Mật khẩu ngắn",
                                   "Cần ít nhất 6 ký tự. Chưa lưu gì.")
            return
        pw2 = simpledialog.askstring(
            "Đặt mật khẩu", "Nhập lại mật khẩu:", show="*",
            parent=self.root)
        if pw1 != pw2:
            messagebox.showwarning("Không khớp",
                                   "Hai lần nhập không khớp. Chưa lưu gì.")
            return
        data = load_data()
        data.setdefault("settings", {})["pw"] = pw_hash(pw1)
        save_data(data)
        self.log("Đã lưu mật khẩu đăng nhập (áp dụng ngay, không cần "
                 "khởi động lại).")
        messagebox.showinfo("Xong", "Đã đặt mật khẩu đăng nhập.")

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
        self.log("Tự bật server khi mở app: "
                 + ("BẬT" if self.autostart_var.get() else "TẮT"))

    def on_close(self):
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
