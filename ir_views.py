"""
ir_views.py — Tầng View của web remote IR.

Chứa khung trang HTML (trang chính, trang đăng nhập), manifest PWA,
service worker, icon vẽ bằng mã, và hàm đọc file tĩnh (style.css, app.js).
Phần CSS nằm ở style.css, phần JavaScript nằm ở app.js — cùng thư mục.
"""

import math
import os
import struct
import sys
import zlib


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
<link rel="stylesheet" href="/style.css">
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

<script src="/sakuga.js"></script>
<script src="/app.js"></script>
</body>
</html>
"""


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


# Khi đóng gói EXE, style.css/app.js được nhúng trong EXE (thư mục tạm
# _MEIPASS); bình thường chúng nằm cạnh file .py này.
STATIC_DIR = getattr(sys, "_MEIPASS",
                     os.path.dirname(os.path.abspath(__file__)))
_static_cache = {}


def read_static(name):
    """Đọc file tĩnh (style.css / app.js) nằm cùng thư mục, có lưu đệm."""
    if name not in _static_cache:
        with open(os.path.join(STATIC_DIR, name), "rb") as f:
            _static_cache[name] = f.read()
    return _static_cache[name]
