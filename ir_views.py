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
<html lang="vi" data-theme="dark">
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
      <div class="sub" style="margin:0" data-i18n="ir_sub">Dongle Ocrustar trên PC — chọn remote để điều khiển</div>
    </div>
    <button id="theme-btn" class="theme-btn" title="Đổi giao diện sáng / tối"></button>
  </div>

  <div id="usb-bar" class="usb-bar"><span class="dot"></span><span id="usb-bar-text">Trạng thái: Đang kiểm tra thiết bị...</span></div>

  <div id="filter-chip" class="chip hidden">
    <span><span data-i18n="filter_prefix">Đang xem thiết bị thuộc:</span> <b id="filter-name"></b></span>
    <button id="filter-clear" data-i18n="view_all">Xem tất cả</button>
  </div>

  <div id="tile-grid" class="tiles"></div>

  <div id="add-panel" class="card hidden" style="margin-top:14px">
    <label data-i18n="new_remote_label">Tên remote / thiết bị (ví dụ: TV, Điều hòa, Quạt trần)</label>
    <input id="new-remote-name" data-i18n-ph="remote_name_ph" placeholder="TV phòng khách">
    <label data-i18n="belongs_home">Thuộc nhà</label>
    <select id="new-remote-home"></select>
    <button class="primary" id="create-btn" style="width:100%; margin-top:12px" data-i18n="create_remote">Tạo remote</button>
    <div class="sub" style="margin:8px 0 0" data-i18n="create_remote_hint">Tạo xong sẽ vào màn hình sửa để học các nút cho remote này.</div>
  </div>
</div>

<!-- ===== Màn hình dùng / sửa một Remote ===== -->
<div id="view-remote" class="view hidden">
  <div class="topbar">
    <button id="back-btn" data-i18n="back_all_remotes">‹ Tất cả remote</button>
    <div class="grow"></div>
    <button id="mode-btn">Chỉnh sửa</button>
  </div>
  <h1 id="remote-title"></h1>
  <div class="sub" id="remote-sub"></div>

  <div id="use-mode">
    <div class="grid" id="button-grid"></div>
    <div class="empty hidden" id="use-empty" data-i18n="use_empty">Remote này chưa có nút nào — bấm "Chỉnh sửa" để học nút.</div>
  </div>

  <div id="edit-mode" class="hidden">
    <div id="edit-list"></div>
    <h2 data-i18n="learn_new_title">Học nút mới cho remote này</h2>
    <div class="card">
      <label data-i18n="btn_name_label">Tên nút (ví dụ: Nguồn, Tăng âm lượng, Kênh +, 26 độ)</label>
      <input id="btn-name" data-i18n-ph="btn_name_ph" placeholder="Nguồn">
      <label data-i18n="freq_label">Tần số sóng mang</label>
      <select id="btn-freq">
        <option value="38000" selected data-i18n="freq_38">38 kHz (phổ biến nhất)</option>
        <option value="36000">36 kHz</option>
        <option value="40000">40 kHz</option>
        <option value="56000">56 kHz</option>
      </select>
      <button class="primary" id="learn-btn" style="width:100%; margin-top:12px" data-i18n="learn_btn">Bắt đầu học</button>
      <div class="sub" style="margin:8px 0 0" data-i18n="learn_hint">Sau khi bấm: chĩa remote thật vào dongle
      (cách vài cm) và bấm nút cần học ngay — dongle chờ tối đa ~15 giây.
      Học trùng tên nút cũ thì nút cũ được ghi đè bằng lệnh mới.</div>
    </div>
    <h2 data-i18n="this_remote">Remote này</h2>
    <div class="card">
      <label data-i18n="belongs_home">Thuộc nhà</label>
      <select id="remote-home-select"></select>
      <div style="margin-top:12px; display:flex; gap:8px; flex-wrap:wrap">
        <button id="rename-remote-btn" data-i18n="rename_remote">Đổi tên remote</button>
        <button class="danger" id="delete-remote-btn" data-i18n="delete_remote">Xóa remote này</button>
      </div>
    </div>
  </div>
</div>

