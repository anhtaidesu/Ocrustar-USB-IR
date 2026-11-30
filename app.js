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

// Hiệu ứng Sakuga VFX (MIT © Justin Finkelman) khi phát IR thành công:
// nổ tia + vòng sóng ngay giữa nút vừa bấm. Thư viện tự tắt khi người dùng
// bật prefers-reduced-motion; lỗi hiệu ứng không ảnh hưởng việc phát IR.
let _skThemed = false;
function sakugaBurst(el) {
  try {
    const fx = window.SakugaFX;
    if (!fx || fx.calm || !el) return;
    if (!_skThemed && fx.P) {
      fx.P.accent = '#22d3ee'; fx.P.line = '#0e7490'; fx.P.shade = '#a5f3fc';
      _skThemed = true;
    }
    const r = el.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    fx.burst(x, y, {r: Math.max(34, r.width * 0.62)});
    fx.ring(x, y, {rx: r.width * 0.55, ry: r.width * 0.3});
  } catch (e) { /* hiệu ứng lỗi thì bỏ qua */ }
}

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

// ---------- Ngôn ngữ giao diện (lưu trên trình duyệt của từng máy) ----------
const LANGS = [
  {code: 'vi', name: 'Tiếng Việt'},
  {code: 'en', name: 'English'},
  {code: 'ja', name: '日本語'},
  {code: 'zh', name: '中文'},
  {code: 'ko', name: '한국어'}
];
let LANG = 'vi';
try { LANG = localStorage.getItem('ir-lang') || 'vi'; } catch (e) {}
if (!LANGS.some(l => l.code === LANG)) LANG = 'vi';
const DAY_LABELS_I18N = {
  vi: ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'],
  en: ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'],
  ja: ['月', '火', '水', '木', '金', '土', '日'],
  zh: ['一', '二', '三', '四', '五', '六', '日'],
  ko: ['월', '화', '수', '목', '금', '토', '일']
};
const I18N = {
  vi: {
    tab_ir: 'Điều khiển IR', tab_settings: 'Cài đặt', smart_home: 'Nhà thông minh',
    ir_sub: 'Dongle Ocrustar trên PC — chọn remote để điều khiển',
    filter_prefix: 'Đang xem thiết bị thuộc:', view_all: 'Xem tất cả',
    new_remote_label: 'Tên remote / thiết bị (ví dụ: TV, Điều hòa, Quạt trần)',
    remote_name_ph: 'TV phòng khách', create_remote: 'Tạo remote',
    create_remote_hint: 'Tạo xong sẽ vào màn hình sửa để học các nút cho remote này.',
    back_all_remotes: '‹ Tất cả remote',
    use_empty: 'Remote này chưa có nút nào — bấm "Chỉnh sửa" để học nút.',
    learn_new_title: 'Học nút mới cho remote này',
    btn_name_label: 'Tên nút (ví dụ: Nguồn, Tăng âm lượng, Kênh +, 26 độ)',
    btn_name_ph: 'Nguồn', freq_label: 'Tần số sóng mang',
    freq_38: '38 kHz (phổ biến nhất)', learn_btn: 'Bắt đầu học',
    learn_hint: 'Sau khi bấm: chĩa remote thật vào dongle (cách vài cm) và bấm nút cần học ngay — dongle chờ tối đa ~15 giây. Học trùng tên nút cũ thì nút cũ được ghi đè bằng lệnh mới.',
    this_remote: 'Remote này', belongs_home: 'Thuộc nhà',
    rename_remote: 'Đổi tên remote', delete_remote: 'Xóa remote này',
    smart_sub: 'Nhóm các remote theo nhà / khu vực cho dễ quản lý',
    auto_title: 'Tự động hoá',
    auto_entry_sub: 'Macro chạy nhiều lệnh nối tiếp · Hẹn giờ tự phát lệnh',
    add_home_title: 'Thêm nhà thông minh',
    home_name_label: 'Tên nhà (ví dụ: Nhà chính, Phòng trọ, Văn phòng)',
    home_name_ph: 'Nhà chính', add_home: 'Thêm nhà',
    settings_title: 'Cài đặt chung', settings_sub: 'Thông tin và hướng dẫn cho ứng dụng IR Remote',
    theme_label: 'Chủ đề giao diện', theme_dark: 'Tối', theme_light: 'Sáng',
    support: 'Hỗ trợ', support_sub: 'Liên hệ với mình qua các kênh dưới đây',
    support_issues: 'Báo lỗi / góp ý (GitHub Issues)', back_settings: '‹ Cài đặt',
    back_smart: '‹ Nhà thông minh', auto_sub: 'Chọn một mục để quản lý',
    macro: 'Macro', schedule: 'Hẹn giờ', back_auto: '‹ Tự động hoá',
    macro_sub: 'Chạy nhiều lệnh nối tiếp bằng một chạm',
    new_macro_label: 'Tên macro mới (ví dụ: Xem phim, Đi ngủ, Buổi sáng)',
    macro_name_ph: 'Xem phim', create_macro: 'Tạo macro',
    macro_create_hint: 'Tạo xong sẽ vào màn hình sửa để ghép các bước: phát nút của các remote theo thứ tự, chèn bước chờ ở giữa.',
    sched_sub: 'App tự phát lệnh khi đến giờ đã hẹn',
    add_schedule: '+ Thêm hẹn giờ',
    sched_note: 'Hẹn giờ chỉ chạy khi chương trình web remote đang mở trên PC.',
    back_macros: '‹ Macro', run_macro: 'Chạy macro',
    add_step_title: 'Thêm bước', step_send_label: 'Phát nút của remote',
    add_send_step: 'Thêm bước phát lệnh',
    step_delay_label: 'Hoặc chờ giữa hai lệnh (giây)', add_delay_step: 'Thêm bước chờ',
    this_macro: 'Macro này', rename_macro: 'Đổi tên macro', delete_macro: 'Xóa macro này',
    back_scheds: '‹ Hẹn giờ', add_schedule_title: 'Thêm hẹn giờ',
    edit_schedule_title: 'Sửa hẹn giờ',
    sched_form_sub: 'Đến giờ đã hẹn, app tự phát lệnh đã chọn',
    sched_what: 'Phát cái gì', kind_button: 'Một nút của remote', kind_macro: 'Một macro',
    remote: 'Remote', button: 'Nút', sched_time: 'Giờ phát', sched_repeat: 'Lặp lại',
    repeat_once: 'Chỉ một lần', repeat_daily: 'Hằng ngày', repeat_custom: 'Chọn thứ…',
    sched_date: 'Ngày phát', save_schedule: 'Lưu hẹn giờ',
    ungrouped: 'Chưa phân nhóm',
    empty_no_remote: 'Chưa có remote nào — bấm ô + Thêm để tạo remote đầu tiên.',
    empty_group_no_remote: 'Nhóm này chưa có remote nào.',
    buttons_count: '{n} nút', add_tile: 'Thêm',
    enter_remote_name: 'Nhập tên remote trước đã.',
    sub_belongs: ' — thuộc {home}', sub_editing: ' — đang chỉnh sửa',
    sub_use_hint: ' — chạm vào nút để phát lệnh',
    layout_title: 'Bố cục nút', layout_sub: 'Sắp xếp nút theo lưới như remote thật.', layout_btn: 'Chỉnh bố cục', layout_hint: 'Kéo nút thả vào ô — nút tự dính vào ô kẻ cho thẳng hàng. Thả lên ô đã có nút thì hai nút đổi chỗ cho nhau.', layout_done: 'Xong', layout_reset: 'Đặt lại', confirm_reset_layout: 'Xóa bố cục đã sắp? Các nút sẽ trở về danh sách mặc định.', layout_saved: 'Đã lưu bố cục', layout_add_cluster: 'Thêm cụm điều hướng', layout_tools_hint: 'Chạm vào một ô để gắn chức năng, chỉnh kích cỡ / hình dạng; kéo để di chuyển.', layout_cluster_name: 'Cụm điều hướng', layout_size: 'Cỡ', layout_shape: 'Hình', shape_rect: 'Vuông', shape_circle: 'Tròn', shape_pill: 'Thuôn dài', layout_blocked: 'Không đặt được vào đó — đang bị nút khác chiếm.', cluster_unbound: 'Hướng này chưa gắn nút nào.', dir_up: 'Lên', dir_down: 'Xuống', dir_left: 'Trái', dir_right: 'Phải', dir_center: 'Giữa', slot_func: 'Chức năng', layout_add_slot: 'Thêm nút', slot_empty: 'Chưa gắn', use_no_layout: 'Remote này chưa có nút nào trên màn hình — vào Chỉnh sửa → Chỉnh bố cục để đặt nút từ kho lên.',
    mode_done: 'Xong — dùng remote', mode_edit: 'Chỉnh sửa',
    rename: 'Đổi tên', del: 'Xóa',
    empty_no_buttons_edit: 'Chưa có nút nào — học nút ở form bên dưới.',
    sent_toast: 'Đã phát: {name}', prompt_btn_name: 'Tên mới cho nút:',
    confirm_delete_btn: 'Xóa nút "{name}"?',
    learning: 'Đang chờ tín hiệu...',
    learn_toast: 'Chĩa remote vào dongle và bấm nút "{name}" NGAY bây giờ!',
    enter_btn_name: 'Nhập tên nút trước đã.',
    prompt_remote_name: 'Tên mới cho remote:',
    confirm_delete_remote: 'Xóa hẳn remote "{name}" và mọi nút trong đó?',
    enter_home_name: 'Nhập tên nhà trước đã.',
    view: 'Xem', close: 'Đóng', add_control: 'Thêm điều khiển',
    confirm_delete_home: 'Xóa nhà "{name}"? Các remote trong nhà này sẽ thành "Chưa phân nhóm", không bị xóa.',
    devices_count: '{n} remote / thiết bị',
    picker_title: 'Thêm điều khiển vào "{home}"',
    picker_note: 'Chọn trong các điều khiển đã học. Mỗi điều khiển chỉ thuộc một nhà — đã ở nhà khác thì phải bỏ ra khỏi nhà đó trước.',
    picker_empty: 'Chưa có điều khiển nào — tạo và học remote ở tab Điều khiển IR trước.',
    in_this_home: 'Đang ở nhà này', remove_from_home: 'Bỏ ra', add_into: 'Thêm vào',
    belongs_to: 'Đã thuộc "{home}"',
    empty_no_home: 'Chưa có nhà nào — thêm nhà đầu tiên ở form bên dưới.',
    row_lang: 'Ngôn ngữ', row_qna: 'QnA', row_guide: 'Hướng dẫn sử dụng',
    row_advanced: 'Cài đặt nâng cao', row_privacy: 'Cài đặt quyền riêng tư',
    row_about: 'Về ứng dụng này',
    row_notify: 'Thông báo hẹn giờ',
    row_mascot: 'Mascot Nihilux',
    panel_mascot: '<p>Mascot Nihilux: <b id="mascot-status"></b></p><p style="color:var(--muted); font-size:13.5px">Nihilux đồng hành ở mọi màn hình — mắt liếc theo trỏ chuột, vui mừng khi phát lệnh thành công, buồn khi lỗi. Trang đăng nhập dùng ảnh anime của nàng.</p><div style="display:flex; gap:8px"><button id="mascot-on">Bật mascot</button><button id="mascot-off">Tắt mascot</button></div>',
    mascot_on_txt: 'đang bật', mascot_off_txt: 'đang tắt', bubble_sent: ['Đã phát rồi nè~', 'Xong rồi đó!', 'Hihi, thành công~'], bubble_fail: ['Ơ, lỗi rồi...', 'Huhu, thử lại nhé'],
    panel_notify: '<p>Thông báo hệ thống khi hẹn giờ chạy: <b id="notify-status"></b></p><p style="color:var(--muted); font-size:13.5px">Bật để điện thoại/máy tính hiện popup ngay khi hẹn giờ phát lệnh. Trên iPhone cần cài trang này vào Màn hình chính (PWA) và mở app lên thì mới nhận được thông báo.</p><button id="notify-btn">Bật thông báo</button>',
    notify_on: 'đã bật', notify_off: 'chưa bật', notify_blocked: 'bị trình duyệt chặn — hãy cho phép trong cài đặt trình duyệt', notify_unsupported: 'trình duyệt này không hỗ trợ', notif_done_ok: 'Hẹn giờ {time}: đã phát {target}', notif_done_fail: 'Hẹn giờ {time}: phát {target} THẤT BẠI', notif_start: 'Hẹn giờ {time}: bắt đầu chạy {target}',
    recheck_toast: 'Đã kiểm tra lại trạng thái dongle.',
    enter_port: 'Nhập số cổng trước đã.', checking_port: 'Đang kiểm tra cổng {port}...',
    confirm_disable_prot: 'Tắt bảo vệ truy cập? Ai ở trong cùng mạng Wi-Fi cũng mở được trang điều khiển.',
    enter_current_pw: 'Nhập mật khẩu hiện tại vào ô trên trước đã.',
    confirm_clear_pw: 'Xóa mật khẩu đăng nhập? Sau khi xóa, ai mở được địa chỉ này cũng vào thẳng được.',
    data_count: '{r} remote, {b} nút, {h} nhà',
    pw_set: 'Đã đặt', pw_unset: 'Chưa đặt', prot_on: 'Đang bật', prot_off: 'Đang tắt',
    phone_link: 'Link mở trên điện thoại: ',
    localhost_note: 'Trong link đang là 127.0.0.1 — thay bằng địa chỉ IP của PC trong mạng nhà khi mở trên điện thoại.',
    usb_connected: 'USB: Đã kết nối', usb_disconnected: 'USB: Không có kết nối',
    bar_connected: 'Trạng thái: Đã phát hiện thiết bị',
    bar_disconnected: 'Trạng thái: Chưa phát hiện thiết bị',
    bar_prefix: 'Trạng thái: ', usb_none: 'Chưa cắm dongle',
    usb_check_fail: 'USB: Không kiểm tra được',
    bar_check_fail: 'Trạng thái: Không kiểm tra được thiết bị',
    step_delay: 'Chờ {s} giây', step_send: 'Phát: {remote} · {button}',
    sched_target_macro: 'Macro: {name}',
    repeat_once_label: 'Một lần · {date}', ran_suffix: ' · Đã chạy {when}',
    macros_empty: 'Chưa có macro nào — tạo macro để chạy nhiều lệnh nối tiếp bằng một chạm.',
    schedules_empty: 'Chưa có hẹn giờ nào.',
    run: 'Chạy', edit: 'Sửa', steps_count: '{n} bước',
    macro_steps_sub: '{n} bước — chạy theo thứ tự từ trên xuống',
    steps_empty: 'Chưa có bước nào — thêm bước phát lệnh hoặc bước chờ ở dưới.',
    confirm_delete_schedule: 'Xóa hẹn giờ {time} — {target}?',
    enter_macro_name: 'Nhập tên macro trước đã.',
    no_remote_btn: 'Chưa có remote/nút nào để thêm.',
    enter_delay: 'Nhập số giây chờ trước đã.',
    prompt_macro_name: 'Tên mới cho macro:',
    confirm_delete_macro: 'Xóa macro "{name}"? Các hẹn giờ trỏ vào macro này cũng bị xóa.',
    pick_time_first: 'Chọn giờ hẹn trước đã.',
    past_toast: 'Không đặt lịch vào quá khứ được — chọn ngày giờ trong tương lai.',
    no_remote_btn_sched: 'Chưa có remote/nút nào để hẹn.',
    no_macro_sched: 'Chưa có macro nào để hẹn — tạo macro trước đã.',
    macros_count_hub: '{n} macro', scheds_count_hub: '{n} hẹn giờ',
    guide_html: '<p><b>Hướng dẫn sử dụng nhanh</b></p><ol><li>Cắm dongle Ocrustar vào PC, mở ứng dụng này — thanh Trạng thái ở tab Điều khiển IR báo xanh là đã nhận dongle.</li><li>Tạo remote: ở tab Điều khiển IR, bấm ô <b>+ Thêm</b>, đặt tên thiết bị (TV, Điều hòa...).</li><li>Học nút: trong màn hình sửa của remote, nhập tên nút rồi bấm <b>Bắt đầu học</b>, chĩa remote thật vào dongle và bấm nút cần học.</li><li>Điều khiển: mở remote, chạm vào nút là lệnh được phát qua dongle. Điện thoại và PC phải cùng mạng Wi-Fi.</li><li>Nhóm theo nhà: ở tab Nhà thông minh, tạo nhà rồi bấm <b>Thêm điều khiển</b> để đưa các remote đã học vào nhà đó. Mỗi remote chỉ thuộc một nhà — muốn chuyển nhà thì bỏ ra khỏi nhà cũ trước.</li><li>Tự động hoá: mở mục <b>Tự động hoá</b> trong tab Nhà thông minh, tạo macro để ghép nhiều lệnh chạy nối tiếp (ví dụ: bật TV → chờ 2 giây → mở điều hòa), và đặt hẹn giờ để app tự phát lệnh vào giờ đã chọn. Hẹn giờ chỉ chạy khi chương trình đang mở trên PC.</li></ol><p>Nếu trạng thái cứ báo đỏ: kiểm tra dongle đã cắm chặt chưa và đã ép driver WinUSB bằng Zadig cho "Smart IR Blaster" chưa.</p>',
    about_html: '<p><b>Về ứng dụng này</b></p><p>IR Remote — điều khiển hồng ngoại qua dongle Ocrustar EKX5S-T cắm trên PC, chạy driver mã nguồn mở Ocrustar-USB-IR. Dữ liệu remote lưu ngay trên PC trong file remotes.json, không gửi đi đâu.</p><p>Trạng thái dongle hiện tại: <b id="about-usb">đang kiểm tra...</b></p><p>Phiên bản: <b id="about-version"></b></p><img src="/nihilux.webp" alt="Nihilux" style="width:100%; border-radius:14px; margin:6px 0 2px"><p>Tác giả: <b>Anh Tài (anhtaidesu)</b></p>',
    panel_faq: '<p><b>Dongle không được phát hiện (trạng thái đỏ)?</b><br>Cắm chặt dongle vào PC, kiểm tra đã ép WinUSB bằng Zadig cho "Smart IR Blaster" (045C:0132) chưa, đợi vài giây để trạng thái tự cập nhật.</p><p><b>Học lệnh mà dongle không bắt được?</b><br>Chĩa remote thật thẳng vào mặt dongle, cách vài cm, bấm nút ngay khi bắt đầu học; tránh ánh nắng/đèn mạnh chiếu trực tiếp và kiểm tra pin remote.</p><p><b>Điện thoại mở không được trang điều khiển?</b><br>Điện thoại và PC phải cùng một mạng Wi-Fi. Nếu Windows Firewall có hỏi, chọn cho phép Python trên mạng Private.</p><p><b>Phát lệnh mà thiết bị không phản hồi?</b><br>Thử học lại nút đó và đặt dongle hướng thẳng về thiết bị, không bị che khuất. Một số thiết bị dùng sóng mang 56 kHz — chọn lại tần số lúc học.</p><p><b>Dữ liệu của tôi lưu ở đâu?</b><br>Ngay trên PC, trong file remotes.json cạnh chương trình. Không tài khoản, không gửi đi đâu.</p>',
    panel_privacy: '<p>Ứng dụng chạy hoàn toàn trên PC của bạn, trong mạng nhà của bạn: không cần tài khoản, không kết nối máy chủ bên ngoài, dữ liệu remote chỉ lưu trong file remotes.json trên PC.</p><p>Bạn đặt được mật khẩu đăng nhập trong mục Cài đặt nâng cao. Nếu mở cổng của ứng dụng ra internet thì bắt buộc đặt mật khẩu trước — và lưu ý dữ liệu truyền qua HTTP không được mã hóa.</p>',
    panel_advanced: '<p>Cổng máy chủ hiện tại: <b id="adv-port"></b></p><label>Đổi sang cổng khác (1024 – 65535)</label><div style="display:flex; gap:8px"><input id="new-port" type="number" min="1024" max="65535" style="flex:1"><button id="save-port-btn" style="white-space:nowrap">Kiểm tra &amp; lưu</button></div><div id="adv-port-msg" style="margin-top:8px; font-size:13.5px"></div><p style="margin-top:14px">Địa chỉ đang mở: <b id="adv-host"></b></p><p>Trạng thái dongle: <b id="adv-usb">đang kiểm tra...</b></p><p>Dữ liệu đã lưu: <b id="adv-count"></b></p><button id="adv-recheck">Kiểm tra lại trạng thái dongle</button><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>Bảo vệ truy cập: <b id="prot-status"></b></p><p style="color:var(--muted); font-size:13.5px">Khi bật, mở trang điều khiển phải có token. Nên bật nếu mạng Wi-Fi nhà có người ngoài dùng chung.</p><div id="prot-info" style="font-size:13.5px; word-break:break-all"></div><div style="display:flex; gap:8px; margin-top:8px"><button id="prot-enable">Bật bảo vệ</button><button id="prot-disable" class="danger">Tắt bảo vệ</button></div></div><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>Mật khẩu đăng nhập: <b id="pw-status"></b></p><p style="color:var(--muted); font-size:13.5px">Đặt mật khẩu thì mở trang điều khiển phải đăng nhập — bắt buộc nên đặt trước khi mở cổng ra internet. Cũng đặt được ngay trên PC bằng lệnh: python web_remote.py --set-password</p><input id="pw-current" type="password" placeholder="Mật khẩu hiện tại (chưa đặt thì bỏ trống)" autocomplete="current-password"><input id="pw-new" type="password" placeholder="Mật khẩu mới (ít nhất 6 ký tự)" autocomplete="new-password"><div style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap"><button id="pw-save">Lưu mật khẩu</button><button id="pw-clear" class="danger">Xóa mật khẩu</button><button id="logout-btn">Đăng xuất</button></div><div id="pw-msg" style="margin-top:8px; font-size:13.5px"></div></div>'
  },
  en: {
    tab_ir: 'IR Control', tab_settings: 'Settings', smart_home: 'Smart Home',
    ir_sub: 'Ocrustar dongle on your PC — pick a remote to control',
    filter_prefix: 'Viewing devices in:', view_all: 'View all',
    new_remote_label: 'Remote / device name (e.g. TV, Air conditioner, Ceiling fan)',
    remote_name_ph: 'Living room TV', create_remote: 'Create remote',
    create_remote_hint: 'After creating, you go to the edit screen to learn buttons for this remote.',
    back_all_remotes: '‹ All remotes',
    use_empty: 'This remote has no buttons yet — tap "Edit" to learn buttons.',
    learn_new_title: 'Learn a new button for this remote',
    btn_name_label: 'Button name (e.g. Power, Volume up, Channel +, 26 degrees)',
    btn_name_ph: 'Power', freq_label: 'Carrier frequency',
    freq_38: '38 kHz (most common)', learn_btn: 'Start learning',
    learn_hint: 'After tapping: point the real remote at the dongle (a few cm away) and press the button right away — the dongle waits up to ~15 seconds. Learning with the same name overwrites the old button.',
    this_remote: 'This remote', belongs_home: 'Belongs to home',
    rename_remote: 'Rename remote', delete_remote: 'Delete this remote',
    smart_sub: 'Group remotes by home / area for easier management',
    auto_title: 'Automation',
    auto_entry_sub: 'Macros run commands in sequence · Schedules send commands on time',
    add_home_title: 'Add a smart home',
    home_name_label: 'Home name (e.g. Main house, Rental room, Office)',
    home_name_ph: 'Main house', add_home: 'Add home',
    settings_title: 'General settings', settings_sub: 'Information and guides for the IR Remote app',
    theme_label: 'Interface theme', theme_dark: 'Dark', theme_light: 'Light',
    support: 'Support', support_sub: 'Reach me through the channels below',
    support_issues: 'Report a bug / feedback (GitHub Issues)', back_settings: '‹ Settings',
    back_smart: '‹ Smart Home', auto_sub: 'Pick a section to manage',
    macro: 'Macros', schedule: 'Schedules', back_auto: '‹ Automation',
    macro_sub: 'Run many commands in sequence with one tap',
    new_macro_label: 'New macro name (e.g. Movie night, Bedtime, Morning)',
    macro_name_ph: 'Movie night', create_macro: 'Create macro',
    macro_create_hint: 'After creating, you go to the edit screen to chain steps: send buttons of remotes in order, with wait steps in between.',
    sched_sub: 'The app sends the command when the set time comes',
    add_schedule: '+ Add schedule',
    sched_note: 'Schedules only run while the web remote program is open on the PC.',
    back_macros: '‹ Macros', run_macro: 'Run macro',
    add_step_title: 'Add a step', step_send_label: 'Send a remote button',
    add_send_step: 'Add send step',
    step_delay_label: 'Or wait between two commands (seconds)', add_delay_step: 'Add wait step',
    this_macro: 'This macro', rename_macro: 'Rename macro', delete_macro: 'Delete this macro',
    back_scheds: '‹ Schedules', add_schedule_title: 'Add schedule',
    edit_schedule_title: 'Edit schedule',
    sched_form_sub: 'When the set time comes, the app sends the chosen command',
    sched_what: 'What to send', kind_button: 'A remote button', kind_macro: 'A macro',
    remote: 'Remote', button: 'Button', sched_time: 'Send time', sched_repeat: 'Repeat',
    repeat_once: 'Once only', repeat_daily: 'Daily', repeat_custom: 'Pick days…',
    sched_date: 'Send date', save_schedule: 'Save schedule',
    ungrouped: 'Ungrouped',
    empty_no_remote: 'No remotes yet — tap the + Add tile to create your first remote.',
    empty_group_no_remote: 'This group has no remotes yet.',
    buttons_count: '{n} buttons', add_tile: 'Add',
    enter_remote_name: 'Enter a remote name first.',
    sub_belongs: ' — in {home}', sub_editing: ' — editing',
    sub_use_hint: ' — tap a button to send',
    layout_title: 'Button layout', layout_sub: 'Arrange buttons on a grid, like a real remote.', layout_btn: 'Edit layout', layout_hint: 'Drag a button onto a cell — it snaps to the grid so everything stays aligned. Dropping onto an occupied cell swaps the two buttons.', layout_done: 'Done', layout_reset: 'Reset', confirm_reset_layout: 'Clear the custom layout? Buttons return to the default list.', layout_saved: 'Layout saved', layout_add_cluster: 'Add navigation cluster', layout_tools_hint: 'Tap a tile to bind its function, resize / reshape it; drag to move it.', layout_cluster_name: 'Navigation cluster', layout_size: 'Size', layout_shape: 'Shape', shape_rect: 'Square', shape_circle: 'Circle', shape_pill: 'Pill', layout_blocked: 'Cannot place it there — another button is in the way.', cluster_unbound: 'This direction has no button bound yet.', dir_up: 'Up', dir_down: 'Down', dir_left: 'Left', dir_right: 'Right', dir_center: 'Center', slot_func: 'Function', layout_add_slot: 'Add button', slot_empty: 'Unbound', use_no_layout: 'No buttons on this remote\'s face yet — go to Edit → Edit layout to place buttons from the pool.',
    mode_done: 'Done — use remote', mode_edit: 'Edit',
    rename: 'Rename', del: 'Delete',
    empty_no_buttons_edit: 'No buttons yet — learn buttons in the form below.',
    sent_toast: 'Sent: {name}', prompt_btn_name: 'New name for the button:',
    confirm_delete_btn: 'Delete button "{name}"?',
    learning: 'Waiting for signal...',
    learn_toast: 'Point the remote at the dongle and press "{name}" RIGHT NOW!',
    enter_btn_name: 'Enter a button name first.',
    prompt_remote_name: 'New name for the remote:',
    confirm_delete_remote: 'Delete remote "{name}" and all its buttons for good?',
    enter_home_name: 'Enter a home name first.',
    view: 'View', close: 'Close', add_control: 'Add control',
    confirm_delete_home: 'Delete home "{name}"? Its remotes become "Ungrouped" — they are not deleted.',
    devices_count: '{n} remotes / devices',
    picker_title: 'Add controls to "{home}"',
    picker_note: 'Pick from learned controls. Each control belongs to only one home — if it is in another home, remove it from there first.',
    picker_empty: 'No controls yet — create and learn remotes in the IR Control tab first.',
    in_this_home: 'In this home', remove_from_home: 'Remove', add_into: 'Add',
    belongs_to: 'In "{home}"',
    empty_no_home: 'No homes yet — add your first home in the form below.',
    row_lang: 'Language', row_qna: 'QnA', row_guide: 'User guide',
    row_advanced: 'Advanced settings', row_privacy: 'Privacy settings',
    row_about: 'About this app',
    row_notify: 'Schedule notifications',
    row_mascot: 'Nihilux Mascot',
    panel_mascot: '<p>Nihilux mascot: <b id="mascot-status"></b></p><p style="color:var(--muted); font-size:13.5px">Nihilux accompanies every screen — her eyes follow your cursor, she celebrates successful sends and sulks at errors. The sign-in page features her anime portrait.</p><div style="display:flex; gap:8px"><button id="mascot-on">Turn on</button><button id="mascot-off">Turn off</button></div>',
    mascot_on_txt: 'on', mascot_off_txt: 'off', bubble_sent: ['Sent it~', 'Done!', 'Hehe, it worked~'], bubble_fail: ['Oh no, it failed...', 'Oops — try again'],
    panel_notify: '<p>System notification when a schedule fires: <b id="notify-status"></b></p><p style="color:var(--muted); font-size:13.5px">Turn this on to get a popup the moment a schedule sends its command. On iPhone, install this page to the Home Screen (PWA) and keep the app open to receive notifications.</p><button id="notify-btn">Enable notifications</button>',
    notify_on: 'on', notify_off: 'off', notify_blocked: 'blocked by the browser — allow it in the browser settings', notify_unsupported: 'not supported by this browser', notif_done_ok: 'Schedule {time}: sent {target}', notif_done_fail: 'Schedule {time}: FAILED to send {target}', notif_start: 'Schedule {time}: starting {target}',
    recheck_toast: 'Dongle status rechecked.',
    enter_port: 'Enter a port number first.', checking_port: 'Checking port {port}...',
    confirm_disable_prot: 'Turn off access protection? Anyone on the same Wi-Fi can open the control page.',
    enter_current_pw: 'Enter the current password in the field above first.',
    confirm_clear_pw: 'Remove the login password? After removal, anyone who can open this address gets straight in.',
    data_count: '{r} remotes, {b} buttons, {h} homes',
    pw_set: 'Set', pw_unset: 'Not set', prot_on: 'On', prot_off: 'Off',
    phone_link: 'Link to open on your phone: ',
    localhost_note: 'The link contains 127.0.0.1 — replace it with the PC local network IP when opening on your phone.',
    usb_connected: 'USB: Connected', usb_disconnected: 'USB: Not connected',
    bar_connected: 'Status: Device detected',
    bar_disconnected: 'Status: No device detected',
    bar_prefix: 'Status: ', usb_none: 'Dongle not plugged in',
    usb_check_fail: 'USB: Cannot check',
    bar_check_fail: 'Status: Cannot check the device',
    step_delay: 'Wait {s}s', step_send: 'Send: {remote} · {button}',
    sched_target_macro: 'Macro: {name}',
    repeat_once_label: 'Once · {date}', ran_suffix: ' · Ran {when}',
    macros_empty: 'No macros yet — create a macro to run many commands in sequence with one tap.',
    schedules_empty: 'No schedules yet.',
    run: 'Run', edit: 'Edit', steps_count: '{n} steps',
    macro_steps_sub: '{n} steps — run in order from top to bottom',
    steps_empty: 'No steps yet — add a send step or a wait step below.',
    confirm_delete_schedule: 'Delete schedule {time} — {target}?',
    enter_macro_name: 'Enter a macro name first.',
    no_remote_btn: 'No remote/button to add yet.',
    enter_delay: 'Enter the wait seconds first.',
    prompt_macro_name: 'New name for the macro:',
    confirm_delete_macro: 'Delete macro "{name}"? Schedules pointing to this macro are also deleted.',
    pick_time_first: 'Pick a time first.',
    past_toast: 'Cannot schedule in the past — pick a future date and time.',
    no_remote_btn_sched: 'No remote/button to schedule yet.',
    no_macro_sched: 'No macro to schedule yet — create a macro first.',
    macros_count_hub: '{n} macros', scheds_count_hub: '{n} schedules',
    guide_html: '<p><b>Quick user guide</b></p><ol><li>Plug the Ocrustar dongle into the PC and open this app — the Status bar in the IR Control tab turning green means the dongle is detected.</li><li>Create a remote: in the IR Control tab, tap the <b>+ Add</b> tile and name the device (TV, Air conditioner...).</li><li>Learn buttons: in the remote edit screen, enter a button name and tap <b>Start learning</b>, point the real remote at the dongle and press the button to learn.</li><li>Control: open a remote and tap a button — the command is sent through the dongle. Phone and PC must be on the same Wi-Fi network.</li><li>Group by home: in the Smart Home tab, create a home, then tap <b>Add control</b> to bring learned remotes into it. Each remote belongs to only one home — to move it, remove it from the old home first.</li><li>Automation: open <b>Automation</b> in the Smart Home tab, create macros to chain commands (e.g. turn on TV → wait 2 seconds → turn on AC), and set schedules so the app sends commands at chosen times. Schedules only run while the program is open on the PC.</li></ol><p>If the status stays red: check the dongle is plugged in firmly and that WinUSB was forced with Zadig for "Smart IR Blaster".</p>',
    about_html: '<p><b>About this app</b></p><p>IR Remote — infrared control through an Ocrustar EKX5S-T dongle plugged into the PC, running the open-source Ocrustar-USB-IR driver. Remote data is stored right on the PC in the remotes.json file and is not sent anywhere.</p><p>Current dongle status: <b id="about-usb">checking...</b></p><p>Version: <b id="about-version"></b></p><img src="/nihilux.webp" alt="Nihilux" style="width:100%; border-radius:14px; margin:6px 0 2px"><p>Author: <b>Anh Tài (anhtaidesu)</b></p>',
    panel_faq: '<p><b>Dongle not detected (red status)?</b><br>Plug the dongle firmly into the PC, check that WinUSB was forced with Zadig for "Smart IR Blaster" (045C:0132), and wait a few seconds for the status to update.</p><p><b>Learning but the dongle catches nothing?</b><br>Point the real remote straight at the dongle face, a few cm away, and press the button as soon as learning starts; avoid direct sunlight/strong lamps and check the remote batteries.</p><p><b>Phone cannot open the control page?</b><br>Phone and PC must be on the same Wi-Fi network. If Windows Firewall asks, allow Python on Private networks.</p><p><b>Command sent but the device does not respond?</b><br>Try re-learning that button and aim the dongle straight at the device, unobstructed. Some devices use a 56 kHz carrier — pick that frequency when learning.</p><p><b>Where is my data stored?</b><br>Right on the PC, in the remotes.json file next to the program. No account, nothing sent anywhere.</p>',
    panel_privacy: '<p>The app runs entirely on your PC, inside your home network: no account needed, no connection to outside servers, remote data is only stored in the remotes.json file on the PC.</p><p>You can set a login password in Advanced settings. If you open the app port to the internet, set a password first — and note that data over HTTP is not encrypted.</p>',
    panel_advanced: '<p>Current server port: <b id="adv-port"></b></p><label>Change to another port (1024 – 65535)</label><div style="display:flex; gap:8px"><input id="new-port" type="number" min="1024" max="65535" style="flex:1"><button id="save-port-btn" style="white-space:nowrap">Check &amp; save</button></div><div id="adv-port-msg" style="margin-top:8px; font-size:13.5px"></div><p style="margin-top:14px">Open at: <b id="adv-host"></b></p><p>Dongle status: <b id="adv-usb">checking...</b></p><p>Saved data: <b id="adv-count"></b></p><button id="adv-recheck">Recheck dongle status</button><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>Access protection: <b id="prot-status"></b></p><p style="color:var(--muted); font-size:13.5px">When on, opening the control page requires a token. Turn it on if your home Wi-Fi is shared with outsiders.</p><div id="prot-info" style="font-size:13.5px; word-break:break-all"></div><div style="display:flex; gap:8px; margin-top:8px"><button id="prot-enable">Enable protection</button><button id="prot-disable" class="danger">Disable protection</button></div></div><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>Login password: <b id="pw-status"></b></p><p style="color:var(--muted); font-size:13.5px">Set a password and the control page requires signing in — be sure to set one before opening the port to the internet. You can also set it on the PC with: python web_remote.py --set-password</p><input id="pw-current" type="password" placeholder="Current password (leave empty if not set)" autocomplete="current-password"><input id="pw-new" type="password" placeholder="New password (at least 6 characters)" autocomplete="new-password"><div style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap"><button id="pw-save">Save password</button><button id="pw-clear" class="danger">Remove password</button><button id="logout-btn">Sign out</button></div><div id="pw-msg" style="margin-top:8px; font-size:13.5px"></div></div>'
  },
  ja: {
    tab_ir: 'IRコントロール', tab_settings: '設定', smart_home: 'スマートホーム',
    ir_sub: 'PCに接続したOcrustarドングル — リモコンを選んで操作',
    filter_prefix: '表示中のデバイス：', view_all: 'すべて表示',
    new_remote_label: 'リモコン／デバイス名（例：テレビ、エアコン、シーリングファン）',
    remote_name_ph: 'リビングのテレビ', create_remote: 'リモコンを作成',
    create_remote_hint: '作成後は編集画面に移動し、このリモコンのボタンを学習します。',
    back_all_remotes: '‹ すべてのリモコン',
    use_empty: 'このリモコンにはまだボタンがありません — 「編集」を押して学習してください。',
    learn_new_title: 'このリモコンの新しいボタンを学習',
    btn_name_label: 'ボタン名（例：電源、音量アップ、チャンネル+、26度）',
    btn_name_ph: '電源', freq_label: '搬送周波数',
    freq_38: '38 kHz（最も一般的）', learn_btn: '学習を開始',
    learn_hint: '押したあと：実物のリモコンをドングルに向けて（数cmの距離）すぐにボタンを押してください — ドングルは最大約15秒待ちます。同じ名前で学習すると古いボタンが上書きされます。',
    this_remote: 'このリモコン', belongs_home: '所属ホーム',
    rename_remote: 'リモコンの名前を変更', delete_remote: 'このリモコンを削除',
    smart_sub: 'リモコンをホーム／エリアごとにグループ化して管理',
    auto_title: 'オートメーション',
    auto_entry_sub: 'マクロはコマンドを連続実行 · スケジュールは時刻どおりに送信',
    add_home_title: 'スマートホームを追加',
    home_name_label: 'ホーム名（例：自宅、ワンルーム、オフィス）',
    home_name_ph: '自宅', add_home: 'ホームを追加',
    settings_title: '一般設定', settings_sub: 'IR Remoteアプリの情報とガイド',
    theme_label: '画面テーマ', theme_dark: 'ダーク', theme_light: 'ライト',
    support: 'サポート', support_sub: '以下のチャンネルからご連絡ください',
    support_issues: 'バグ報告／フィードバック（GitHub Issues）', back_settings: '‹ 設定',
    back_smart: '‹ スマートホーム', auto_sub: '管理する項目を選択',
    macro: 'マクロ', schedule: 'スケジュール', back_auto: '‹ オートメーション',
    macro_sub: 'ワンタップで複数のコマンドを連続実行',
    new_macro_label: '新しいマクロ名（例：映画、就寝、朝）',
    macro_name_ph: '映画', create_macro: 'マクロを作成',
    macro_create_hint: '作成後は編集画面でステップを組みます：リモコンのボタンを順番に送信し、間に待機を挟みます。',
    sched_sub: '設定した時刻になるとアプリが自動で送信',
    add_schedule: '+ スケジュールを追加',
    sched_note: 'スケジュールはPCでWebリモートが起動している間だけ動作します。',
    back_macros: '‹ マクロ', run_macro: 'マクロを実行',
    add_step_title: 'ステップを追加', step_send_label: 'リモコンのボタンを送信',
    add_send_step: '送信ステップを追加',
    step_delay_label: 'または2つのコマンドの間に待機（秒）', add_delay_step: '待機ステップを追加',
    this_macro: 'このマクロ', rename_macro: 'マクロの名前を変更', delete_macro: 'このマクロを削除',
    back_scheds: '‹ スケジュール', add_schedule_title: 'スケジュールを追加',
    edit_schedule_title: 'スケジュールを編集',
    sched_form_sub: '設定した時刻になると、選んだコマンドを自動送信',
    sched_what: '送信するもの', kind_button: 'リモコンのボタン', kind_macro: 'マクロ',
    remote: 'リモコン', button: 'ボタン', sched_time: '送信時刻', sched_repeat: '繰り返し',
    repeat_once: '1回のみ', repeat_daily: '毎日', repeat_custom: '曜日を選ぶ…',
    sched_date: '送信日', save_schedule: 'スケジュールを保存',
    ungrouped: '未分類',
    empty_no_remote: 'リモコンがまだありません — 「+ 追加」タイルを押して最初のリモコンを作成してください。',
    empty_group_no_remote: 'このグループにはリモコンがありません。',
    buttons_count: '{n} ボタン', add_tile: '追加',
    enter_remote_name: '先にリモコン名を入力してください。',
    sub_belongs: ' — {home}に所属', sub_editing: ' — 編集中',
    sub_use_hint: ' — ボタンをタップして送信',
    layout_title: 'ボタン配置', layout_sub: '本物のリモコンのようにグリッドへ配置。', layout_btn: '配置を編集', layout_hint: 'ボタンをセルへドラッグするとグリッドに吸着してきれいに並びます。埋まっているセルに落とすと2つのボタンが入れ替わります。', layout_done: '完了', layout_reset: 'リセット', confirm_reset_layout: 'カスタム配置を消去しますか？ボタンは既定のリスト表示に戻ります。', layout_saved: '配置を保存しました', layout_add_cluster: '十字キーを追加', layout_tools_hint: 'セルをタップすると機能の割り当て、サイズ／形の変更ができ、ドラッグで移動できます。', layout_cluster_name: '十字キー', layout_size: 'サイズ', layout_shape: '形', shape_rect: '四角', shape_circle: '丸', shape_pill: 'ピル型', layout_blocked: 'そこには置けません — 別のボタンがあります。', cluster_unbound: 'この方向にはまだボタンが割り当てられていません。', dir_up: '上', dir_down: '下', dir_left: '左', dir_right: '右', dir_center: '中央', slot_func: '機能', layout_add_slot: 'ボタンを追加', slot_empty: '未割当', use_no_layout: 'このリモコンの画面にはまだボタンがありません — 編集 → 配置を編集 からプールのボタンを配置してください。',
    mode_done: '完了 — リモコンを使う', mode_edit: '編集',
    rename: '名前変更', del: '削除',
    empty_no_buttons_edit: 'ボタンがまだありません — 下のフォームで学習してください。',
    sent_toast: '送信しました：{name}', prompt_btn_name: 'ボタンの新しい名前：',
    confirm_delete_btn: 'ボタン「{name}」を削除しますか？',
    learning: '信号を待っています...',
    learn_toast: 'リモコンをドングルに向けて「{name}」を今すぐ押してください！',
    enter_btn_name: '先にボタン名を入力してください。',
    prompt_remote_name: 'リモコンの新しい名前：',
    confirm_delete_remote: 'リモコン「{name}」とそのすべてのボタンを完全に削除しますか？',
    enter_home_name: '先にホーム名を入力してください。',
    view: '表示', close: '閉じる', add_control: 'コントロールを追加',
    confirm_delete_home: 'ホーム「{name}」を削除しますか？中のリモコンは「未分類」になり、削除はされません。',
    devices_count: '{n} リモコン／デバイス',
    picker_title: '「{home}」にコントロールを追加',
    picker_note: '学習済みのコントロールから選びます。各コントロールは1つのホームにだけ所属します — 別のホームにある場合は先に外してください。',
    picker_empty: 'コントロールがまだありません — IRコントロールタブでリモコンを作成・学習してください。',
    in_this_home: 'このホームに所属', remove_from_home: '外す', add_into: '追加',
    belongs_to: '「{home}」に所属',
    empty_no_home: 'ホームがまだありません — 下のフォームで最初のホームを追加してください。',
    row_lang: '言語', row_qna: 'QnA', row_guide: '使い方ガイド',
    row_advanced: '詳細設定', row_privacy: 'プライバシー設定',
    row_about: 'このアプリについて',
    row_notify: 'スケジュールの通知',
    row_mascot: 'ニヒリクス・マスコット',
    panel_mascot: '<p>ニヒリクス・マスコット：<b id="mascot-status"></b></p><p style="color:var(--muted); font-size:13.5px">ニヒリクスがいつもそばにいます。目がカーソルを追いかけ、送信成功で喜び、失敗するとしょんぼりします。ログインページには彼女のアニメイラストが表示されます。</p><div style="display:flex; gap:8px"><button id="mascot-on">オンにする</button><button id="mascot-off">オフにする</button></div>',
    mascot_on_txt: 'オン', mascot_off_txt: 'オフ', bubble_sent: ['送ったよ〜', 'できた！', 'えへへ、成功〜'], bubble_fail: ['あれ、失敗…', 'もう一回やってみて'],
    panel_notify: '<p>スケジュール実行時のシステム通知：<b id="notify-status"></b></p><p style="color:var(--muted); font-size:13.5px">オンにすると、スケジュールがコマンドを送信した瞬間にポップアップが表示されます。iPhoneではホーム画面に追加（PWA）して、アプリを開いている必要があります。</p><button id="notify-btn">通知をオンにする</button>',
    notify_on: 'オン', notify_off: 'オフ', notify_blocked: 'ブラウザにブロックされています — ブラウザ設定で許可してください', notify_unsupported: 'このブラウザは対応していません', notif_done_ok: 'スケジュール {time}：{target} を送信しました', notif_done_fail: 'スケジュール {time}：{target} の送信に失敗しました', notif_start: 'スケジュール {time}：{target} を開始します',
    recheck_toast: 'ドングルの状態を再確認しました。',
    enter_port: '先にポート番号を入力してください。', checking_port: 'ポート {port} を確認中...',
    confirm_disable_prot: 'アクセス保護をオフにしますか？同じWi-Fi内の誰でもコントロールページを開けます。',
    enter_current_pw: '先に上の欄へ現在のパスワードを入力してください。',
    confirm_clear_pw: 'ログインパスワードを削除しますか？削除後はこのアドレスを開ける人がそのまま入れるようになります。',
    data_count: 'リモコン {r} 件、ボタン {b} 件、ホーム {h} 件',
    pw_set: '設定済み', pw_unset: '未設定', prot_on: 'オン', prot_off: 'オフ',
    phone_link: 'スマホで開くリンク：',
    localhost_note: 'リンク内の 127.0.0.1 は、スマホで開くときはPCのローカルIPに置き換えてください。',
    usb_connected: 'USB：接続済み', usb_disconnected: 'USB：未接続',
    bar_connected: '状態：デバイスを検出',
    bar_disconnected: '状態：デバイス未検出',
    bar_prefix: '状態：', usb_none: 'ドングル未接続',
    usb_check_fail: 'USB：確認できません',
    bar_check_fail: '状態：デバイスを確認できません',
    step_delay: '{s}秒待つ', step_send: '送信：{remote} · {button}',
    sched_target_macro: 'マクロ：{name}',
    repeat_once_label: '1回 · {date}', ran_suffix: ' · 実行済み {when}',
    macros_empty: 'マクロがまだありません — マクロを作るとワンタップで複数のコマンドを連続実行できます。',
    schedules_empty: 'スケジュールはまだありません。',
    run: '実行', edit: '編集', steps_count: '{n} ステップ',
    macro_steps_sub: '{n} ステップ — 上から順に実行',
    steps_empty: 'ステップがまだありません — 下で送信ステップか待機ステップを追加してください。',
    confirm_delete_schedule: 'スケジュール {time} — {target} を削除しますか？',
    enter_macro_name: '先にマクロ名を入力してください。',
    no_remote_btn: '追加できるリモコン／ボタンがありません。',
    enter_delay: '先に待機秒数を入力してください。',
    prompt_macro_name: 'マクロの新しい名前：',
    confirm_delete_macro: 'マクロ「{name}」を削除しますか？このマクロを指すスケジュールも削除されます。',
    pick_time_first: '先に時刻を選んでください。',
    past_toast: '過去の日時には設定できません — 未来の日時を選んでください。',
    no_remote_btn_sched: 'スケジュールできるリモコン／ボタンがありません。',
    no_macro_sched: 'スケジュールできるマクロがありません — 先にマクロを作成してください。',
    macros_count_hub: 'マクロ {n} 件', scheds_count_hub: 'スケジュール {n} 件',
    guide_html: '<p><b>クイックガイド</b></p><ol><li>OcrustarドングルをPCに挿してこのアプリを開きます — IRコントロールタブの状態バーが緑になればドングル検出済みです。</li><li>リモコン作成：IRコントロールタブで <b>+ 追加</b> タイルを押し、デバイス名（テレビ、エアコンなど）を付けます。</li><li>ボタン学習：リモコンの編集画面でボタン名を入力し <b>学習を開始</b> を押し、実物のリモコンをドングルに向けて学習したいボタンを押します。</li><li>操作：リモコンを開いてボタンをタップすると、ドングル経由でコマンドが送信されます。スマホとPCは同じWi-Fiネットワークに必要です。</li><li>ホームでグループ化：スマートホームタブでホームを作成し、<b>コントロールを追加</b> で学習済みリモコンを入れます。各リモコンは1つのホームにだけ所属します — 移動する場合は先に元のホームから外してください。</li><li>オートメーション：スマートホームタブの <b>オートメーション</b> を開き、マクロでコマンドを連結（例：テレビON → 2秒待つ → エアコンON）、スケジュールで時刻指定の自動送信ができます。スケジュールはPCでプログラムが開いている間だけ動作します。</li></ol><p>状態が赤のままの場合：ドングルがしっかり挿さっているか、Zadigで「Smart IR Blaster」にWinUSBを適用したか確認してください。</p>',
    about_html: '<p><b>このアプリについて</b></p><p>IR Remote — PCに挿したOcrustar EKX5S-Tドングル経由で赤外線コントロールを行い、オープンソースのOcrustar-USB-IRドライバで動作します。リモコンのデータはPC上の remotes.json ファイルに保存され、外部に送信されません。</p><p>現在のドングル状態：<b id="about-usb">確認中...</b></p><p>バージョン: <b id="about-version"></b></p><img src="/nihilux.webp" alt="Nihilux" style="width:100%; border-radius:14px; margin:6px 0 2px"><p>作者: <b>Anh Tài (anhtaidesu)</b></p>',
    panel_faq: '<p><b>ドングルが検出されない（状態が赤）？</b><br>ドングルをPCにしっかり挿し、Zadigで「Smart IR Blaster」（045C:0132）にWinUSBを適用したか確認し、数秒待って状態の更新をお待ちください。</p><p><b>学習してもドングルが受信しない？</b><br>実物のリモコンをドングルの面にまっすぐ向け、数cmの距離で、学習開始と同時にボタンを押してください。直射日光や強い照明を避け、リモコンの電池も確認してください。</p><p><b>スマホでコントロールページが開けない？</b><br>スマホとPCは同じWi-Fiネットワークに必要です。Windowsファイアウォールに聞かれたら、プライベートネットワークでPythonを許可してください。</p><p><b>送信してもデバイスが反応しない？</b><br>そのボタンを学習し直し、ドングルをデバイスにまっすぐ向けて遮るものがないようにしてください。56 kHzの搬送波を使うデバイスもあります — 学習時に周波数を選び直してください。</p><p><b>データはどこに保存されますか？</b><br>PC上、プログラムの隣にある remotes.json ファイルです。アカウント不要で、外部に送信されません。</p>',
    panel_privacy: '<p>このアプリはあなたのPC上、自宅ネットワーク内だけで動作します：アカウント不要、外部サーバーへの接続なし、リモコンのデータはPCの remotes.json ファイルにのみ保存されます。</p><p>詳細設定でログインパスワードを設定できます。アプリのポートをインターネットに公開する場合は必ず先にパスワードを設定してください — またHTTP通信は暗号化されません。</p>',
    panel_advanced: '<p>現在のサーバーポート：<b id="adv-port"></b></p><label>別のポートに変更（1024 – 65535）</label><div style="display:flex; gap:8px"><input id="new-port" type="number" min="1024" max="65535" style="flex:1"><button id="save-port-btn" style="white-space:nowrap">確認して保存</button></div><div id="adv-port-msg" style="margin-top:8px; font-size:13.5px"></div><p style="margin-top:14px">開いているアドレス：<b id="adv-host"></b></p><p>ドングルの状態：<b id="adv-usb">確認中...</b></p><p>保存済みデータ：<b id="adv-count"></b></p><button id="adv-recheck">ドングルの状態を再確認</button><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>アクセス保護：<b id="prot-status"></b></p><p style="color:var(--muted); font-size:13.5px">オンにすると、コントロールページを開くのにトークンが必要になります。自宅Wi-Fiを外部の人と共有している場合はオンにしてください。</p><div id="prot-info" style="font-size:13.5px; word-break:break-all"></div><div style="display:flex; gap:8px; margin-top:8px"><button id="prot-enable">保護をオン</button><button id="prot-disable" class="danger">保護をオフ</button></div></div><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>ログインパスワード：<b id="pw-status"></b></p><p style="color:var(--muted); font-size:13.5px">パスワードを設定するとコントロールページへのログインが必要になります — ポートをインターネットに公開する前に必ず設定してください。PCで次のコマンドでも設定できます：python web_remote.py --set-password</p><input id="pw-current" type="password" placeholder="現在のパスワード（未設定なら空欄）" autocomplete="current-password"><input id="pw-new" type="password" placeholder="新しいパスワード（6文字以上）" autocomplete="new-password"><div style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap"><button id="pw-save">パスワードを保存</button><button id="pw-clear" class="danger">パスワードを削除</button><button id="logout-btn">ログアウト</button></div><div id="pw-msg" style="margin-top:8px; font-size:13.5px"></div></div>'
  },
  zh: {
    tab_ir: '红外控制', tab_settings: '设置', smart_home: '智能家居',
    ir_sub: 'PC 上的 Ocrustar 加密狗 — 选择遥控器进行控制',
    filter_prefix: '正在查看的设备：', view_all: '查看全部',
    new_remote_label: '遥控器/设备名称（例如：电视、空调、吊扇）',
    remote_name_ph: '客厅电视', create_remote: '创建遥控器',
    create_remote_hint: '创建后将进入编辑界面，为该遥控器学习按钮。',
    back_all_remotes: '‹ 全部遥控器',
    use_empty: '此遥控器还没有按钮 — 点击“编辑”来学习按钮。',
    learn_new_title: '为此遥控器学习新按钮',
    btn_name_label: '按钮名称（例如：电源、音量+、频道+、26度）',
    btn_name_ph: '电源', freq_label: '载波频率',
    freq_38: '38 kHz（最常见）', learn_btn: '开始学习',
    learn_hint: '点击后：将真实遥控器对准加密狗（距离几厘米）并立即按下要学习的按钮 — 加密狗最多等待约15秒。使用相同名称学习会覆盖旧按钮。',
    this_remote: '此遥控器', belongs_home: '所属家庭',
    rename_remote: '重命名遥控器', delete_remote: '删除此遥控器',
    smart_sub: '按家庭/区域对遥控器进行分组管理',
    auto_title: '自动化',
    auto_entry_sub: '宏按顺序运行多条命令 · 定时按时发送命令',
    add_home_title: '添加智能家居',
    home_name_label: '家庭名称（例如：主宅、出租房、办公室）',
    home_name_ph: '主宅', add_home: '添加家庭',
    settings_title: '通用设置', settings_sub: 'IR Remote 应用的信息与指南',
    theme_label: '界面主题', theme_dark: '深色', theme_light: '浅色',
    support: '支持', support_sub: '通过以下渠道联系我',
    support_issues: '报告问题/反馈（GitHub Issues）', back_settings: '‹ 设置',
    back_smart: '‹ 智能家居', auto_sub: '选择要管理的项目',
    macro: '宏', schedule: '定时', back_auto: '‹ 自动化',
    macro_sub: '一键按顺序运行多条命令',
    new_macro_label: '新宏名称（例如：看电影、睡觉、早晨）',
    macro_name_ph: '看电影', create_macro: '创建宏',
    macro_create_hint: '创建后将进入编辑界面组合步骤：按顺序发送各遥控器的按钮，中间可插入等待。',
    sched_sub: '到达设定时间时应用自动发送命令',
    add_schedule: '+ 添加定时',
    sched_note: '定时仅在 PC 上的网络遥控程序运行时才有效。',
    back_macros: '‹ 宏', run_macro: '运行宏',
    add_step_title: '添加步骤', step_send_label: '发送遥控器按钮',
    add_send_step: '添加发送步骤',
    step_delay_label: '或在两条命令之间等待（秒）', add_delay_step: '添加等待步骤',
    this_macro: '此宏', rename_macro: '重命名宏', delete_macro: '删除此宏',
    back_scheds: '‹ 定时', add_schedule_title: '添加定时',
    edit_schedule_title: '编辑定时',
    sched_form_sub: '到达设定时间时，应用自动发送所选命令',
    sched_what: '发送什么', kind_button: '遥控器的一个按钮', kind_macro: '一个宏',
    remote: '遥控器', button: '按钮', sched_time: '发送时间', sched_repeat: '重复',
    repeat_once: '仅一次', repeat_daily: '每天', repeat_custom: '选择星期…',
    sched_date: '发送日期', save_schedule: '保存定时',
    ungrouped: '未分组',
    empty_no_remote: '还没有遥控器 — 点击 + 添加磁贴创建第一个遥控器。',
    empty_group_no_remote: '此分组还没有遥控器。',
    buttons_count: '{n} 个按钮', add_tile: '添加',
    enter_remote_name: '请先输入遥控器名称。',
    sub_belongs: ' — 属于{home}', sub_editing: ' — 正在编辑',
    sub_use_hint: ' — 点击按钮发送命令',
    layout_title: '按钮布局', layout_sub: '像真实遥控器一样把按钮排在网格上。', layout_btn: '编辑布局', layout_hint: '把按钮拖到格子里——会自动吸附对齐。放到已有按钮的格子上时，两个按钮会交换位置。', layout_done: '完成', layout_reset: '重置', confirm_reset_layout: '要清除自定义布局吗？按钮将恢复默认列表。', layout_saved: '布局已保存', layout_add_cluster: '添加导航键组', layout_tools_hint: '点按格子可绑定功能、调整大小／形状；拖动可移动。', layout_cluster_name: '导航键组', layout_size: '大小', layout_shape: '形状', shape_rect: '方形', shape_circle: '圆形', shape_pill: '胶囊形', layout_blocked: '放不下——被其他按钮挡住了。', cluster_unbound: '这个方向还没有绑定按钮。', dir_up: '上', dir_down: '下', dir_left: '左', dir_right: '右', dir_center: '中间', slot_func: '功能', layout_add_slot: '添加按钮', slot_empty: '未绑定', use_no_layout: '这个遥控器的界面上还没有按钮——请到 编辑 → 编辑布局 从按钮库放置。',
    mode_done: '完成 — 使用遥控器', mode_edit: '编辑',
    rename: '重命名', del: '删除',
    empty_no_buttons_edit: '还没有按钮 — 在下方表单中学习按钮。',
    sent_toast: '已发送：{name}', prompt_btn_name: '按钮的新名称：',
    confirm_delete_btn: '删除按钮“{name}”吗？',
    learning: '正在等待信号...',
    learn_toast: '将遥控器对准加密狗，立即按下“{name}”！',
    enter_btn_name: '请先输入按钮名称。',
    prompt_remote_name: '遥控器的新名称：',
    confirm_delete_remote: '彻底删除遥控器“{name}”及其所有按钮吗？',
    enter_home_name: '请先输入家庭名称。',
    view: '查看', close: '关闭', add_control: '添加控制器',
    confirm_delete_home: '删除家庭“{name}”吗？其中的遥控器将变为“未分组”，不会被删除。',
    devices_count: '{n} 个遥控器/设备',
    picker_title: '向“{home}”添加控制器',
    picker_note: '从已学习的控制器中选择。每个控制器只属于一个家庭 — 如果已在其他家庭，需先从那里移除。',
    picker_empty: '还没有控制器 — 先在红外控制标签页创建并学习遥控器。',
    in_this_home: '已在此家庭', remove_from_home: '移除', add_into: '添加',
    belongs_to: '已属于“{home}”',
    empty_no_home: '还没有家庭 — 在下方表单添加第一个家庭。',
    row_lang: '语言', row_qna: 'QnA', row_guide: '使用指南',
    row_advanced: '高级设置', row_privacy: '隐私设置',
    row_about: '关于此应用',
    row_notify: '定时通知',
    row_mascot: '虚照吉祥物',
    panel_mascot: '<p>虚照吉祥物：<b id="mascot-status"></b></p><p style="color:var(--muted); font-size:13.5px">虚照陪伴每个画面——眼睛跟着光标移动，发送成功时开心庆祝，失败时会难过。登录页展示她的动漫立绘。</p><div style="display:flex; gap:8px"><button id="mascot-on">开启</button><button id="mascot-off">关闭</button></div>',
    mascot_on_txt: '已开启', mascot_off_txt: '已关闭', bubble_sent: ['发出去了哦~', '搞定！', '嘿嘿，成功啦~'], bubble_fail: ['哎呀，失败了…', '再试一次吧'],
    panel_notify: '<p>定时执行时的系统通知：<b id="notify-status"></b></p><p style="color:var(--muted); font-size:13.5px">开启后，定时发送命令的瞬间会弹出通知。在 iPhone 上，需要将本页添加到主屏幕（PWA）并保持应用打开才能收到通知。</p><button id="notify-btn">开启通知</button>',
    notify_on: '已开启', notify_off: '未开启', notify_blocked: '被浏览器阻止 — 请在浏览器设置中允许', notify_unsupported: '此浏览器不支持', notif_done_ok: '定时 {time}：已发送 {target}', notif_done_fail: '定时 {time}：发送 {target} 失败', notif_start: '定时 {time}：开始运行 {target}',
    recheck_toast: '已重新检查加密狗状态。',
    enter_port: '请先输入端口号。', checking_port: '正在检查端口 {port}...',
    confirm_disable_prot: '关闭访问保护吗？同一 Wi-Fi 中的任何人都可以打开控制页面。',
    enter_current_pw: '请先在上方输入框中输入当前密码。',
    confirm_clear_pw: '删除登录密码吗？删除后，任何能打开此地址的人都可以直接进入。',
    data_count: '{r} 个遥控器，{b} 个按钮，{h} 个家庭',
    pw_set: '已设置', pw_unset: '未设置', prot_on: '已开启', prot_off: '已关闭',
    phone_link: '在手机上打开的链接：',
    localhost_note: '链接中是 127.0.0.1 — 在手机上打开时请替换为 PC 的局域网 IP 地址。',
    usb_connected: 'USB：已连接', usb_disconnected: 'USB：未连接',
    bar_connected: '状态：已检测到设备',
    bar_disconnected: '状态：未检测到设备',
    bar_prefix: '状态：', usb_none: '未插入加密狗',
    usb_check_fail: 'USB：无法检查',
    bar_check_fail: '状态：无法检查设备',
    step_delay: '等待 {s} 秒', step_send: '发送：{remote} · {button}',
    sched_target_macro: '宏：{name}',
    repeat_once_label: '一次 · {date}', ran_suffix: ' · 已运行 {when}',
    macros_empty: '还没有宏 — 创建宏可一键按顺序运行多条命令。',
    schedules_empty: '还没有定时。',
    run: '运行', edit: '编辑', steps_count: '{n} 步',
    macro_steps_sub: '{n} 步 — 从上到下依次运行',
    steps_empty: '还没有步骤 — 在下方添加发送步骤或等待步骤。',
    confirm_delete_schedule: '删除定时 {time} — {target} 吗？',
    enter_macro_name: '请先输入宏名称。',
    no_remote_btn: '还没有可添加的遥控器/按钮。',
    enter_delay: '请先输入等待秒数。',
    prompt_macro_name: '宏的新名称：',
    confirm_delete_macro: '删除宏“{name}”吗？指向此宏的定时也会被删除。',
    pick_time_first: '请先选择时间。',
    past_toast: '不能将定时设置在过去 — 请选择未来的日期和时间。',
    no_remote_btn_sched: '还没有可定时的遥控器/按钮。',
    no_macro_sched: '还没有可定时的宏 — 请先创建宏。',
    macros_count_hub: '{n} 个宏', scheds_count_hub: '{n} 个定时',
    guide_html: '<p><b>快速使用指南</b></p><ol><li>将 Ocrustar 加密狗插入 PC 并打开此应用 — 红外控制标签页的状态栏变绿表示已检测到加密狗。</li><li>创建遥控器：在红外控制标签页点击 <b>+ 添加</b> 磁贴，命名设备（电视、空调等）。</li><li>学习按钮：在遥控器编辑界面输入按钮名称并点击 <b>开始学习</b>，将真实遥控器对准加密狗并按下要学习的按钮。</li><li>控制：打开遥控器并点击按钮，命令即通过加密狗发送。手机和 PC 必须在同一 Wi-Fi 网络。</li><li>按家庭分组：在智能家居标签页创建家庭，然后点击 <b>添加控制器</b> 将已学习的遥控器放入。每个遥控器只属于一个家庭 — 要移动需先从原家庭移除。</li><li>自动化：在智能家居标签页打开 <b>自动化</b>，创建宏将命令串联（例如：打开电视 → 等待2秒 → 打开空调），并设置定时让应用在指定时间自动发送命令。定时仅在 PC 上程序运行时才有效。</li></ol><p>如果状态一直为红色：检查加密狗是否插紧，以及是否已用 Zadig 为“Smart IR Blaster”强制安装 WinUSB 驱动。</p>',
    about_html: '<p><b>关于此应用</b></p><p>IR Remote — 通过插入 PC 的 Ocrustar EKX5S-T 加密狗进行红外控制，运行开源驱动 Ocrustar-USB-IR。遥控器数据直接保存在 PC 上的 remotes.json 文件中，不会发送到任何地方。</p><p>当前加密狗状态：<b id="about-usb">检查中...</b></p><p>版本: <b id="about-version"></b></p><img src="/nihilux.webp" alt="Nihilux" style="width:100%; border-radius:14px; margin:6px 0 2px"><p>作者: <b>Anh Tài (anhtaidesu)</b></p>',
    panel_faq: '<p><b>未检测到加密狗（状态为红色）？</b><br>将加密狗牢固地插入 PC，检查是否已用 Zadig 为“Smart IR Blaster”（045C:0132）强制安装 WinUSB，并等待几秒让状态自动更新。</p><p><b>学习时加密狗接收不到？</b><br>将真实遥控器正对加密狗表面，距离几厘米，在开始学习时立即按下按钮；避免阳光/强光直射，并检查遥控器电池。</p><p><b>手机打不开控制页面？</b><br>手机和 PC 必须在同一 Wi-Fi 网络。如果 Windows 防火墙询问，请允许 Python 在专用网络上运行。</p><p><b>发送命令但设备无反应？</b><br>尝试重新学习该按钮，并将加密狗正对设备且无遮挡。某些设备使用 56 kHz 载波 — 学习时请重新选择频率。</p><p><b>我的数据存在哪里？</b><br>就在 PC 上，程序旁边的 remotes.json 文件中。无需账户，不发送到任何地方。</p>',
    panel_privacy: '<p>应用完全在您的 PC 和家庭网络内运行：无需账户，不连接外部服务器，遥控器数据仅保存在 PC 上的 remotes.json 文件中。</p><p>您可以在高级设置中设置登录密码。如果将应用端口开放到互联网，必须先设置密码 — 并请注意 HTTP 传输的数据未加密。</p>',
    panel_advanced: '<p>当前服务器端口：<b id="adv-port"></b></p><label>更改为其他端口（1024 – 65535）</label><div style="display:flex; gap:8px"><input id="new-port" type="number" min="1024" max="65535" style="flex:1"><button id="save-port-btn" style="white-space:nowrap">检查并保存</button></div><div id="adv-port-msg" style="margin-top:8px; font-size:13.5px"></div><p style="margin-top:14px">当前打开地址：<b id="adv-host"></b></p><p>加密狗状态：<b id="adv-usb">检查中...</b></p><p>已保存数据：<b id="adv-count"></b></p><button id="adv-recheck">重新检查加密狗状态</button><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>访问保护：<b id="prot-status"></b></p><p style="color:var(--muted); font-size:13.5px">开启后，打开控制页面需要令牌。如果家庭 Wi-Fi 有外人共用，建议开启。</p><div id="prot-info" style="font-size:13.5px; word-break:break-all"></div><div style="display:flex; gap:8px; margin-top:8px"><button id="prot-enable">开启保护</button><button id="prot-disable" class="danger">关闭保护</button></div></div><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>登录密码：<b id="pw-status"></b></p><p style="color:var(--muted); font-size:13.5px">设置密码后，打开控制页面需要登录 — 在将端口开放到互联网之前务必设置。也可以在 PC 上用命令设置：python web_remote.py --set-password</p><input id="pw-current" type="password" placeholder="当前密码（未设置则留空）" autocomplete="current-password"><input id="pw-new" type="password" placeholder="新密码（至少6个字符）" autocomplete="new-password"><div style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap"><button id="pw-save">保存密码</button><button id="pw-clear" class="danger">删除密码</button><button id="logout-btn">退出登录</button></div><div id="pw-msg" style="margin-top:8px; font-size:13.5px"></div></div>'
  },
  ko: {
    tab_ir: 'IR 컨트롤', tab_settings: '설정', smart_home: '스마트홈',
    ir_sub: 'PC에 연결된 Ocrustar 동글 — 제어할 리모컨을 선택하세요',
    filter_prefix: '보고 있는 기기:', view_all: '전체 보기',
    new_remote_label: '리모컨/기기 이름 (예: TV, 에어컨, 실링팬)',
    remote_name_ph: '거실 TV', create_remote: '리모컨 만들기',
    create_remote_hint: '만든 후에는 편집 화면으로 이동해 이 리모컨의 버튼을 학습합니다.',
    back_all_remotes: '‹ 모든 리모컨',
    use_empty: '이 리모컨에는 아직 버튼이 없습니다 — "편집"을 눌러 버튼을 학습하세요.',
    learn_new_title: '이 리모컨의 새 버튼 학습',
    btn_name_label: '버튼 이름 (예: 전원, 볼륨 업, 채널 +, 26도)',
    btn_name_ph: '전원', freq_label: '반송 주파수',
    freq_38: '38 kHz (가장 일반적)', learn_btn: '학습 시작',
    learn_hint: '누른 뒤: 실제 리모컨을 동글에 대고 (몇 cm 거리) 바로 버튼을 누르세요 — 동글은 최대 약 15초 기다립니다. 같은 이름으로 학습하면 기존 버튼이 덮어씌워집니다.',
    this_remote: '이 리모컨', belongs_home: '소속 홈',
    rename_remote: '리모컨 이름 변경', delete_remote: '이 리모컨 삭제',
    smart_sub: '리모컨을 홈/구역별로 그룹화해 관리',
    auto_title: '자동화',
    auto_entry_sub: '매크로는 명령을 순서대로 실행 · 스케줄은 시간에 맞춰 전송',
    add_home_title: '스마트홈 추가',
    home_name_label: '홈 이름 (예: 본가, 원룸, 사무실)',
    home_name_ph: '본가', add_home: '홈 추가',
    settings_title: '일반 설정', settings_sub: 'IR Remote 앱 정보 및 가이드',
    theme_label: '인터페이스 테마', theme_dark: '다크', theme_light: '라이트',
    support: '지원', support_sub: '아래 채널로 연락해 주세요',
    support_issues: '버그 신고/피드백 (GitHub Issues)', back_settings: '‹ 설정',
    back_smart: '‹ 스마트홈', auto_sub: '관리할 항목을 선택하세요',
    macro: '매크로', schedule: '스케줄', back_auto: '‹ 자동화',
    macro_sub: '한 번의 탭으로 여러 명령을 순서대로 실행',
    new_macro_label: '새 매크로 이름 (예: 영화, 취침, 아침)',
    macro_name_ph: '영화', create_macro: '매크로 만들기',
    macro_create_hint: '만든 후 편집 화면에서 단계를 조합합니다: 리모컨 버튼을 순서대로 전송하고 사이에 대기를 넣습니다.',
    sched_sub: '설정한 시간이 되면 앱이 자동으로 전송',
    add_schedule: '+ 스케줄 추가',
    sched_note: '스케줄은 PC에서 웹 리모컨 프로그램이 열려 있을 때만 동작합니다.',
    back_macros: '‹ 매크로', run_macro: '매크로 실행',
    add_step_title: '단계 추가', step_send_label: '리모컨 버튼 전송',
    add_send_step: '전송 단계 추가',
    step_delay_label: '또는 두 명령 사이에 대기 (초)', add_delay_step: '대기 단계 추가',
    this_macro: '이 매크로', rename_macro: '매크로 이름 변경', delete_macro: '이 매크로 삭제',
    back_scheds: '‹ 스케줄', add_schedule_title: '스케줄 추가',
    edit_schedule_title: '스케줄 편집',
    sched_form_sub: '설정한 시간이 되면 선택한 명령을 자동 전송',
    sched_what: '전송할 것', kind_button: '리모컨 버튼', kind_macro: '매크로',
    remote: '리모컨', button: '버튼', sched_time: '전송 시간', sched_repeat: '반복',
    repeat_once: '한 번만', repeat_daily: '매일', repeat_custom: '요일 선택…',
    sched_date: '전송 날짜', save_schedule: '스케줄 저장',
    ungrouped: '미분류',
    empty_no_remote: '아직 리모컨이 없습니다 — + 추가 타일을 눌러 첫 리모컨을 만드세요.',
    empty_group_no_remote: '이 그룹에는 아직 리모컨이 없습니다.',
    buttons_count: '버튼 {n}개', add_tile: '추가',
    enter_remote_name: '먼저 리모컨 이름을 입력하세요.',
    sub_belongs: ' — {home} 소속', sub_editing: ' — 편집 중',
    sub_use_hint: ' — 버튼을 눌러 전송',
    layout_title: '버튼 배치', layout_sub: '진짜 리모컨처럼 그리드에 버튼을 배치해요.', layout_btn: '배치 편집', layout_hint: '버튼을 셀로 드래그하면 그리드에 딱 붙어 정렬돼요. 이미 버튼이 있는 셀에 놓으면 두 버튼이 자리를 바꿔요.', layout_done: '완료', layout_reset: '초기화', confirm_reset_layout: '사용자 배치를 지울까요? 버튼이 기본 목록으로 돌아가요.', layout_saved: '배치가 저장됐어요', layout_add_cluster: '방향키 묶음 추가', layout_tools_hint: '셀을 누르면 기능 연결, 크기／모양 변경이 되고, 드래그하면 이동해요.', layout_cluster_name: '방향키 묶음', layout_size: '크기', layout_shape: '모양', shape_rect: '사각형', shape_circle: '원형', shape_pill: '알약형', layout_blocked: '거기에는 놓을 수 없어요 — 다른 버튼이 있어요.', cluster_unbound: '이 방향에는 아직 버튼이 연결되지 않았어요.', dir_up: '위', dir_down: '아래', dir_left: '왼쪽', dir_right: '오른쪽', dir_center: '가운데', slot_func: '기능', layout_add_slot: '버튼 추가', slot_empty: '연결 안 됨', use_no_layout: '이 리모컨 화면에 아직 버튼이 없어요 — 편집 → 배치 편집에서 보관함의 버튼을 배치하세요.',
    mode_done: '완료 — 리모컨 사용', mode_edit: '편집',
    rename: '이름 변경', del: '삭제',
    empty_no_buttons_edit: '아직 버튼이 없습니다 — 아래 양식에서 버튼을 학습하세요.',
    sent_toast: '전송함: {name}', prompt_btn_name: '버튼의 새 이름:',
    confirm_delete_btn: '버튼 "{name}"을(를) 삭제할까요?',
    learning: '신호를 기다리는 중...',
    learn_toast: '리모컨을 동글에 대고 "{name}"을(를) 지금 바로 누르세요!',
    enter_btn_name: '먼저 버튼 이름을 입력하세요.',
    prompt_remote_name: '리모컨의 새 이름:',
    confirm_delete_remote: '리모컨 "{name}"와(과) 모든 버튼을 완전히 삭제할까요?',
    enter_home_name: '먼저 홈 이름을 입력하세요.',
    view: '보기', close: '닫기', add_control: '컨트롤 추가',
    confirm_delete_home: '홈 "{name}"을(를) 삭제할까요? 안의 리모컨은 "미분류"가 되며 삭제되지 않습니다.',
    devices_count: '리모컨/기기 {n}개',
    picker_title: '"{home}"에 컨트롤 추가',
    picker_note: '학습된 컨트롤 중에서 선택하세요. 각 컨트롤은 하나의 홈에만 소속됩니다 — 다른 홈에 있으면 먼저 거기서 빼야 합니다.',
    picker_empty: '아직 컨트롤이 없습니다 — IR 컨트롤 탭에서 리모컨을 만들고 학습하세요.',
    in_this_home: '이 홈에 있음', remove_from_home: '빼기', add_into: '추가',
    belongs_to: '"{home}" 소속',
    empty_no_home: '아직 홈이 없습니다 — 아래 양식에서 첫 홈을 추가하세요.',
    row_lang: '언어', row_qna: 'QnA', row_guide: '사용 가이드',
    row_advanced: '고급 설정', row_privacy: '개인정보 설정',
    row_about: '이 앱 정보',
    row_notify: '예약 알림',
    row_mascot: '니힐룩스 마스코트',
    panel_mascot: '<p>니힐룩스 마스코트: <b id="mascot-status"></b></p><p style="color:var(--muted); font-size:13.5px">니힐룩스가 모든 화면에 함께해요. 눈이 커서를 따라가고, 전송 성공에 기뻐하고 실패하면 시무룩해져요. 로그인 페이지에는 그녀의 애니메 일러스트가 표시돼요.</p><div style="display:flex; gap:8px"><button id="mascot-on">켜기</button><button id="mascot-off">끄기</button></div>',
    mascot_on_txt: '켜짐', mascot_off_txt: '꺼짐', bubble_sent: ['보냈어~', '완료!', '히히, 성공~'], bubble_fail: ['어라, 실패했어…', '다시 해보자'],
    panel_notify: '<p>예약 실행 시 시스템 알림: <b id="notify-status"></b></p><p style="color:var(--muted); font-size:13.5px">켜면 예약이 명령을 보내는 순간 팝업이 뜹니다. iPhone에서는 홈 화면에 추가(PWA)하고 앱을 열어 두어야 알림을 받을 수 있습니다.</p><button id="notify-btn">알림 켜기</button>',
    notify_on: '켜짐', notify_off: '꺼짐', notify_blocked: '브라우저가 차단함 — 브라우저 설정에서 허용하세요', notify_unsupported: '이 브라우저는 지원하지 않음', notif_done_ok: '예약 {time}: {target} 전송 완료', notif_done_fail: '예약 {time}: {target} 전송 실패', notif_start: '예약 {time}: {target} 시작',
    recheck_toast: '동글 상태를 다시 확인했습니다.',
    enter_port: '먼저 포트 번호를 입력하세요.', checking_port: '포트 {port} 확인 중...',
    confirm_disable_prot: '접근 보호를 끌까요? 같은 Wi-Fi에 있는 누구나 제어 페이지를 열 수 있습니다.',
    enter_current_pw: '먼저 위 입력란에 현재 비밀번호를 입력하세요.',
    confirm_clear_pw: '로그인 비밀번호를 삭제할까요? 삭제 후에는 이 주소를 열 수 있는 누구나 바로 들어올 수 있습니다.',
    data_count: '리모컨 {r}개, 버튼 {b}개, 홈 {h}개',
    pw_set: '설정됨', pw_unset: '설정 안 됨', prot_on: '켜짐', prot_off: '꺼짐',
    phone_link: '휴대폰에서 열 링크: ',
    localhost_note: '링크에 127.0.0.1이 들어 있습니다 — 휴대폰에서 열 때는 PC의 로컬 네트워크 IP로 바꾸세요.',
    usb_connected: 'USB: 연결됨', usb_disconnected: 'USB: 연결 안 됨',
    bar_connected: '상태: 기기 감지됨',
    bar_disconnected: '상태: 기기 감지 안 됨',
    bar_prefix: '상태: ', usb_none: '동글이 연결되지 않음',
    usb_check_fail: 'USB: 확인할 수 없음',
    bar_check_fail: '상태: 기기를 확인할 수 없음',
    step_delay: '{s}초 대기', step_send: '전송: {remote} · {button}',
    sched_target_macro: '매크로: {name}',
    repeat_once_label: '한 번 · {date}', ran_suffix: ' · 실행됨 {when}',
    macros_empty: '아직 매크로가 없습니다 — 매크로를 만들면 한 번의 탭으로 여러 명령을 순서대로 실행할 수 있습니다.',
    schedules_empty: '아직 스케줄이 없습니다.',
    run: '실행', edit: '편집', steps_count: '{n} 단계',
    macro_steps_sub: '{n} 단계 — 위에서 아래 순서로 실행',
    steps_empty: '아직 단계가 없습니다 — 아래에서 전송 단계나 대기 단계를 추가하세요.',
    confirm_delete_schedule: '스케줄 {time} — {target}을(를) 삭제할까요?',
    enter_macro_name: '먼저 매크로 이름을 입력하세요.',
    no_remote_btn: '추가할 리모컨/버튼이 없습니다.',
    enter_delay: '먼저 대기 초를 입력하세요.',
    prompt_macro_name: '매크로의 새 이름:',
    confirm_delete_macro: '매크로 "{name}"을(를) 삭제할까요? 이 매크로를 가리키는 스케줄도 함께 삭제됩니다.',
    pick_time_first: '먼저 시간을 선택하세요.',
    past_toast: '과거 시간으로는 예약할 수 없습니다 — 미래의 날짜와 시간을 선택하세요.',
    no_remote_btn_sched: '예약할 리모컨/버튼이 없습니다.',
    no_macro_sched: '예약할 매크로가 없습니다 — 먼저 매크로를 만드세요.',
    macros_count_hub: '매크로 {n}개', scheds_count_hub: '스케줄 {n}개',
    guide_html: '<p><b>빠른 사용 가이드</b></p><ol><li>Ocrustar 동글을 PC에 꽂고 이 앱을 엽니다 — IR 컨트롤 탭의 상태 표시줄이 녹색이 되면 동글이 감지된 것입니다.</li><li>리모컨 만들기: IR 컨트롤 탭에서 <b>+ 추가</b> 타일을 누르고 기기 이름(TV, 에어컨 등)을 정합니다.</li><li>버튼 학습: 리모컨 편집 화면에서 버튼 이름을 입력하고 <b>학습 시작</b>을 누른 뒤, 실제 리모컨을 동글에 대고 학습할 버튼을 누릅니다.</li><li>제어: 리모컨을 열고 버튼을 누르면 동글을 통해 명령이 전송됩니다. 휴대폰과 PC는 같은 Wi-Fi 네트워크에 있어야 합니다.</li><li>홈별 그룹화: 스마트홈 탭에서 홈을 만들고 <b>컨트롤 추가</b>를 눌러 학습한 리모컨을 넣습니다. 각 리모컨은 하나의 홈에만 소속됩니다 — 옮기려면 먼저 기존 홈에서 빼세요.</li><li>자동화: 스마트홈 탭에서 <b>자동화</b>를 열고 매크로로 명령을 연결하거나(예: TV 켜기 → 2초 대기 → 에어컨 켜기), 스케줄로 지정한 시간에 자동 전송하게 합니다. 스케줄은 PC에서 프로그램이 열려 있을 때만 동작합니다.</li></ol><p>상태가 계속 빨간색이면: 동글이 단단히 꽂혔는지, Zadig로 "Smart IR Blaster"에 WinUSB를 적용했는지 확인하세요.</p>',
    about_html: '<p><b>이 앱 정보</b></p><p>IR Remote — PC에 꽂은 Ocrustar EKX5S-T 동글을 통한 적외선 제어로, 오픈소스 Ocrustar-USB-IR 드라이버로 동작합니다. 리모컨 데이터는 PC의 remotes.json 파일에 저장되며 어디에도 전송되지 않습니다.</p><p>현재 동글 상태: <b id="about-usb">확인 중...</b></p><p>버전: <b id="about-version"></b></p><img src="/nihilux.webp" alt="Nihilux" style="width:100%; border-radius:14px; margin:6px 0 2px"><p>제작자: <b>Anh Tài (anhtaidesu)</b></p>',
    panel_faq: '<p><b>동글이 감지되지 않나요 (상태 빨간색)?</b><br>동글을 PC에 단단히 꽂고, Zadig로 "Smart IR Blaster"(045C:0132)에 WinUSB를 적용했는지 확인한 뒤, 상태가 업데이트될 때까지 몇 초 기다리세요.</p><p><b>학습해도 동글이 받지 못하나요?</b><br>실제 리모컨을 동글 면에 똑바로 대고 몇 cm 거리에서 학습 시작과 동시에 버튼을 누르세요. 직사광선/강한 조명을 피하고 리모컨 배터리도 확인하세요.</p><p><b>휴대폰에서 제어 페이지가 열리지 않나요?</b><br>휴대폰과 PC가 같은 Wi-Fi 네트워크에 있어야 합니다. Windows 방화벽이 물으면 개인 네트워크에서 Python을 허용하세요.</p><p><b>명령을 보내도 기기가 반응하지 않나요?</b><br>해당 버튼을 다시 학습하고 동글을 기기에 똑바로 향하게 해 가리는 것이 없도록 하세요. 일부 기기는 56 kHz 반송파를 사용합니다 — 학습 시 주파수를 다시 선택하세요.</p><p><b>내 데이터는 어디에 저장되나요?</b><br>PC의 프로그램 옆에 있는 remotes.json 파일입니다. 계정이 필요 없고 어디에도 전송되지 않습니다.</p>',
    panel_privacy: '<p>이 앱은 전적으로 사용자의 PC와 가정 네트워크 안에서 동작합니다: 계정 불필요, 외부 서버 연결 없음, 리모컨 데이터는 PC의 remotes.json 파일에만 저장됩니다.</p><p>고급 설정에서 로그인 비밀번호를 설정할 수 있습니다. 앱 포트를 인터넷에 열 경우 반드시 먼저 비밀번호를 설정하세요 — 또한 HTTP 데이터는 암호화되지 않습니다.</p>',
    panel_advanced: '<p>현재 서버 포트: <b id="adv-port"></b></p><label>다른 포트로 변경 (1024 – 65535)</label><div style="display:flex; gap:8px"><input id="new-port" type="number" min="1024" max="65535" style="flex:1"><button id="save-port-btn" style="white-space:nowrap">확인 후 저장</button></div><div id="adv-port-msg" style="margin-top:8px; font-size:13.5px"></div><p style="margin-top:14px">열려 있는 주소: <b id="adv-host"></b></p><p>동글 상태: <b id="adv-usb">확인 중...</b></p><p>저장된 데이터: <b id="adv-count"></b></p><button id="adv-recheck">동글 상태 다시 확인</button><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>접근 보호: <b id="prot-status"></b></p><p style="color:var(--muted); font-size:13.5px">켜면 제어 페이지를 열 때 토큰이 필요합니다. 가정 Wi-Fi를 외부인과 공유한다면 켜세요.</p><div id="prot-info" style="font-size:13.5px; word-break:break-all"></div><div style="display:flex; gap:8px; margin-top:8px"><button id="prot-enable">보호 켜기</button><button id="prot-disable" class="danger">보호 끄기</button></div></div><div style="margin-top:16px; border-top:1px solid var(--card-border); padding-top:12px"><p>로그인 비밀번호: <b id="pw-status"></b></p><p style="color:var(--muted); font-size:13.5px">비밀번호를 설정하면 제어 페이지에 로그인이 필요합니다 — 포트를 인터넷에 열기 전에 반드시 설정하세요. PC에서 명령으로도 설정할 수 있습니다: python web_remote.py --set-password</p><input id="pw-current" type="password" placeholder="현재 비밀번호 (설정 안 했으면 비워 두기)" autocomplete="current-password"><input id="pw-new" type="password" placeholder="새 비밀번호 (6자 이상)" autocomplete="new-password"><div style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap"><button id="pw-save">비밀번호 저장</button><button id="pw-clear" class="danger">비밀번호 삭제</button><button id="logout-btn">로그아웃</button></div><div id="pw-msg" style="margin-top:8px; font-size:13.5px"></div></div>'
  }
};
function t(k) {
  const d = I18N[LANG];
  if (d && d[k] !== undefined) return d[k];
  return I18N.vi[k] !== undefined ? I18N.vi[k] : k;
}
function tt(k, vars) {
  let s = t(k);
  Object.keys(vars || {}).forEach(v => {
    s = s.split('{' + v + '}').join(String(vars[v]));
  });
  return s;
}
function dayLabels() { return DAY_LABELS_I18N[LANG] || DAY_LABELS_I18N.vi; }
function applyLang() {
  document.documentElement.lang = LANG;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    el.textContent = t(el.getAttribute('data-i18n'));
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    el.placeholder = t(el.getAttribute('data-i18n-ph'));
  });
  document.querySelectorAll('[data-i18n-html]').forEach(el => {
    el.innerHTML = t(el.getAttribute('data-i18n-html'));
  });
  const ts = document.getElementById('theme-state');
  if (ts) ts.textContent = tt(localStorage.getItem('ir-theme') === 'light' ? 'theme_light' : 'theme_dark');
}
function _vis(id) {
  const el = document.getElementById(id);
  return el && !el.classList.contains('hidden');
}
function setLang(code) {
  if (!LANGS.some(l => l.code === code)) return;
  LANG = code;
  try { localStorage.setItem('ir-lang', code); } catch (e) {}
  applyLang();
  renderSettings();
  if (_vis('view-remote')) renderRemote();
  else if (_vis('view-macro')) renderMacroEditor();
  else if (_vis('view-macros')) renderMacros();
  else if (_vis('view-schedules')) renderSchedules();
  else if (_vis('view-auto')) renderAutoHub();
  else if (currentTab === 'ir') renderTiles();
  else if (currentTab === 'smart') renderHomes();
  if (currentTab === 'settings') fillSettingsDynamic();
  applyTheme(document.documentElement.getAttribute('data-theme') || 'dark');
  pollUsb();
}

