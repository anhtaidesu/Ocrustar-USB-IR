"""
web_remote.py — Web remote cho dongle IR Ocrustar EKX5S-T (điểm khởi động).

Code đã được chia theo kiểu MVC:
  ir_model.py     — Model: dữ liệu, driver, macro, hẹn giờ, bảo mật
  ir_views.py     — View: khung HTML, manifest, service worker, icon
  ir_handlers.py  — Controller: xử lý request HTTP và các endpoint /api
  ir_gui.py       — cửa sổ điều khiển trên PC (trạng thái USB, bật/tắt
                    server, kiểm tra driver) — mở mặc định khi chạy
  style.css       — toàn bộ CSS của trang điều khiển
  app.js          — toàn bộ JavaScript của trang điều khiển

Cách chạy (đặt tất cả file cùng thư mục với ocrustar.py):
    python web_remote.py                 — mở cửa sổ điều khiển (GUI)
    python web_remote.py --no-gui        — chạy server ngay trong console
    python web_remote.py --set-password  — đặt/đổi mật khẩu đăng nhập
    python web_remote.py --clear-password — xóa mật khẩu đăng nhập
"""

import os
import sys
import threading
from http.server import ThreadingHTTPServer

import ir_model
from ir_handlers import Handler
from ir_model import (DRIVER, get_saved_port, lan_ip, load_data, pw_hash,
                      save_data, scheduler_loop, warm_worker)


def cli_selftest():
    """
    --selftest: kiểm tra các thư viện đóng gói trong bản EXE (khay hệ
    thống...) rồi ghi kết quả ra selftest_result.txt cạnh chương trình.
    Quy trình build trên GitHub chạy bước này để chắc chắn bản phát
    hành không thiếu thư viện.
    """
    if "--selftest" not in sys.argv:
        return False
    import json
    out = {}
    for mod in ("pystray", "PIL.Image", "six"):
        try:
            __import__(mod)
            out[mod] = "ok"
        except Exception as e:
            out[mod] = "FAIL: " + str(e)
    try:
        from ir_model import SCRIPT_DIR
        path = os.path.join(SCRIPT_DIR, "selftest_result.txt")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f)
    except Exception:
        pass
    print(json.dumps(out))
    return True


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


def run_console():
    if not os.path.exists(DRIVER):
        print("LỖI: Không thấy ocrustar.py trong thư mục này.")
        print("Hãy đặt web_remote.py cùng thư mục với ocrustar.py rồi chạy lại.")
        sys.exit(1)
    ir_model.SERVER_PORT = get_saved_port()
    try:
        server = ThreadingHTTPServer(("0.0.0.0", ir_model.SERVER_PORT), Handler)
    except OSError:
        print(f"LỖI: Cổng {ir_model.SERVER_PORT} đang bị ứng dụng khác chiếm, "
              "không mở được web remote.")
        print("Cách xử lý: tắt ứng dụng đang dùng cổng đó, hoặc mở file "
              "remotes.json sửa số trong \"port\" thành một cổng khác "
              "(ví dụ 8877) rồi chạy lại.")
        sys.exit(1)
    print("=" * 56)
    print("  Web remote IR đang chạy.")
    print(f"  Mở trên điện thoại (cùng Wi-Fi với PC):  http://{lan_ip()}:{ir_model.SERVER_PORT}")
    print(f"  Mở trên PC này:                          http://127.0.0.1:{ir_model.SERVER_PORT}")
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
    warm_worker()
    print("  Bấm Ctrl+C để tắt.")
    print("=" * 56)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã tắt web remote.")


def main():
    if cli_selftest():
        return
    if cli_password():
        return
    if "--no-gui" not in sys.argv:
        try:
            import ir_gui
            ir_gui.launch()
            return
        except Exception:
            pass  # không mở được GUI (thiếu tkinter/màn hình) -> console
    run_console()


if __name__ == "__main__":
    main()