<!-- ===== TAB: Nhà thông minh ===== -->
<div id="tab-smart" class="view hidden">
  <h1 data-i18n="smart_home">Nhà thông minh</h1>
  <div class="sub" data-i18n="smart_sub">Nhóm các remote theo nhà / khu vực cho dễ quản lý</div>
  <div id="home-list"></div>
  <div class="srow" id="auto-entry" style="margin-top:14px">
    <div class="grow"><span data-i18n="auto_title">Tự động hoá</span>
      <div class="sub" style="margin:2px 0 0" data-i18n="auto_entry_sub">Macro chạy nhiều lệnh nối tiếp · Hẹn giờ tự phát lệnh</div>
    </div>
    <div class="chev"></div>
  </div>
  <h2 data-i18n="add_home_title">Thêm nhà thông minh</h2>
  <div class="card">
    <label data-i18n="home_name_label">Tên nhà (ví dụ: Nhà chính, Phòng trọ, Văn phòng)</label>
    <input id="new-home-name" data-i18n-ph="home_name_ph" placeholder="Nhà chính">
    <button class="primary" id="create-home-btn" style="width:100%; margin-top:12px" data-i18n="add_home">Thêm nhà</button>
  </div>
</div>

<!-- ===== TAB: Cài đặt ===== -->
<div id="tab-settings" class="view hidden">
  <h1 data-i18n="settings_title">Cài đặt chung</h1>
  <div class="sub" data-i18n="settings_sub">Thông tin và hướng dẫn cho ứng dụng IR Remote</div>
  <div class="srow" id="theme-row">
    <span class="grow" data-i18n="theme_label">Chủ đề giao diện</span>
    <b id="theme-state">Tối</b>
  </div>
  <div id="settings-rows"></div>

  <div id="guide-box" class="card guide hidden" data-i18n-html="guide_html">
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

  <div id="about-box" class="card guide hidden" data-i18n-html="about_html">
    <p><b>Về ứng dụng này</b></p>
    <p>IR Remote — điều khiển hồng ngoại qua dongle Ocrustar EKX5S-T cắm trên PC,
    chạy driver mã nguồn mở Ocrustar-USB-IR. Dữ liệu remote lưu ngay trên PC
    trong file remotes.json, không gửi đi đâu.</p>
    <p>Trạng thái dongle hiện tại: <b id="about-usb">đang kiểm tra...</b></p>
    <p>Phiên bản: <b id="about-version"></b></p>
    <p>Tác giả: <b>Anh Tài (anhtaidesu)</b></p>
  </div>

  <div class="stiles">
    <div class="stile" id="support-tile" style="grid-column: 1 / -1">
      <div class="ic"></div><div data-i18n="support">Hỗ trợ</div>
    </div>
  </div>
</div>

<!-- ===== Màn hình Tự động hoá (trang chọn) ===== -->
<div id="view-auto" class="view hidden">
  <div class="topbar">
    <button id="auto-back-btn" data-i18n="back_smart">‹ Nhà thông minh</button>
  </div>
  <h1 data-i18n="auto_title">Tự động hoá</h1>
  <div class="sub" data-i18n="auto_sub">Chọn một mục để quản lý</div>
  <div class="srow" id="auto-macro-entry" style="margin-top:14px">
    <div class="grow"><span data-i18n="macro">Macro</span>
      <div class="sub" style="margin:2px 0 0" id="auto-macro-count"></div>
    </div>
    <div class="chev"></div>
  </div>
  <div class="srow" id="auto-sched-entry" style="margin-top:10px">
    <div class="grow"><span data-i18n="schedule">Hẹn giờ</span>
      <div class="sub" style="margin:2px 0 0" id="auto-sched-count"></div>
    </div>
    <div class="chev"></div>
  </div>
</div>

<!-- ===== Màn hình danh sách Macro ===== -->
<div id="view-macros" class="view hidden">
  <div class="topbar">
    <button id="macros-back-btn" data-i18n="back_auto">‹ Tự động hoá</button>
  </div>
  <h1 data-i18n="macro">Macro</h1>
  <div class="sub" data-i18n="macro_sub">Chạy nhiều lệnh nối tiếp bằng một chạm</div>
  <div id="macro-list"></div>
  <div class="card" style="margin-top:12px">
    <label data-i18n="new_macro_label">Tên macro mới (ví dụ: Xem phim, Đi ngủ, Buổi sáng)</label>
    <input id="new-macro-name" data-i18n-ph="macro_name_ph" placeholder="Xem phim">
    <button class="primary" id="create-macro-btn" style="width:100%; margin-top:12px" data-i18n="create_macro">Tạo macro</button>
    <div class="sub" style="margin:8px 0 0" data-i18n="macro_create_hint">Tạo xong sẽ vào màn hình sửa để ghép các bước: phát nút của các remote theo thứ tự, chèn bước chờ ở giữa.</div>
  </div>
