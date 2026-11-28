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
      if (res.ok) { el.classList.add('sent'); toast('Đã phát: ' + b.name, 'ok'); sakugaBurst(el); }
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
