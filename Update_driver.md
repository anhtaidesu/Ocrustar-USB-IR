
Muse



























NANG-CAP-DRIVER.md
Vá driver ocrustar.py + tài liệu — làm trên PC của bạn
Hai mục trong danh sách rà soát nằm ở phía driver ocrustar.py (repo
deadboy18/Ocrustar-USB-IR) chứ không nằm ở web_remote.py, nên cần sửa
ngay trong thư mục repo của bạn (D:/Code/Ocrustar-USB-IR).
Mỗi mục dưới đây là tìm–thay thế chính xác trong VS Code (Ctrl+H).

Mục 1 — transmit() phải báo lỗi thật thay vì luôn in "Done"
Vấn đề: transmit() bỏ qua kết quả của _write() và luôn in ✓ Done
dù ghi USB thất bại hoặc thiết bị không xác nhận.

Mở ocrustar.py, tìm đoạn cuối của hàm transmit():

        for i, frame in enumerate(frames):
            hex_str = " ".join(f"{b:02X}" for b in frame)
            print(f"  [{i + 1}] {hex_str}")
            self._write(frame)
            time.sleep(0.002)  # inter-frame delay

        time.sleep(0.05)
        resp = self._read(200)
        if resp:
            hex_str = " ".join(f"{b:02X}" for b in resp)
            print(f"  ← {hex_str}")

        print("  ✓ Done")
Thay bằng:

        for i, frame in enumerate(frames):
            hex_str = " ".join(f"{b:02X}" for b in frame)
            print(f"  [{i + 1}] {hex_str}")
            if not self._write(frame):
                print(f"  ✗ Ghi USB thất bại ở frame {i + 1}")
                return False
            time.sleep(0.002)  # inter-frame delay

        time.sleep(0.05)
        resp = self._read(200)
        if resp:
            hex_str = " ".join(f"{b:02X}" for b in resp)
            print(f"  ← {hex_str}")

        if resp and resp[:4] in (b"\xff\xff\xff\xff", b"\xfa\xfa\xfa\xfa"):
            print("  ✓ Done")
            return True
        print("  ✗ Thiết bị không xác nhận")
        return False
Quan trọng — đã kiểm chứng trên máy thật (28/11): tài liệu repo
và bản rà soát ban đầu đều tưởng phản hồi sau khi phát là
FF FF FF FF, nhưng chiếc EKX5S-T (PID 0132) của bạn thực tế trả
FA FA FA FA 22 01 sau khi phát thành công (đèn vẫn bật/tắt
đúng mà bản vá cũ báo lỗi). Vì vậy điều kiện xác nhận ở trên chấp
nhận cả hai mẫu — nếu bạn đã vá theo bản hướng dẫn trước thì chỉ
cần sửa đúng đoạn if resp ... này.
Sau đó, trong hàm main(), tìm:

        if args.send_test:
            dev.transmit(NEC_TEST_SIGNAL, args.freq, force_type)

        if args.send_raw:
            timings = [int(x.strip()) for x in args.send_raw.split(",")]
            dev.transmit(timings, args.freq, force_type)
Thay bằng:

        if args.send_test:
            if not dev.transmit(NEC_TEST_SIGNAL, args.freq, force_type):
                sys.exit(2)

        if args.send_raw:
            timings = [int(x.strip()) for x in args.send_raw.split(",")]
            if not dev.transmit(timings, args.freq, force_type):
                sys.exit(2)
Kết quả: phát hỏng thì lệnh thoát với mã 2 và dòng ✗ ... rõ ràng.
Phía web_remote.py bản mới cũng đã tự kiểm tra dòng xác nhận
← ... trong kết quả (chấp nhận cả FF FF FF FF lẫn
FA FA FA FA ... như máy của bạn trả), nên kể cả chưa vá driver,
web cũng không còn báo "Đã phát" khi dongle không xác nhận — vá
xong thì cả hai lớp cùng khớp nhau.

Kiểm tra nhanh sau khi vá: rút dongle ra rồi chạy thử
python ocrustar.py --send-raw "9000,4500,560,560" — phải báo lỗi
(exit code khác 0), không còn ✓ Done.

Mục 2 — Sửa tài liệu mã hóa LEB128 (README.md + docs/PROTOCOL.md)
Theo rà soát code (ocrustar.py, quanh dòng 159): bộ mã hóa dùng
HAI chế độ, không phải mọi giá trị đều chia 16 như tài liệu đang ghi:

Giá trị ≤ 2032: lưu theo đơn vị 16 µs (tức giá trị chia 16).
Giá trị > 2032: lưu trực tiếp theo microsecond.
Trong docs/PROTOCOL.md (quanh dòng 199) và trong README.md,
tìm câu chữ kiểu "all timing values are divided by 16" /
"values are stored in units of 16 µs" và thay bằng:

Timing values use two LEB128 encoding modes: values ≤ 2032 are
stored divided by 16 (unit = 16 µs); values > 2032 are stored as
raw microseconds.
Sửa xong tài liệu mới khớp code — tránh người bảo trì sau này
(nói thẳng là chính mình vài tháng nữa) hiểu sai mà sửa hỏng.

Mục 8 — Dọn repo
Đưa file .gitignore đi kèm vào thư mục gốc của repo
   (đã có sẵn các dòng remotes.json, remotes.json.tmp,
   remotes.json.bad, pycache/). remotes.json chứa dữ liệu
   remote cá nhân của bạn — không commit lên GitHub.
Thêm vào cuối README.md của repo đoạn sau:
## Web Remote (web_remote.py)

A phone-friendly web UI on top of this driver. Put `web_remote.py`
in the same folder as `ocrustar.py`, then run:

    python web_remote.py

Open the printed address (http://<PC-IP>:8765) on a phone connected
to the same Wi-Fi. Features: multiple named remotes grouped by
"smart home", learn buttons from a real remote, tap to transmit,
USB connection status, configurable port and an optional access
token (Settings → Advanced). Data is stored locally in
`remotes.json` (git-ignored).
Chưa làm trong đợt này
Mục 5 (giữ phiên USB lâu dài để phát nhanh hơn): cần viết thêm
  một worker riêng giữ kết nối dongle liên tục cho web gọi vào,
  và nên làm SAU khi vá Mục 1 — vì worker cần transmit() trả về
  kết quả thật (True/False) thì mới báo đúng được.
Mục 7 (test tự động cho bộ mã hóa): viết được dạng black-box
  quanh encode_ir() (kích thước frame ≤ 64 byte, header
  FF FF FF FF, chia frame với tín hiệu dài) và các mốc LEB128
  1, 2, 2032, 2033, 4500, 9000. Khi nào bạn vá xong Mục 1 thì
  nhắn mình, mình viết file test cho bạn chạy thử trên máy bạn
  (test cần import ocrustar.py nên phải chạy ở PC của bạn).
Chat — Muse