</div>

<!-- ===== Màn hình danh sách Hẹn giờ ===== -->
<div id="view-schedules" class="view hidden">
  <div class="topbar">
    <button id="scheds-back-btn" data-i18n="back_auto">‹ Tự động hoá</button>
  </div>
  <h1 data-i18n="schedule">Hẹn giờ</h1>
  <div class="sub" data-i18n="sched_sub">App tự phát lệnh khi đến giờ đã hẹn</div>
  <div id="schedule-list"></div>
  <button class="primary" id="add-schedule-btn" style="width:100%; margin-top:12px" data-i18n="add_schedule">+ Thêm hẹn giờ</button>
  <div class="sub" style="margin-top:8px" data-i18n="sched_note">Hẹn giờ chỉ chạy khi chương trình web remote đang mở trên PC.</div>
</div>

<!-- ===== Màn hình sửa một Macro ===== -->
<div id="view-macro" class="view hidden">
  <div class="topbar">
    <button id="macro-back-btn" data-i18n="back_macros">‹ Macro</button>
    <div class="grow"></div>
    <button id="macro-run-btn" data-i18n="run_macro">Chạy macro</button>
  </div>
  <h1 id="macro-title"></h1>
  <div class="sub" id="macro-sub"></div>
  <div id="macro-steps"></div>
  <h2 data-i18n="add_step_title">Thêm bước</h2>
  <div class="card">
    <label data-i18n="step_send_label">Phát nút của remote</label>
    <select id="step-remote"></select>
    <select id="step-button"></select>
    <button id="step-add-send" style="width:100%; margin-top:10px" data-i18n="add_send_step">Thêm bước phát lệnh</button>
    <label style="margin-top:16px" data-i18n="step_delay_label">Hoặc chờ giữa hai lệnh (giây)</label>
    <input id="step-delay" type="number" min="1" max="600" step="1" value="2">
    <button id="step-add-delay" style="width:100%; margin-top:10px" data-i18n="add_delay_step">Thêm bước chờ</button>
  </div>
  <h2 data-i18n="this_macro">Macro này</h2>
  <div class="card">
    <div style="display:flex; gap:8px; flex-wrap:wrap">
      <button id="macro-rename-btn" data-i18n="rename_macro">Đổi tên macro</button>
      <button class="danger" id="macro-delete-btn" data-i18n="delete_macro">Xóa macro này</button>
    </div>
  </div>
</div>

<!-- ===== Màn hình thêm Hẹn giờ ===== -->
<div id="view-schedule" class="view hidden">
  <div class="topbar">
    <button id="sched-back-btn" data-i18n="back_scheds">‹ Hẹn giờ</button>
  </div>
  <h1 id="sched-title" data-i18n="add_schedule_title">Thêm hẹn giờ</h1>
  <div class="sub" data-i18n="sched_form_sub">Đến giờ đã hẹn, app tự phát lệnh đã chọn</div>
  <div class="card">
    <label data-i18n="sched_what">Phát cái gì</label>
    <select id="sched-kind">
      <option value="button" data-i18n="kind_button">Một nút của remote</option>
      <option value="macro" data-i18n="kind_macro">Một macro</option>
    </select>
    <div id="sched-button-pick">
      <label data-i18n="remote">Remote</label>
      <select id="sched-remote"></select>
      <label data-i18n="button">Nút</label>
      <select id="sched-button"></select>
    </div>
    <div id="sched-macro-pick" class="hidden">
      <label data-i18n="macro">Macro</label>
      <select id="sched-macro"></select>
    </div>
    <label data-i18n="sched_time">Giờ phát</label>
    <input id="sched-time" type="time">
    <label data-i18n="sched_repeat">Lặp lại</label>
    <select id="sched-repeat">
      <option value="once" data-i18n="repeat_once">Chỉ một lần</option>
      <option value="daily" data-i18n="repeat_daily">Hằng ngày</option>
      <option value="custom" data-i18n="repeat_custom">Chọn thứ…</option>
    </select>
    <div id="sched-date-row">
      <label data-i18n="sched_date">Ngày phát</label>
      <input id="sched-date" type="date">
    </div>
    <div id="sched-days" class="hidden" style="margin-top:10px; display:flex; gap:6px; flex-wrap:wrap"></div>
    <button class="primary" id="sched-save-btn" style="width:100%; margin-top:14px" data-i18n="save_schedule">Lưu hẹn giờ</button>
  </div>