// ---------- Điều hướng tab ----------
const VIEWS = {ir: 'tab-ir', smart: 'tab-smart', settings: 'tab-settings'};
function hideSubs() {
  ['view-remote', 'view-auto', 'view-macros', 'view-schedules', 'view-macro', 'view-schedule', 'view-support'].forEach(id =>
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
      filterHome === null ? t('ungrouped') : filterHome;
  }
  const list = state.remotes.filter(r =>
    filterHome === undefined || (r.home || null) === filterHome);
  if (!list.length && filterHome === undefined) {
    const d = document.createElement('div');
    d.className = 'empty'; d.style.gridColumn = '1 / -1';
    d.textContent = t('empty_no_remote');
    grid.appendChild(d);
  }
  if (!list.length && filterHome !== undefined) {
    const d = document.createElement('div');
    d.className = 'empty'; d.style.gridColumn = '1 / -1';
    d.textContent = t('empty_group_no_remote');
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
    ct.className = 'ct'; ct.textContent = tt('buttons_count', {n: rm.buttons.length});
    t.appendChild(ic); t.appendChild(nm); t.appendChild(ct);
    t.addEventListener('click', () => showRemote(rm.name, false));
    grid.appendChild(t);
  });
  const add = document.createElement('div');
  add.className = 'tile add';
  add.innerHTML = '<div class="plus">+</div><div class="nm">' + t('add_tile') + '</div>';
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
  o0.value = ''; o0.textContent = t('ungrouped');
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
  if (!name) { toast(t('enter_remote_name'), 'err'); return; }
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
async function sendButton(name, el) {
  const res = await api('/api/send', {remote: current, name});
  if (res.ok) {
    if (el) el.classList.add('sent');
    toast(tt('sent_toast', {name}), 'ok');
    if (el) sakugaBurst(el);
    mascotReact('happy');
  } else {
    if (el) el.classList.add('errb');
    toast(res.msg, 'err');
    mascotReact('sad');
  }
  if (el) setTimeout(() => el.classList.remove('sent', 'errb'), 700);
  return res;
}
function renderRemote() {
  const rm = getRemote(current);
  if (!rm) { showTab('ir'); return; }
  document.getElementById('remote-title').textContent = rm.name;
  document.getElementById('remote-sub').textContent =
    tt('buttons_count', {n: rm.buttons.length}) +
    (rm.home ? tt('sub_belongs', {home: rm.home}) : '') +
    (editing ? t('sub_editing') : t('sub_use_hint'));
  document.getElementById('mode-btn').textContent = editing ? t('mode_done') : t('mode_edit');
  document.getElementById('use-mode').classList.toggle('hidden', editing);
  document.getElementById('edit-mode').classList.toggle('hidden', !editing);
  document.getElementById('layout-editor').classList.add('hidden');
  document.getElementById('layout-open-btn').classList.remove('hidden');
  document.getElementById('edit-list').classList.remove('hidden');
  layoutEdit = null;

  const grid = document.getElementById('button-grid');
  grid.innerHTML = '';
  const allSlots = rm.slots || [];
  const allClusters = rm.clusters || [];
  const visSlots = allSlots.filter(s => s.btn);
  const useBoard = allSlots.length > 0 || allClusters.length > 0;
  grid.classList.toggle('board', useBoard);
  const ue = document.getElementById('use-empty');
  const visCount = visSlots.length + allClusters.length;
  ue.classList.toggle('hidden', visCount > 0);
  if (!visCount) {
    ue.textContent = rm.buttons.length ? t('use_no_layout') : t('use_empty');
  }
  if (useBoard) {
    let maxY = 0;
    visSlots.forEach(s => { maxY = Math.max(maxY, s.y + (s.h || 1)); });
    allClusters.forEach(c => { maxY = Math.max(maxY, c.y + c.size); });
    for (let y = 0; y < maxY; y++) for (let x = 0; x < LAYOUT_COLS; x++) {
      const c = document.createElement('div');
      c.className = 'cell';
      c.style.gridColumn = x + 1; c.style.gridRow = y + 1;
      grid.appendChild(c);
    }
  }
  visSlots.forEach(s => {
    const b = {name: s.btn};
    const el = document.createElement('div');
    el.className = 'btn';
    el.style.gridColumn = (s.x + 1) + ' / span ' + (s.w || 1);
    el.style.gridRow = (s.y + 1) + ' / span ' + (s.h || 1);
    if (s.shape) el.classList.add('shape-' + s.shape);
    const ic = document.createElement('div');
    ic.className = 'ic'; ic.innerHTML = iconFor(b.name);
    const lb = document.createElement('div');
    lb.className = 'lb'; lb.textContent = b.name;
    el.appendChild(ic); el.appendChild(lb);
    el.addEventListener('click', () => {
      el.classList.remove('sent', 'errb');
      sendButton(b.name, el);
    });
    grid.appendChild(el);
  });
  if (useBoard) {
    allClusters.forEach(c => grid.appendChild(buildClusterEl(c, null)));
  }

  const list = document.getElementById('edit-list');
  list.innerHTML = '';
  if (!rm.buttons.length) {
    list.innerHTML = '<div class="empty">' + t('empty_no_buttons_edit') + '</div>';
  }
  rm.buttons.forEach((b, i) => {
    const row = document.createElement('div'); row.className = 'row';
    const ic = document.createElement('div');
    ic.className = 'ic'; ic.innerHTML = iconFor(b.name);
    const label = document.createElement('div');
    label.className = 'grow'; label.textContent = b.name;
    row.appendChild(ic); row.appendChild(label);
    const ren = document.createElement('button'); ren.textContent = t('rename');
    ren.addEventListener('click', async () => {
      const nn = prompt(t('prompt_btn_name'), b.name);
      if (!nn || !nn.trim() || nn.trim() === b.name) return;
      const res = await api('/api/rename_button',
        {remote: current, name: b.name, new_name: nn.trim()});
      toast(res.msg, res.ok ? 'ok' : 'err');
      await refresh(); renderRemote();
    });
    const del = document.createElement('button');
    del.className = 'danger'; del.textContent = t('del');
    del.addEventListener('click', async () => {
      if (!confirm(tt('confirm_delete_btn', {name: b.name}))) return;
      const res = await api('/api/delete_button', {remote: current, name: b.name});
      toast(res.msg, res.ok ? 'ok' : 'err');
      await refresh(); renderRemote();
    });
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

// ---------- Bố cục nút: kho nút + ô đặt (slots) + cụm điều hướng ----------
const LAYOUT_COLS = 4;
const SHAPES = ['rect', 'circle', 'pill'];
let layoutEdit = null;

function rectsOverlap(a, b) {
  return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
}

function polarPt(cx, cy, r, deg) {
  const rad = (deg - 90) * Math.PI / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

function arcSeg(cx, cy, rOut, rIn, a0, a1) {
  const [x0, y0] = polarPt(cx, cy, rOut, a0);
  const [x1, y1] = polarPt(cx, cy, rOut, a1);
  const [x2, y2] = polarPt(cx, cy, rIn, a1);
  const [x3, y3] = polarPt(cx, cy, rIn, a0);
  const large = (a1 - a0) > 180 ? 1 : 0;
  return `M ${x0.toFixed(1)} ${y0.toFixed(1)} A ${rOut} ${rOut} 0 ${large} 1 ${x1.toFixed(1)} ${y1.toFixed(1)} L ${x2.toFixed(1)} ${y2.toFixed(1)} A ${rIn} ${rIn} 0 ${large} 0 ${x3.toFixed(1)} ${y3.toFixed(1)} Z`;
}

function buildClusterEl(c, onSeg) {
  const wrap = document.createElement('div');
  wrap.className = 'cluster';
  wrap.style.gridColumn = (c.x + 1) + ' / span ' + c.size;
  wrap.style.gridRow = (c.y + 1) + ' / span ' + c.size;
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', '0 0 100 100');
  svg.classList.add('cluster-svg');
  const defs = [
    ['up', -42, 42, '▲'], ['right', 48, 132, '▶'],
    ['down', 138, 222, '▼'], ['left', 228, 312, '◀'],
  ];
  defs.forEach(([dir, a0, a1, arrow]) => {
    const p = document.createElementNS(NS, 'path');
    p.setAttribute('d', arcSeg(50, 50, 49, 31, a0, a1));
    p.setAttribute('class', 'seg');
    p.dataset.dir = dir;
    const [lx, ly] = polarPt(50, 50, 40, (a0 + a1) / 2);
    const tx = document.createElementNS(NS, 'text');
    tx.setAttribute('x', lx.toFixed(1)); tx.setAttribute('y', (ly + 3).toFixed(1));
    tx.setAttribute('class', 'seg-lb');
    tx.textContent = arrow;
    p.addEventListener('click', () => clusterSegTap(c, dir, p, onSeg));
    svg.appendChild(p); svg.appendChild(tx);
  });
  const cen = document.createElementNS(NS, 'circle');
  cen.setAttribute('cx', 50); cen.setAttribute('cy', 50); cen.setAttribute('r', 27);
  cen.setAttribute('class', 'seg');
  cen.dataset.dir = 'center';
  const ct = document.createElementNS(NS, 'text');
  ct.setAttribute('x', 50); ct.setAttribute('y', 53);
  ct.setAttribute('class', 'seg-lb center');
  const cname = c.center || 'OK';
  ct.textContent = cname.length > 7 ? cname.slice(0, 7) + '…' : cname;
  cen.addEventListener('click', () => clusterSegTap(c, 'center', cen, onSeg));
  svg.appendChild(cen); svg.appendChild(ct);
  wrap.appendChild(svg);
  return wrap;
}

function clusterSegTap(c, dir, el, onSeg) {
  if (onSeg) { onSeg(c, dir); return; }
  const name = c[dir];
  if (!name) { toast(t('cluster_unbound'), 'err'); return; }
  sendButton(name, el);
}

function layoutItemRect(ref) {
  if (!layoutEdit || !ref) return null;
  if (ref.type === 'slot') return layoutEdit.slots.find(s => s.id === ref.id) || null;
  return layoutEdit.clusters.find(c => c.id === ref.id) || null;
}

function layoutAllRects(exceptRef) {
  const out = [];
  layoutEdit.slots.forEach(s => {
    if (!(exceptRef && exceptRef.type === 'slot' && exceptRef.id === s.id)) {
      out.push({ref: {type: 'slot', id: s.id}, rect: s});
    }
  });
  layoutEdit.clusters.forEach(c => {
    if (!(exceptRef && exceptRef.type === 'cluster' && exceptRef.id === c.id)) {
      out.push({ref: {type: 'cluster', id: c.id}, rect: c});
    }
  });
  return out;
}

function layoutRows() {
  let maxY = 3;
  if (layoutEdit) {
    layoutEdit.slots.forEach(r => { maxY = Math.max(maxY, r.y + r.h - 1); });
    layoutEdit.clusters.forEach(r => { maxY = Math.max(maxY, r.y + r.h - 1); });
  }
  return maxY + 2;
}

function slotPayload() {
  return layoutEdit.slots.map(s => {
    const p = {id: s.id, btn: s.btn, x: s.x, y: s.y};
    if (s.w !== 1 || s.h !== 1) { p.w = s.w; p.h = s.h; }
    if (s.shape && s.shape !== 'rect') p.shape = s.shape;
    return p;
  });
}

function clusterPayload() {
  return layoutEdit.clusters.map(c => ({
    id: c.id, x: c.x, y: c.y, size: c.size,
    up: c.up, down: c.down, left: c.left, right: c.right, center: c.center,
  }));
}

function applyLayoutToState() {
  const rm = getRemote(current);
  if (!rm || !layoutEdit) return;
  rm.slots = slotPayload();
  rm.clusters = clusterPayload();
}

async function saveLayout() {
  if (!layoutEdit) return false;
  const res = await api('/api/set_layout',
    {remote: current, slots: slotPayload(), clusters: clusterPayload()});
  if (!res.ok) {
    toast(res.msg || 'Lỗi', 'err');
    await refresh();
    const rm = getRemote(current);
    if (rm && layoutEdit) {
      layoutEdit.slots = (rm.slots || []).map(s => ({
        id: s.id, btn: s.btn || null, x: s.x, y: s.y,
        w: s.w || 1, h: s.h || 1, shape: s.shape || 'rect'}));
      layoutEdit.clusters = (rm.clusters || []).map(c => ({
        id: c.id, x: c.x, y: c.y, size: c.size, w: c.size, h: c.size,
        up: c.up, down: c.down, left: c.left, right: c.right,
        center: c.center}));
      renderLayoutBoard();
      renderLayoutTools();
    }
    return false;
  }
  applyLayoutToState();
  return true;
}

function openLayoutEditor() {
  const rm = getRemote(current);
  if (!rm) return;
  layoutEdit = {
    slots: (rm.slots || []).map(s => ({
      id: s.id, btn: s.btn || null, x: s.x, y: s.y,
      w: s.w || 1, h: s.h || 1, shape: s.shape || 'rect'})),
    clusters: (rm.clusters || []).map(c => ({
      id: c.id, x: c.x, y: c.y, size: c.size, w: c.size, h: c.size,
      up: c.up, down: c.down, left: c.left, right: c.right,
      center: c.center})),
    selected: null,
  };
  document.getElementById('layout-editor').classList.remove('hidden');
  document.getElementById('layout-open-btn').classList.add('hidden');
  document.getElementById('edit-list').classList.add('hidden');
  renderLayoutBoard();
  renderLayoutTools();
}

function closeLayoutEditor() {
  layoutEdit = null;
  document.getElementById('layout-editor').classList.add('hidden');
  document.getElementById('layout-open-btn').classList.remove('hidden');
  document.getElementById('edit-list').classList.remove('hidden');
}

function renderLayoutBoard() {
  const board = document.getElementById('layout-board');
  board.innerHTML = '';
  const rows = layoutRows();
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < LAYOUT_COLS; x++) {
      const c = document.createElement('div');
      c.className = 'cell';
      c.style.gridColumn = x + 1;
      c.style.gridRow = y + 1;
      board.appendChild(c);
    }
  }
  layoutEdit.slots.forEach(s => {
    const el = document.createElement('div');
    el.className = 'btn drag' + (s.shape !== 'rect' ? ' shape-' + s.shape : '')
      + (!s.btn ? ' slot-empty' : '');
    if (layoutEdit.selected && layoutEdit.selected.type === 'slot'
        && layoutEdit.selected.id === s.id) {
      el.classList.add('sel');
    }
    el.style.gridColumn = (s.x + 1) + ' / span ' + s.w;
    el.style.gridRow = (s.y + 1) + ' / span ' + s.h;
    if (s.btn) {
      const ic = document.createElement('div');
      ic.className = 'ic'; ic.innerHTML = iconFor(s.btn);
      const lb = document.createElement('div');
      lb.className = 'lb'; lb.textContent = s.btn;
      el.appendChild(ic); el.appendChild(lb);
    } else {
      const pl = document.createElement('div');
      pl.className = 'plus'; pl.textContent = '+';
      const lb = document.createElement('div');
      lb.className = 'lb'; lb.textContent = t('slot_empty');
      el.appendChild(pl); el.appendChild(lb);
    }
    attachLayoutDrag(el, {type: 'slot', id: s.id});
    board.appendChild(el);
  });
  layoutEdit.clusters.forEach(c => {
    const el = buildClusterEl(c, (cl, dir) => {
      selectLayoutItem({type: 'cluster', id: cl.id});
    });
    el.classList.add('drag');
    if (layoutEdit.selected && layoutEdit.selected.type === 'cluster'
        && layoutEdit.selected.id === c.id) {
      el.classList.add('sel');
    }
    attachLayoutDrag(el, {type: 'cluster', id: c.id});
    board.appendChild(el);
  });
}

function selectLayoutItem(ref) {
  layoutEdit.selected = ref;
  renderLayoutBoard();
  renderLayoutTools();
}

function attachLayoutDrag(el, ref) {
  el.addEventListener('pointerdown', e => {
    if (!layoutEdit) return;
    const item = layoutItemRect(ref);
    if (!item) return;
    const board = document.getElementById('layout-board');
    const rect = board.getBoundingClientRect();
    const gap = parseFloat(getComputedStyle(board).gap) || 11;
    const step = (rect.width + gap) / LAYOUT_COLS;
    const cellW = step - gap;
    const from = {x: item.x, y: item.y, w: item.w, h: item.h};
    const startX = e.clientX, startY = e.clientY;
    let target = null;
    let moved = false;
    el.classList.add('dragging');
    try { el.setPointerCapture(e.pointerId); } catch (err) {}
    e.preventDefault();
    const cells = [...board.querySelectorAll('.cell')];
    function markCells() {
      cells.forEach(c => c.classList.remove('hl'));
      if (!target) return;
      for (let yy = target.y; yy < target.y + from.h; yy++) {
        for (let xx = target.x; xx < target.x + from.w; xx++) {
          const idx = yy * LAYOUT_COLS + xx;
          if (cells[idx]) cells[idx].classList.add('hl');
        }
      }
    }
    function move(ev) {
      const dx = ev.clientX - startX;
      const dy = ev.clientY - startY;
      if (Math.abs(ev.clientX - startX) + Math.abs(ev.clientY - startY) > 6) {
        moved = true;
      }
      el.style.transform = `translate(${dx}px, ${dy}px)`;
      const cx = ev.clientX - rect.left - (from.w * cellW + (from.w - 1) * gap) / 2;
      const cy = ev.clientY - rect.top - (from.h * cellW + (from.h - 1) * gap) / 2;
      target = {
        x: Math.max(0, Math.min(LAYOUT_COLS - from.w, Math.floor(cx / step + 0.5))),
        y: Math.max(0, Math.min(layoutRows() - from.h, Math.floor(cy / step + 0.5))),
      };
      markCells();
    }
    function up(ev) {
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerup', up);
      el.removeEventListener('pointercancel', up);
      el.classList.remove('dragging');
      el.style.transform = '';
      cells.forEach(c => c.classList.remove('hl'));
      if (!moved) {
        selectLayoutItem(ref);
        return;
      }
      if (!target || (target.x === from.x && target.y === from.y)) {
        renderLayoutBoard();
        return;
      }
      const cand = {x: target.x, y: target.y, w: from.w, h: from.h};
      const others = layoutAllRects(ref);
      const hits = others.filter(o => rectsOverlap(cand, o.rect));
      let ok = false;
      if (!hits.length) {
        item.x = cand.x; item.y = cand.y;
        ok = true;
      } else if (hits.length === 1) {
        const o = hits[0].rect;
        const back = {x: from.x, y: from.y, w: o.w, h: o.h};
        const rest = others.filter(x => x !== hits[0]);
        if (back.x + back.w <= LAYOUT_COLS
            && !rest.some(x => rectsOverlap(back, x.rect))) {
          o.x = back.x; o.y = back.y;
          item.x = cand.x; item.y = cand.y;
          ok = true;
        }
      }
      if (!ok) toast(t('layout_blocked'), 'err');
      renderLayoutBoard();
      if (ok) saveLayout();
    }
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
  });
}

function stepper(label, val, fn) {
  const g = document.createElement('div');
  g.className = 'grp';
  const l = document.createElement('span');
  l.className = 'gl'; l.textContent = label;
  const minus = document.createElement('button');
  minus.textContent = '−';
  minus.addEventListener('click', () => fn(-1));
  const v = document.createElement('span');
  v.className = 'gv'; v.textContent = val;
  const plus = document.createElement('button');
  plus.textContent = '+';
  plus.addEventListener('click', () => fn(1));
  g.appendChild(l); g.appendChild(minus); g.appendChild(v); g.appendChild(plus);
  return g;
}

function resizeSelected(dw, dh) {
  const item = layoutItemRect(layoutEdit.selected);
  if (!item) return;
  const cand = {x: item.x, y: item.y,
                w: Math.max(1, Math.min(4, item.w + dw)),
                h: Math.max(1, Math.min(4, item.h + dh))};
  if (cand.x + cand.w > LAYOUT_COLS) { toast(t('layout_blocked'), 'err'); return; }
  const others = layoutAllRects(layoutEdit.selected).map(o => o.rect);
  if (others.some(o => rectsOverlap(cand, o))) {
    toast(t('layout_blocked'), 'err');
    return;
  }
  item.w = cand.w; item.h = cand.h;
  renderLayoutBoard();
  renderLayoutTools();
  saveLayout();
}

function renderLayoutTools() {
  const box = document.getElementById('layout-tools');
  box.innerHTML = '';
  const sel = layoutEdit.selected;
  const item = sel ? layoutItemRect(sel) : null;
  if (!sel || !item) {
    const hint = document.createElement('div');
    hint.className = 'hint';
    hint.textContent = t('layout_tools_hint');
    box.appendChild(hint);
    return;
  }
  if (sel.type === 'slot') {
    const rm = getRemote(current);
    const frow = document.createElement('div');
    frow.className = 'lbind';
    const fl = document.createElement('label');
    fl.textContent = t('slot_func');
    const fs = document.createElement('select');
    const o0 = document.createElement('option');
    o0.value = ''; o0.textContent = '—';
    fs.appendChild(o0);
    (rm ? rm.buttons : []).forEach(b => {
      const o = document.createElement('option');
      o.value = b.name; o.textContent = b.name;
      fs.appendChild(o);
    });
    fs.value = item.btn || '';
    fs.addEventListener('change', () => {
      item.btn = fs.value || null;
      renderLayoutBoard();
      renderLayoutTools();
      saveLayout();
    });
    frow.appendChild(fl); frow.appendChild(fs);
    box.appendChild(frow);
    const wrap = document.createElement('div');
    wrap.className = 'ltools';
    wrap.appendChild(stepper('W', item.w, d => resizeSelected(d, 0)));
    wrap.appendChild(stepper('H', item.h, d => resizeSelected(0, d)));
    const shs = document.createElement('select');
    SHAPES.forEach(v => {
      const o = document.createElement('option');
      o.value = v; o.textContent = t('shape_' + v);
      shs.appendChild(o);
    });
    shs.value = item.shape || 'rect';
    shs.addEventListener('change', () => {
      item.shape = shs.value;
      renderLayoutBoard();
      saveLayout();
    });
    wrap.appendChild(shs);
    const del = document.createElement('button');
    del.className = 'danger';
    del.textContent = t('del');
    del.addEventListener('click', () => {
      layoutEdit.slots = layoutEdit.slots.filter(s => s.id !== item.id);
      layoutEdit.selected = null;
      renderLayoutBoard();
      renderLayoutTools();
      saveLayout();
    });
    wrap.appendChild(del);
    box.appendChild(wrap);
    return;
  }
  const wrap = document.createElement('div');
  wrap.className = 'ltools';
  const nm = document.createElement('b');
  nm.textContent = t('layout_cluster_name');
  wrap.appendChild(nm);
  wrap.appendChild(stepper(t('layout_size'), item.size, d => {
    const ns = Math.max(2, Math.min(3, item.size + d));
    if (ns === item.size) return;
    const cand = {x: item.x, y: item.y, w: ns, h: ns};
    if (cand.x + cand.w > LAYOUT_COLS) { toast(t('layout_blocked'), 'err'); return; }
    const others = layoutAllRects(sel).map(o => o.rect);
    if (others.some(o => rectsOverlap(cand, o))) {
      toast(t('layout_blocked'), 'err');
      return;
    }
    item.size = ns; item.w = ns; item.h = ns;
    renderLayoutBoard();
    renderLayoutTools();
    saveLayout();
  }));
  const del = document.createElement('button');
  del.className = 'danger';
  del.textContent = t('del');
  del.addEventListener('click', () => {
    layoutEdit.clusters = layoutEdit.clusters.filter(c => c.id !== item.id);
    layoutEdit.selected = null;
    renderLayoutBoard();
    renderLayoutTools();
    saveLayout();
  });
  wrap.appendChild(del);
  box.appendChild(wrap);
  const rm = getRemote(current);
  ['up', 'down', 'left', 'right', 'center'].forEach(dir => {
    const row = document.createElement('div');
    row.className = 'lbind';
    const lb = document.createElement('label');
    lb.textContent = t('dir_' + dir);
    const s = document.createElement('select');
    const o0 = document.createElement('option');
    o0.value = ''; o0.textContent = '—';
    s.appendChild(o0);
    (rm ? rm.buttons : []).forEach(b => {
      const o = document.createElement('option');
      o.value = b.name; o.textContent = b.name;
      s.appendChild(o);
    });
    s.value = item[dir] || '';
    s.addEventListener('change', () => {
      item[dir] = s.value || null;
      saveLayout();
    });
    row.appendChild(lb); row.appendChild(s);
    box.appendChild(row);
  });
}

document.getElementById('layout-open-btn').addEventListener('click', openLayoutEditor);
document.getElementById('layout-done-btn').addEventListener('click', async () => {
  await saveLayout();
  closeLayoutEditor();
  await refresh();
});
document.getElementById('layout-reset-btn').addEventListener('click', async () => {
  if (!confirm(t('confirm_reset_layout'))) return;
  const res = await api('/api/set_layout', {remote: current, clear: true});
  toast(res.msg, res.ok ? 'ok' : 'err');
  closeLayoutEditor();
  await refresh();
});
document.getElementById('layout-add-slot-btn').addEventListener('click', () => {
  if (!layoutEdit) return;
  const shape = document.getElementById('layout-new-shape').value || 'rect';
  const all = layoutAllRects(null).map(o => o.rect);
  let placed = null;
  for (let y = 0; !placed; y++) {
    for (let x = 0; x < LAYOUT_COLS; x++) {
      const r = {x: x, y: y, w: 1, h: 1};
      if (!all.some(o => rectsOverlap(r, o))) { placed = r; break; }
    }
  }
  const s = {id: 's' + Date.now().toString(36), btn: null,
             x: placed.x, y: placed.y, w: 1, h: 1, shape: shape};
  layoutEdit.slots.push(s);
  layoutEdit.selected = {type: 'slot', id: s.id};
  renderLayoutBoard();
  renderLayoutTools();
  saveLayout();
});
document.getElementById('layout-add-cluster-btn').addEventListener('click', () => {
  if (!layoutEdit) return;
  const all = layoutAllRects(null).map(o => o.rect);
  let placed = null;
  for (const size of [3, 2]) {
    for (let y = 0; !placed && y < 60; y++) {
      for (let x = 0; x + size <= LAYOUT_COLS; x++) {
        const r = {x: x, y: y, w: size, h: size};
        if (!all.some(o => rectsOverlap(r, o))) { placed = r; break; }
      }
    }
    if (placed) break;
  }
  if (!placed) { toast(t('layout_blocked'), 'err'); return; }
  const c = {id: 'c' + Date.now().toString(36), x: placed.x, y: placed.y,
             size: placed.w, w: placed.w, h: placed.h,
             up: null, down: null, left: null, right: null, center: null};
  layoutEdit.clusters.push(c);
  layoutEdit.selected = {type: 'cluster', id: c.id};
  renderLayoutBoard();
  renderLayoutTools();
  saveLayout();
});

document.getElementById('learn-btn').addEventListener('click', async () => {
  const name = document.getElementById('btn-name').value.trim();
  const freq = parseInt(document.getElementById('btn-freq').value, 10);
  if (!name) { toast(t('enter_btn_name'), 'err'); return; }
  const btn = document.getElementById('learn-btn');
  btn.disabled = true; btn.classList.add('learning');
  btn.textContent = t('learning');
  toast(tt('learn_toast', {name}), '', true);
  const res = await api('/api/learn', {remote: current, name, freq});
  btn.disabled = false; btn.classList.remove('learning');
  btn.textContent = t('learn_btn');
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { document.getElementById('btn-name').value = ''; await refresh(); renderRemote(); }
});
document.getElementById('rename-remote-btn').addEventListener('click', async () => {
  const nn = prompt(t('prompt_remote_name'), current);
  if (!nn || !nn.trim() || nn.trim() === current) return;
  const res = await api('/api/rename_remote', {name: current, new_name: nn.trim()});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { current = nn.trim(); await refresh(); renderRemote(); }
});
document.getElementById('delete-remote-btn').addEventListener('click', async () => {
  if (!confirm(tt('confirm_delete_remote', {name: current}))) return;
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
  ct.className = 'rcount'; ct.textContent = tt('devices_count', {n: count});
  grow.appendChild(nm); grow.appendChild(ct);
  card.appendChild(ic); card.appendChild(grow);
  const view = document.createElement('button');
  view.className = 'primary'; view.textContent = t('view');
  view.addEventListener('click', () => {
    filterHome = deletable ? name : null;
    showTab('ir');
  });
  card.appendChild(view);
  if (deletable) {
    const add = document.createElement('button');
    add.textContent = pickerHome === name ? t('close') : t('add_control');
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
    del.className = 'danger'; del.textContent = t('del');
    del.addEventListener('click', async () => {
      if (!confirm(tt('confirm_delete_home', {name}))) return;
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
  title.textContent = tt('picker_title', {home: pickerHome});
  panel.appendChild(title);
  const note = document.createElement('div');
  note.className = 'sub'; note.style.margin = '0 0 10px';
  note.textContent = t('picker_note');
  panel.appendChild(note);
  if (!state.remotes.length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = t('picker_empty');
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
      badge.textContent = t('in_this_home');
      const out = document.createElement('button');
      out.textContent = t('remove_from_home');
      out.addEventListener('click', async () => {
        const res = await api('/api/set_home', {remote: rm.name, home: null});
        toast(res.msg, res.ok ? 'ok' : 'err');
        await refresh(); renderHomes();
      });
      row.appendChild(badge); row.appendChild(out);
    } else if (!rm.home) {
      const into = document.createElement('button');
      into.className = 'primary'; into.textContent = t('add_into');
      into.addEventListener('click', async () => {
        const res = await api('/api/set_home', {remote: rm.name, home: pickerHome});
        toast(res.msg, res.ok ? 'ok' : 'err');
        await refresh(); renderHomes();
      });
      row.appendChild(into);
    } else {
      const tag = document.createElement('span');
      tag.style.cssText = 'color:var(--muted); font-size:13px; white-space:nowrap';
      tag.textContent = tt('belongs_to', {home: rm.home});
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
    list.innerHTML = '<div class="empty">' + t('empty_no_home') + '</div>';
  }
  state.homes.forEach(h => {
    const count = state.remotes.filter(r => (r.home || null) === h).length;
    list.appendChild(homeCard(h, count, true));
    if (pickerHome === h) list.appendChild(renderPicker());
  });
  const loose = state.remotes.filter(r => !r.home).length;
  if (loose) list.appendChild(homeCard(t('ungrouped'), loose, false));
}
document.getElementById('create-home-btn').addEventListener('click', async () => {
  const name = document.getElementById('new-home-name').value.trim();
  if (!name) { toast(t('enter_home_name'), 'err'); return; }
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
  {labelKey: 'row_lang', act: 'lang'},
  {labelKey: 'row_qna', act: 'faq'},
  {labelKey: 'row_guide', act: 'guide'},
  {labelKey: 'row_advanced', act: 'advanced'},
  {labelKey: 'row_privacy', act: 'privacy'},
  {labelKey: 'row_notify', act: 'notify'},
  {labelKey: 'row_mascot', act: 'mascot'},
  {labelKey: 'row_about', act: 'about'}
];
function buildLangPanel() {
  const panel = document.createElement('div');
  LANGS.forEach(l => {
    const row = document.createElement('div');
    row.className = 'srow';
    const g = document.createElement('div');
    g.className = 'grow'; g.textContent = l.name;
    row.appendChild(g);
    if (l.code === LANG) {
      const ck = document.createElement('b');
      ck.textContent = '✓'; ck.style.color = 'var(--ok)';
      row.appendChild(ck);
    }
    row.addEventListener('click', () => setLang(l.code));
    panel.appendChild(row);
  });
  return panel;
}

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
    cnt.textContent = tt('data_count', {r: state.remotes.length, b: nb, h: state.homes.length});
  }
  const av = document.getElementById('about-version');
  if (av && state.app) av.textContent = 'v' + state.app.version + ' · build ' + state.app.build;
  const pws = document.getElementById('pw-status');
  if (pws) pws.textContent = (state.settings && state.settings.pw_set) ? t('pw_set') : t('pw_unset');
  const ps = document.getElementById('prot-status');
  if (ps) {
    const tok = (state.settings && state.settings.token) || '';
    ps.textContent = tok ? t('prot_on') : t('prot_off');
    const info = document.getElementById('prot-info');
    if (info) {
      if (tok) {
        let link = 'http://' + location.host + '/?t=' + tok;
        info.innerHTML = t('phone_link') + '<b>' + link + '</b>' +
          ((location.hostname === '127.0.0.1' || location.hostname === 'localhost')
            ? '<br><span style="color:var(--muted)">' + t('localhost_note') + '</span>'
            : '');
      } else info.innerHTML = '';
    }
  }
}
function takeStaticPanel(id, key) {
  // Panel tĩnh (Hướng dẫn / Về ứng dụng): nếu phần tử gốc đã bị lần
  // render trước dọn mất thì tạo lại, và luôn nạp nội dung theo ngôn
  // ngữ hiện tại.
  let el = document.getElementById(id);
  if (!el) {
    el = document.createElement('div');
    el.id = id;
    el.setAttribute('data-i18n-html', key);
  }
  el.innerHTML = t(key);
  return el;
}
function renderSettings() {
  const box = document.getElementById('settings-rows');
  box.innerHTML = '';
  SETTING_ROWS.forEach(r => {
    const row = document.createElement('div');
    row.className = 'srow';
    const g = document.createElement('div');
    g.className = 'grow'; g.textContent = t(r.labelKey);
    const ch = document.createElement('div');
    ch.className = 'chev'; ch.innerHTML = IC.right;
    row.appendChild(g); row.appendChild(ch);
    let panel;
    if (r.act === 'lang') panel = buildLangPanel();
    else if (r.act === 'guide') panel = takeStaticPanel('guide-box', 'guide_html');
    else if (r.act === 'about') panel = takeStaticPanel('about-box', 'about_html');
    else {
      panel = document.createElement('div');
      panel.innerHTML = t('panel_' + r.act);
    }
    if (!panel) panel = document.createElement('div');
    panel.classList.add('card', 'guide', 'spanel', 'hidden');
    settingPanels[r.act] = {row, panel};
    row.addEventListener('click', () => openPanel(r.act));
    box.appendChild(row);
    box.appendChild(panel);
  });
  const rc = document.getElementById('adv-recheck');
  if (rc) rc.addEventListener('click', async () => {
    await pollUsb();
    toast(t('recheck_toast'), 'ok');
  });
  const sp = document.getElementById('save-port-btn');
  if (sp) sp.addEventListener('click', async () => {
    const val = parseInt(document.getElementById('new-port').value, 10);
    const msg = document.getElementById('adv-port-msg');
    if (!val) { toast(t('enter_port'), 'err'); return; }
    sp.disabled = true;
    if (msg) { msg.textContent = tt('checking_port', {port: val}); msg.style.color = ''; }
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
    if (!confirm(t('confirm_disable_prot'))) return;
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
    if (!cur) { toast(t('enter_current_pw'), 'err'); return; }
    if (!confirm(t('confirm_clear_pw'))) return;
    const res = await api('/api/set_password', {action: 'clear', current: cur});
    toast(res.msg, res.ok ? 'ok' : 'err');
    if (res.ok) { await refresh(); fillSettingsDynamic(); }
  });
  const nb = document.getElementById('notify-btn');
  if (nb) nb.addEventListener('click', requestNotifyPermission);
  updateNotifyStatus();
  const mon = document.getElementById('mascot-on');
  if (mon) mon.addEventListener('click', () => { localStorage.setItem('ir-mascot', 'on'); applyMascotVisibility(); updateMascotStatus(); });
  const moff = document.getElementById('mascot-off');
  if (moff) moff.addEventListener('click', () => { localStorage.setItem('ir-mascot', 'off'); applyMascotVisibility(); updateMascotStatus(); });
  updateMascotStatus();
  const lo = document.getElementById('logout-btn');
  if (lo) lo.addEventListener('click', () => { location.href = '/logout'; });
  const stIc = document.querySelector('#support-tile .ic');
  if (stIc && !stIc.innerHTML) {
    stIc.innerHTML = IC.help;
    document.getElementById('support-tile').addEventListener('click', () => showSupport());
  }
}

// ---------- TAB Tự động hoá: Macro & Hẹn giờ ----------
let currentMacro = null;
let editingSchedId = null;
let schedDays = new Set();
function todayStr() {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') +
         '-' + String(d.getDate()).padStart(2, '0');
}

function _showSub(id) {
  Object.values(VIEWS).forEach(x => document.getElementById(x).classList.add('hidden'));
  hideSubs();
  const v = document.getElementById(id);
  v.classList.remove('hidden'); restartAnim(v);
  document.getElementById('usb-badge').classList.remove('hidden');
}
function showAuto() { _showSub('view-auto'); renderAutoHub(); }
function showMacros() { _showSub('view-macros'); renderMacros(); }
function showSchedules() { _showSub('view-schedules'); renderSchedules(); }
function showSupport() { _showSub('view-support'); }
document.getElementById('auto-back-btn').addEventListener('click', () => showTab('smart'));
document.getElementById('auto-entry').addEventListener('click', () => showAuto());
document.getElementById('auto-macro-entry').addEventListener('click', () => showMacros());
document.getElementById('auto-sched-entry').addEventListener('click', () => showSchedules());
document.getElementById('macros-back-btn').addEventListener('click', () => showAuto());
document.getElementById('scheds-back-btn').addEventListener('click', () => showAuto());
document.getElementById('support-back-btn').addEventListener('click', () => showTab('settings'));
document.querySelector('#auto-entry .chev').innerHTML = IC.right;
document.querySelector('#auto-macro-entry .chev').innerHTML = IC.right;
document.querySelector('#auto-sched-entry .chev').innerHTML = IC.right;
document.querySelectorAll('#view-support .chev').forEach(c => { c.innerHTML = IC.right; });

function getMacro(name) { return (state.macros || []).find(m => m.name === name); }
function stepLabel(st) {
  return st.type === 'delay' ? tt('step_delay', {s: st.seconds})
                             : tt('step_send', {remote: st.remote, button: st.button});
}
function schedTargetLabel(s) {
  return s.kind === 'macro' ? tt('sched_target_macro', {name: s.macro}) : s.remote + ' · ' + s.button;
}
function schedRepeatLabel(s) {
  if (s.once_date) return tt('repeat_once_label', {date: s.once_date});
  if (s.days && s.days.length === 7) return t('repeat_daily');
  return (s.days || []).map(d => dayLabels()[d]).join(' ');
}
function renderAutoHub() {
  document.getElementById('auto-macro-count').textContent =
    tt('macros_count_hub', {n: (state.macros || []).length});
  document.getElementById('auto-sched-count').textContent =
    tt('scheds_count_hub', {n: (state.schedules || []).length});
}
function renderMacros() {
  const ml = document.getElementById('macro-list');
  ml.innerHTML = '';
  if (!(state.macros || []).length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = t('macros_empty');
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
    sub.textContent = tt('steps_count', {n: m.steps.length});
    g.appendChild(b); g.appendChild(sub);
    const run = document.createElement('button');
    run.textContent = t('run');
    run.addEventListener('click', async () => {
      const res = await api('/api/run_macro', {name: m.name});
      toast(res.msg, res.ok ? 'ok' : 'err');
    });
    const edit = document.createElement('button');
    edit.textContent = t('edit');
    edit.addEventListener('click', () => showMacro(m.name));
    row.appendChild(g); row.appendChild(run); row.appendChild(edit);
    ml.appendChild(row);
  });
}
function renderSchedules() {
  const sl = document.getElementById('schedule-list');
  sl.innerHTML = '';
  if (!(state.schedules || []).length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = t('schedules_empty');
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
    const tt2 = document.createElement('span');
    tt2.textContent = schedTargetLabel(s);
    title.appendChild(tb); title.appendChild(tt2);
    const sub = document.createElement('div');
    sub.className = 'sub'; sub.style.margin = '2px 0 0';
    sub.textContent = schedRepeatLabel(s) +
      (s.last_run ? tt('ran_suffix', {when: s.last_run}) +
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
    const ed = document.createElement('button');
    ed.textContent = t('edit');
    ed.addEventListener('click', () => showScheduleEdit(s));
    const del = document.createElement('button');
    del.className = 'danger'; del.textContent = t('del');
    del.addEventListener('click', async () => {
      if (!confirm(tt('confirm_delete_schedule', {time: s.time, target: schedTargetLabel(s)}))) return;
      const res = await api('/api/delete_schedule', {id: s.id});
      toast(res.msg, res.ok ? 'ok' : 'err');
      if (res.ok) { await refresh(); renderSchedules(); }
    });
    row.appendChild(g); row.appendChild(tg); row.appendChild(ed); row.appendChild(del);
    sl.appendChild(row);
  });
}
document.getElementById('create-macro-btn').addEventListener('click', async () => {
  const name = document.getElementById('new-macro-name').value.trim();
  if (!name) { toast(t('enter_macro_name'), 'err'); return; }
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
  if (!m) { showMacros(); return; }
  document.getElementById('macro-title').textContent = m.name;
  document.getElementById('macro-sub').textContent =
    tt('macro_steps_sub', {n: m.steps.length});
  const box = document.getElementById('macro-steps');
  box.innerHTML = '';
  if (!m.steps.length) {
    const d = document.createElement('div');
    d.className = 'empty';
    d.textContent = t('steps_empty');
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
  if (!remote || !button) { toast(t('no_remote_btn'), 'err'); return; }
  const res = await api('/api/macro_add_step',
    {macro: currentMacro, step: {type: 'send', remote, button}});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); renderMacroEditor(); }
});
document.getElementById('step-add-delay').addEventListener('click', async () => {
  const sec = parseFloat(document.getElementById('step-delay').value);
  if (!sec) { toast(t('enter_delay'), 'err'); return; }
  const res = await api('/api/macro_add_step',
    {macro: currentMacro, step: {type: 'delay', seconds: sec}});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); renderMacroEditor(); }
});
document.getElementById('macro-back-btn').addEventListener('click', () => showMacros());
document.getElementById('macro-run-btn').addEventListener('click', async () => {
  const res = await api('/api/run_macro', {name: currentMacro});
  toast(res.msg, res.ok ? 'ok' : 'err');
});
document.getElementById('macro-rename-btn').addEventListener('click', async () => {
  const nn = prompt(t('prompt_macro_name'), currentMacro);
  if (!nn || !nn.trim() || nn.trim() === currentMacro) return;
  const res = await api('/api/rename_macro', {name: currentMacro, new_name: nn.trim()});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { currentMacro = nn.trim(); await refresh(); renderMacroEditor(); }
});
document.getElementById('macro-delete-btn').addEventListener('click', async () => {
  if (!confirm(tt('confirm_delete_macro', {name: currentMacro}))) return;
  const res = await api('/api/delete_macro', {name: currentMacro});
  toast(res.msg, res.ok ? 'ok' : 'err');
  if (res.ok) { await refresh(); showMacros(); }
});

// ---------- Màn hình thêm / sửa Hẹn giờ ----------
function buildDayChips(selected) {
  schedDays = new Set(selected);
  const days = document.getElementById('sched-days');
  days.innerHTML = '';
  dayLabels().forEach((lb, d) => {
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
function _showScheduleForm() {
  _showSub('view-schedule');
}
function showScheduleNew() {
  editingSchedId = null;
  _showScheduleForm();
  document.getElementById('sched-title').textContent = t('add_schedule_title');
  document.getElementById('sched-kind').value = 'button';
  document.getElementById('sched-button-pick').classList.remove('hidden');
  document.getElementById('sched-macro-pick').classList.add('hidden');
  document.getElementById('sched-repeat').value = 'once';
  document.getElementById('sched-days').classList.add('hidden');
  document.getElementById('sched-date-row').classList.remove('hidden');
  const di = document.getElementById('sched-date');
  di.min = todayStr(); di.value = todayStr();
  fillScheduleSelects();
  buildDayChips([0, 1, 2, 3, 4]);
}
function showScheduleEdit(s) {
  editingSchedId = s.id;
  _showScheduleForm();
  document.getElementById('sched-title').textContent = t('edit_schedule_title');
  fillScheduleSelects();
  const kind = s.kind || 'button';
  document.getElementById('sched-kind').value = kind;
  document.getElementById('sched-button-pick').classList.toggle('hidden', kind !== 'button');
  document.getElementById('sched-macro-pick').classList.toggle('hidden', kind !== 'macro');
  if (kind === 'button') {
    const rs = document.getElementById('sched-remote');
    if (s.remote) { rs.value = s.remote; fillScheduleButtons(); }
    if (s.button) document.getElementById('sched-button').value = s.button;
  } else if (s.macro) {
    document.getElementById('sched-macro').value = s.macro;
  }
  document.getElementById('sched-time').value = s.time || '';
  let repeat = 'custom';
  if (s.once_date) repeat = 'once';
  else if (s.days && s.days.length === 7) repeat = 'daily';
  document.getElementById('sched-repeat').value = repeat;
  document.getElementById('sched-days').classList.toggle('hidden', repeat !== 'custom');
  document.getElementById('sched-date-row').classList.toggle('hidden', repeat !== 'once');
  const di = document.getElementById('sched-date');
  di.min = todayStr();
  di.value = s.once_date || todayStr();
  buildDayChips(s.days || []);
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
document.getElementById('sched-back-btn').addEventListener('click', () => showSchedules());
document.getElementById('sched-save-btn').addEventListener('click', async () => {
  const kind = document.getElementById('sched-kind').value;
  const time = document.getElementById('sched-time').value;
  const repeat = document.getElementById('sched-repeat').value;
  if (!time) { toast(t('pick_time_first'), 'err'); return; }
  const body = {kind, time, repeat, days: [...schedDays]};
  if (repeat === 'once') {
    body.date = document.getElementById('sched-date').value;
    if (body.date && new Date(body.date + 'T' + time) <= new Date()) {
      toast(t('past_toast'), 'err');
      return;
    }
  }
  if (kind === 'button') {
    body.remote = document.getElementById('sched-remote').value;
    body.button = document.getElementById('sched-button').value;
    if (!body.remote || !body.button) {
      toast(t('no_remote_btn_sched'), 'err'); return;
    }
  } else {
    body.macro = document.getElementById('sched-macro').value;
    if (!body.macro) {
      toast(t('no_macro_sched'), 'err'); return;
    }
  }
  if (editingSchedId) {
    body.id = editingSchedId;
    const res = await api('/api/edit_schedule', body);
    toast(res.msg, res.ok ? 'ok' : 'err');
    if (res.ok) { await refresh(); showSchedules(); }
  } else {
    const res = await api('/api/create_schedule', body);
    toast(res.msg, res.ok ? 'ok' : 'err');
    if (res.ok) { await refresh(); showSchedules(); }
  }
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
      txt.textContent = t('usb_connected');
      barTxt.textContent = t('bar_connected');
      about.textContent = s.msg;
    } else if (s.state === 'disconnected') {
      txt.textContent = t('usb_disconnected');
      barTxt.textContent = t('bar_disconnected');
      about.textContent = t('usb_none');
    } else {
      txt.textContent = 'USB: ' + s.msg;
      barTxt.textContent = t('bar_prefix') + s.msg;
      about.textContent = s.msg;
    }
    const adv = document.getElementById('adv-usb');
    if (adv) adv.textContent = about.textContent;
    badge.title = s.msg || '';
  } catch (e) {
    badge.className = 'usb-badge error' + (currentTab === 'ir' && !current ? ' hidden' : '');
    txt.textContent = t('usb_check_fail');
    bar.className = 'usb-bar disconnected';
    barTxt.textContent = t('bar_check_fail');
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
  if (st) st.textContent = t === 'light' ? tt('theme_light') : tt('theme_dark');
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

// ---------- Thông báo khi hẹn giờ chạy (SSE + Notification) ----------
let lastEventId = 0;
function initEvents() {
  if (!window.EventSource) return;
  const es = new EventSource('/api/events');
  es.onmessage = (e) => {
    let evt;
    try { evt = JSON.parse(e.data); } catch (err) { return; }
    if (!evt || evt.type !== 'schedule') return;
    if (evt.id && evt.id <= lastEventId) return;
    if (evt.id) lastEventId = evt.id;
    onScheduleEvent(evt);
  };
}
function onScheduleEvent(evt) {
  const vars = {time: evt.time, target: evt.target};
  let msg;
  if (evt.phase === 'start') msg = tt('notif_start', vars);
  else if (evt.ok) msg = tt('notif_done_ok', vars);
  else msg = tt('notif_done_fail', vars);
  toast(msg, evt.ok === false ? 'err' : 'ok');
  showSystemNotification(msg);
  if (evt.phase === 'start') showMascotBubble(msg);
  else mascotReact(evt.ok ? 'happy' : 'sad', msg);
}
function showSystemNotification(body) {
  try {
    if (localStorage.getItem('ir-notify') !== 'on') return;
    if (!('Notification' in window)) return;
    if (Notification.permission !== 'granted') return;
    new Notification('IR Web Remote', {body: body, icon: '/icon-192.png', tag: 'ir-schedule'});
  } catch (e) { /* bỏ qua nếu trình duyệt chặn */ }
}
async function requestNotifyPermission() {
  if (!('Notification' in window)) { updateNotifyStatus(); return; }
  try {
    const p = await Notification.requestPermission();
    if (p === 'granted') localStorage.setItem('ir-notify', 'on');
  } catch (e) { /* Safari cũ: callback style */ }
  updateNotifyStatus();
}
function updateNotifyStatus() {
  const el = document.getElementById('notify-status');
  if (!el) return;
  if (!('Notification' in window)) { el.textContent = t('notify_unsupported'); return; }
  if (Notification.permission === 'denied') { el.textContent = t('notify_blocked'); return; }
  const on = Notification.permission === 'granted' && localStorage.getItem('ir-notify') === 'on';
  el.textContent = on ? t('notify_on') : t('notify_off');
}

// ---------- Mascot Waifu ----------
let mascotEl = null, mascotBubbleTimer = null, mascotClassTimer = null;
function initMascot() {
  if (mascotEl) return;
  const d = document.createElement('div');
  d.id = 'mascot';
  d.className = 'waifu';
  d.innerHTML = '<div class="bubble"></div><video id="mascot-vid" autoplay muted loop playsinline preload="auto" poster="/nihilux.webp" src="/mascot-idle.mp4"></video>';
  d.addEventListener('click', () => mascotReact('happy'));
  document.body.appendChild(d);
  mascotEl = d;
  applyMascotVisibility();
}
function applyMascotVisibility() {
  if (!mascotEl) return;
  mascotEl.classList.toggle('hidden-mascot', localStorage.getItem('ir-mascot') === 'off');
}
function showMascotBubble(text, ms) {
  if (!mascotEl || mascotEl.classList.contains('hidden-mascot')) return;
  const b = mascotEl.querySelector('.bubble');
  if (!b || !text) return;
  b.textContent = text;
  b.classList.add('show');
  clearTimeout(mascotBubbleTimer);
  mascotBubbleTimer = setTimeout(() => b.classList.remove('show'), ms || 2200);
}
let mascotRevertTimer = null;
function mascotClip(name) {
  const v = document.getElementById('mascot-vid');
  if (!v) return;
  const src = '/mascot-' + name + '.mp4';
  if (!v.src.endsWith(src)) {
    v.src = src;
    const p = v.play();
    if (p) p.catch(() => {});
  }
}
function mascotReact(kind, text) {
  if (!mascotEl || mascotEl.classList.contains('hidden-mascot')) return;
  mascotClip(kind === 'happy' ? 'happy' : 'sad');
  clearTimeout(mascotRevertTimer);
  mascotRevertTimer = setTimeout(() => mascotClip('idle'), 3800);
  const pool = t(kind === 'happy' ? 'bubble_sent' : 'bubble_fail');
  const line = text || (Array.isArray(pool) ? pool[Math.floor(Math.random() * pool.length)] : '');
  if (line) showMascotBubble(line);
}
function updateMascotStatus() {
  const el = document.getElementById('mascot-status');
  if (!el) return;
  el.textContent = t(localStorage.getItem('ir-mascot') === 'off' ? 'mascot_off_txt' : 'mascot_on_txt');
}

(async () => { applyLang(); await refresh(); renderSettings(); showTab('ir'); pollUsb(); initEvents(); initMascot(); })();