</div>

<!-- ===== Màn hình Hỗ trợ ===== -->
<div id="view-support" class="view hidden">
  <div class="topbar">
    <button id="support-back-btn" data-i18n="back_settings">‹ Cài đặt</button>
  </div>
  <h1 data-i18n="support">Hỗ trợ</h1>
  <div class="sub" data-i18n="support_sub">Liên hệ với mình qua các kênh dưới đây</div>
  <a class="srow linkrow" style="margin-top:14px" href="mailto:tonthatanhtai2000@gmail.com">
    <div class="grow">Email<div class="sub" style="margin:2px 0 0">tonthatanhtai2000@gmail.com</div></div>
    <div class="chev"></div>
  </a>
  <a class="srow linkrow" href="https://facebook.com/TonTai.0805" target="_blank" rel="noopener">
    <div class="grow">Facebook<div class="sub" style="margin:2px 0 0">facebook.com/TonTai.0805</div></div>
    <div class="chev"></div>
  </a>
  <a class="srow linkrow" href="https://www.tiktok.com/@shinnero.tt" target="_blank" rel="noopener">
    <div class="grow">TikTok<div class="sub" style="margin:2px 0 0">tiktok.com/@shinnero.tt</div></div>
    <div class="chev"></div>
  </a>
  <a class="srow linkrow" href="https://github.com/anhtaidesu" target="_blank" rel="noopener">
    <div class="grow">GitHub<div class="sub" style="margin:2px 0 0">github.com/anhtaidesu</div></div>
    <div class="chev"></div>
  </a>
  <a class="srow linkrow" href="https://github.com/anhtaidesu/Ocrustar-USB-IR/issues" target="_blank" rel="noopener">
    <div class="grow"><span data-i18n="support_issues">Báo lỗi / góp ý (GitHub Issues)</span><div class="sub" style="margin:2px 0 0">github.com/anhtaidesu/Ocrustar-USB-IR/issues</div></div>
    <div class="chev"></div>
  </a>
</div>

<!-- ===== Thanh tab dưới ===== -->
<nav id="tabbar">
  <div class="tabs-in">
    <button class="tab active" data-tab="ir"><span class="tic"></span><span data-i18n="tab_ir">Điều khiển IR</span></button>
    <button class="tab" data-tab="smart"><span class="tic"></span><span data-i18n="smart_home">Nhà thông minh</span></button>
    <button class="tab" data-tab="settings"><span class="tic"></span><span data-i18n="tab_settings">Cài đặt</span></button>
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
<script>(function(){try{var t=localStorage.getItem('ir-theme');if(t){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();</script>
<style>
  :root { --bg: #12142a; --box: rgba(255,255,255,.06); --border: rgba(255,255,255,.12);
          --text: #f2f3fa; --muted: #9aa0c3; --inbg: rgba(255,255,255,.07); --inbd: rgba(255,255,255,.2); }
  html[data-theme="light"] { --bg: #edf0f8; --box: #ffffff; --border: rgba(23,28,66,.14);
          --text: #1d2138; --muted: #5d637e; --inbg: #f4f6fc; --inbd: rgba(23,28,66,.25); }
  body { font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
         background: var(--bg); color: var(--text); margin: 0;
         min-height: 100vh; display: flex; align-items: center;
         justify-content: center; padding: 20px; box-sizing: border-box; }
  .box { width: 100%; max-width: 360px; background: var(--box);
         border: 1px solid var(--border); border-radius: 18px;
         padding: 22px; position: relative; }
  h1 { font-size: 19px; margin: 0 0 6px; }
  p { color: var(--muted); font-size: 14px; line-height: 1.5; }
  .err { color: #ff7b7b; min-height: 20px; }
  input { width: 100%; box-sizing: border-box; font-size: 16px; padding: 11px;
          border-radius: 12px; border: 1px solid var(--inbd);
          background: var(--inbg); color: var(--text); margin: 10px 0; }
  button { width: 100%; font-size: 16px; padding: 12px; border: none;
           border-radius: 12px; color: #fff; font-weight: 600;
           background: linear-gradient(135deg, #6a5cff, #00c2ff); }
  details { margin-top: 14px; }
  summary { color: var(--muted); font-size: 13.5px; cursor: pointer; }
  #theme-btn { position: absolute; top: 12px; right: 12px; width: 38px; height: 38px;
               border-radius: 50%; background: var(--inbg); border: 1px solid var(--border);
               color: var(--text); display: flex; align-items: center; justify-content: center;
               cursor: pointer; padding: 0; }
  #theme-btn svg { width: 20px; height: 20px; }
  #theme-btn .ic-moon { display: none; }
  html[data-theme="light"] #theme-btn .ic-sun { display: none; }
  html[data-theme="light"] #theme-btn .ic-moon { display: block; }
  .waifu-login { width: 148px; margin: 0 auto 2px; }

  .waifu { position: relative; }
  .waifu-svg { display: block; width: 100%; height: auto; overflow: visible; animation: w-float 3.6s ease-in-out infinite; }
  @keyframes w-float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
  .w-eye { transform-box: fill-box; transform-origin: center; animation: w-blink 4.8s infinite; }
  @keyframes w-blink { 0%,93%,100% { transform: scaleY(1); } 96% { transform: scaleY(.06); } }
  .waifu.cover .w-eye { animation: none; }
  .w-hands { opacity: 0; transform: scale(.7); transform-box: fill-box; transform-origin: center; transition: opacity .18s ease, transform .18s ease; }
  .waifu.cover .w-hands { opacity: 1; transform: scale(1); }
  .w-arm { transition: opacity .18s ease; }
  .waifu.cover .w-arm { opacity: .3; }
  .w-mouth-happy, .w-mouth-o, .w-mouth-flat, .w-spark { opacity: 0; transition: opacity .15s ease; }
  .waifu.happy .w-mouth-happy, .waifu.happy .w-spark { opacity: 1; }
  .waifu.happy .w-mouth-norm, .waifu.sad .w-mouth-norm, .waifu.cover .w-mouth-norm { opacity: 0; }
  .waifu.cover .w-mouth-o { opacity: 1; }
  .waifu.sad .w-mouth-flat { opacity: 1; }
  .waifu.happy .waifu-svg { animation: w-bounce .45s ease 2; }
  @keyframes w-bounce { 0%,100% { transform: translateY(0); } 40% { transform: translateY(-9px); } }
  .waifu.sad .waifu-svg { animation: w-shake .4s ease 1; }
  @keyframes w-shake { 0%,100% { transform: translateX(0); } 25% { transform: translateX(-4px); } 75% { transform: translateX(4px); } }
  @media (prefers-reduced-motion: reduce) { .waifu-svg, .w-eye { animation: none !important; } }
</style>
</head>
<body>
<div class="box">
  <button id="theme-btn" type="button" aria-label="Sáng / tối"><svg class="ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M19.1 4.9l-1.8 1.8M6.7 17.3l-1.8 1.8"/></svg><svg class="ic-moon" viewBox="0 0 24 24" fill="currentColor"><path d="M20 13.5A8.5 8.5 0 1 1 10.5 4 6.8 6.8 0 0 0 20 13.5Z"/></svg></button>
  <div class="waifu waifu-login" id="waifu"><svg class="waifu-svg" viewBox="0 0 200 212" aria-hidden="true">
  <defs>
    <linearGradient id="wHair" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#7ee7fc"/><stop offset=".55" stop-color="#38b6cf"/><stop offset="1" stop-color="#1b8fb0"/>
    </linearGradient>
    <linearGradient id="wDress" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2a3060"/><stop offset="1" stop-color="#1b1f42"/>
    </linearGradient>
  </defs>
  <path fill="url(#wHair)" d="M100 20c-34 0-50 24-50 56 0 22 3 40 1 62l14 0c-1-18-1-34 1-48l68 0c2 14 2 30 1 48l14 0c-2-22 1-40 1-62 0-32-16-56-50-56z"/>
  <rect x="45" y="102" width="13" height="58" rx="6.5" fill="url(#wHair)"/>
  <rect x="142" y="102" width="13" height="58" rx="6.5" fill="url(#wHair)"/>
  <rect x="93" y="108" width="14" height="13" rx="4" fill="#ffd9c2"/>
  <path fill="url(#wDress)" d="M100 120c-20 0-30 10-34 30l-4 34 76 0-4-34c-4-20-14-30-34-30z"/>
  <path fill="#eafcff" d="M86 122l14 12 14-12-5-6-9 7-9-7z"/>
  <g transform="translate(100 143)"><path d="M0 0 L-11 -6 L-11 6 Z M0 0 L11 -6 L11 6 Z" fill="#f472b6"/><circle r="3.4" fill="#ec4899"/></g>
  <g class="w-arm"><path fill="url(#wDress)" d="M66 128c-8 2-13 10-14 22l-1 14 12 2 3-14c1-8 3-14 6-18z"/><circle cx="57" cy="168" r="7.5" fill="#ffe9db"/></g>
  <g class="w-arm"><path fill="url(#wDress)" d="M134 128c8 2 13 10 14 22l1 14-12 2-3-14c-1-8-3-14-6-18z"/><circle cx="143" cy="168" r="7.5" fill="#ffe9db"/></g>
  <circle cx="66" cy="90" r="6" fill="#ffe9db"/><circle cx="134" cy="90" r="6" fill="#ffe9db"/>
  <ellipse cx="100" cy="88" rx="34" ry="30" fill="#ffe9db"/>
  <g class="w-eye"><ellipse cx="85" cy="92" rx="8" ry="10" fill="#ffffff"/><g class="w-pupil"><circle cx="85" cy="92" r="5.6" fill="#0e7490"/><circle cx="85" cy="92.5" r="2.8" fill="#17203a"/><circle cx="83.2" cy="89.8" r="1.7" fill="#ffffff"/><circle cx="87" cy="95" r="1" fill="#a5f3fc"/></g></g>
  <g class="w-eye"><ellipse cx="115" cy="92" rx="8" ry="10" fill="#ffffff"/><g class="w-pupil"><circle cx="115" cy="92" r="5.6" fill="#0e7490"/><circle cx="115" cy="92.5" r="2.8" fill="#17203a"/><circle cx="113.2" cy="89.8" r="1.7" fill="#ffffff"/><circle cx="117" cy="95" r="1" fill="#a5f3fc"/></g></g>
  <path d="M76 76q9-5 18 0 M106 76q9-5 18 0" stroke="#9a5b43" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  <ellipse cx="76" cy="105" rx="6" ry="3.4" fill="#fda4af" opacity=".5"/>
  <ellipse cx="124" cy="105" rx="6" ry="3.4" fill="#fda4af" opacity=".5"/>
  <path class="w-mouth-norm" d="M94 106q6 5 12 0" stroke="#c2607a" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  <path class="w-mouth-happy" d="M92 104q8 10 16 0q-8 3-16 0z" fill="#c2607a"/>
  <path class="w-mouth-flat" d="M94 108h12" stroke="#c2607a" stroke-width="2.4" stroke-linecap="round"/>
  <circle class="w-mouth-o" cx="100" cy="108" r="3" fill="#c2607a"/>
  <path fill="url(#wHair)" d="M65 84c-2-26 14-40 35-40s37 14 35 40c-6-12-11-16-15-8-2-10-8-14-12-6-3-8-13-8-16 0-4-8-10-4-12 6-4-8-9-4-15-8z"/>
  <path d="M100 40c-2-12 8-20 18-16" stroke="#38b6cf" stroke-width="4.5" fill="none" stroke-linecap="round"/>
  <g transform="translate(131 50) rotate(18)"><path d="M0 0 L-12 -7 L-12 7 Z M0 0 L12 -7 L12 7 Z" fill="#f472b6"/><circle r="3.6" fill="#ec4899"/></g>
  <g class="w-spark"><path d="M40 52l2.2 5.8 5.8 2.2-5.8 2.2L40 68l-2.2-5.8L32 60l5.8-2.2z" fill="#fde68a"/><path d="M162 74l1.8 4.6 4.6 1.8-4.6 1.8L162 87l-1.8-4.8L155.6 80.4l4.6-1.8z" fill="#fde68a"/></g>
  <g class="w-hands">
    <g><ellipse cx="85" cy="92" rx="13" ry="11" fill="#ffe9db" stroke="#f3c6ab"/><path d="M76 86q9-4 18 0 M75 93q10-4 20 0" stroke="#f3c6ab" stroke-width="1.6" fill="none"/></g>
    <g><ellipse cx="115" cy="92" rx="13" ry="11" fill="#ffe9db" stroke="#f3c6ab"/><path d="M106 86q9-4 18 0 M105 93q10-4 20 0" stroke="#f3c6ab" stroke-width="1.6" fill="none"/></g>
  </g>
</svg></div>
  <h1 data-i18n="t">IR Remote — Đăng nhập</h1>
  <p data-i18n="p">Nhập mật khẩu để vào trang điều khiển.</p>
  <p class="err">__ERR__</p>
  <form method="post" action="/login">
    <input name="pw" type="password" placeholder="Mật khẩu" data-i18n-ph="pw"
           autocomplete="current-password" autofocus>
    <button type="submit" data-i18n="b">Đăng nhập</button>
  </form>
  <details>
    <summary data-i18n="s">Hoặc mở bằng token truy cập</summary>
    <input id="tok" type="password" placeholder="Token truy cập" data-i18n-ph="tok" autocomplete="off">
    <button id="go" type="button" data-i18n="g">Vào bằng token</button>
  </details>
</div>
<script>
var L = {
  en: {t: 'IR Remote — Sign in', p: 'Enter the password to open the control page.', pw: 'Password', b: 'Sign in', s: 'Or open with an access token', tok: 'Access token', g: 'Open with token'},
  ja: {t: 'IR Remote — ログイン', p: 'パスワードを入力してコントロールページを開きます。', pw: 'パスワード', b: 'ログイン', s: 'またはアクセストークンで開く', tok: 'アクセストークン', g: 'トークンで開く'},
  zh: {t: 'IR Remote — 登录', p: '输入密码以打开控制页面。', pw: '密码', b: '登录', s: '或使用访问令牌打开', tok: '访问令牌', g: '使用令牌打开'},
  ko: {t: 'IR Remote — 로그인', p: '비밀번호를 입력해 제어 페이지를 여세요.', pw: '비밀번호', b: '로그인', s: '또는 액세스 토큰으로 열기', tok: '액세스 토큰', g: '토큰으로 열기'}
};
try {
  var lang = localStorage.getItem('ir-lang') || 'vi';
  var d = L[lang];
  if (d) {
    document.documentElement.lang = lang;
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var v = d[el.getAttribute('data-i18n')]; if (v) el.textContent = v;
    });
    document.querySelectorAll('[data-i18n-ph]').forEach(function (el) {
      var v = d[el.getAttribute('data-i18n-ph')]; if (v) el.placeholder = v;
    });
  }
} catch (e) {}
document.getElementById('go').addEventListener('click', function () {
  const v = document.getElementById('tok').value.trim();
  if (v) location.href = '/?t=' + encodeURIComponent(v);
});
document.getElementById('theme-btn').addEventListener('click', function () {
  var cur = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', cur);
  try { localStorage.setItem('ir-theme', cur); } catch (e) {}
});
var wf = document.getElementById('waifu');
if (wf) {
  var pupils = wf.querySelectorAll('.w-pupil');
  document.addEventListener('pointermove', function (e) {
    pupils.forEach(function (p) {
      var r = p.parentNode.getBoundingClientRect();
      var cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      var dx = Math.max(-2.6, Math.min(2.6, (e.clientX - cx) / 24));
      var dy = Math.max(-2.0, Math.min(2.6, (e.clientY - cy) / 24));
      p.setAttribute('transform', 'translate(' + dx.toFixed(1) + ' ' + dy.toFixed(1) + ')');
    });
  });
  [document.querySelector('input[name="pw"]'), document.getElementById('tok')].forEach(function (inp) {
    if (!inp) return;
    inp.addEventListener('focus', function () { wf.classList.add('cover'); });
    inp.addEventListener('blur', function () { wf.classList.remove('cover'); });
  });
}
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
