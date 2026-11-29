# Giải mã ngược dongle hồng ngoại USB Ocrustar (Reverse Engineering the Ocrustar USB IR Blaster)

**Phân tích giao thức đầy đủ và driver mã nguồn mở cho Ocrustar Smart IR Blaster (VID `045C` / PID `02AA`)**

<p align="center">
  <img src="images/device_photo.png" alt="Ocrustar USB IR Blaster" width="400">
  <br>
  <em>Dongle hồng ngoại USB Ocrustar — một thiết bị 6 đô la nói một giao thức phức tạp đến bất ngờ</em>
</p>

> **Lưu ý về bản fork:** Đây là bản fork của [anhtaidesu](https://github.com/anhtaidesu). Phần giải mã ngược và driver bên dưới là của **deadboy18**, được giữ nguyên trừ vài chỗ hiệu chỉnh nhỏ có đánh dấu **"Ghi chú của fork"**. Bản fork bổ sung: **web remote** (điều khiển dongle từ điện thoại), **ứng dụng Windows (EXE)** có cửa sổ điều khiển, và kiểm thử/hỗ trợ biến thể **EKX5S-T (PID `0132`)** — xem mục [Những bổ sung của fork](#fork-additions).
>
> **Ngôn ngữ:** **Tiếng Việt** · [English](README.en.md) · [日本語](README.ja.md) · [中文](README.zh.md) · [한국어](README.ko.md)

---

## Mục lục

- [Bối cảnh](#background)
- [Phần cứng](#hardware)
- [Cách tiếp cận giải mã ngược](#reverse-engineering)
- [Đặc tả giao thức](#protocol)
- [Đường ống mã hoá](#encoding)
- [Những cái bẫy](#gotchas)
- [Mổ xẻ bản giải mã APK](#apk)
- [Cơ sở dữ liệu IR đám mây (Kookong SDK)](#cloud)
- [Giao thức BLE](#ble)
- [Ba lỗi tốn 15 phiên bản mới sửa xong](#bugs)
- [Mã nguồn chạy được](#working-code)
- [Gỡ lỗi & khắc phục sự cố](#debugging)
- [Tra cứu nhanh giao thức](#quick-reference)
- [Công trình liên quan](#related-work)
- [Lịch sử phiên bản](#versions)
- [Cấu trúc kho mã](#repo-structure)
- [Những bổ sung của fork: Web Remote & ứng dụng Windows](#fork-additions)
  - [Web Remote](#web-remote)
  - [Ứng dụng Windows (EXE)](#windows-app)
  - [Lưu ý bảo mật](#security)
  - [Driver đã thay đổi những gì](#driver-changes)
- [Giấy phép](#license)

---

<a id="background"></a>
## Bối cảnh

Ứng dụng chính hãng tên là **Ocrustar** ([Google Play](https://play.google.com/store/apps/details?id=com.payne.okux&hl=en) · [App Store](https://apps.apple.com/my/app/ocrustar/id1544017376) · [APKPure](https://apkpure.com/ocrustar-remote-control/com.payne.okux)), tên gói `com.payne.okux`, xây trên ElkSmart IR SDK (`com.esmart.ir`).

Các thiết bị này là biến thể đổi nhãn của một thiết kế xuất hiện dưới nhiều cái tên: ElkSmart, ZaZa Remote, Tiqiaa TView, ROCK IR và nhiều hãng khác. Tất cả dùng chung một họ chipset và giao thức, nhưng chi tiết mã hoá cụ thể khác nhau giữa các đời phần cứng. Thiết bị được phân tích ở đây tự nhận là **D226** khi bắt tay và dùng một đường ống mã hoá đặc biệt thú vị có cả nén Huffman — phức tạp hơn biến thể D552 đời cũ.

Dù được bán rộng rãi, giao thức USB này **không có tài liệu chính thức nào**. Cách duy nhất để điều khiển thiết bị ngoài ứng dụng Android của hãng là giải mã ngược giao thức từ con số không. Đó chính là việc dự án này ghi lại.

### Vì sao phải làm vậy?

- **Tự động hoá nhà thông minh**: Gửi lệnh IR từ Raspberry Pi, máy chủ hoặc script
- **Không lệ thuộc điện thoại**: Điều khiển TV/điều hoà/loa soundbar từ bất kỳ máy tính nào
- **Thao tác hàng loạt**: Viết script cho các macro IR phức tạp (ví dụ "tắt mọi thứ lúc nửa đêm")
- **Bảo tồn**: Ứng dụng Ocrustar có thể biến mất khỏi Play Store bất cứ lúc nào — và nó còn lệ thuộc vào máy chủ đám mây ở Trung Quốc, thứ chưa chắc tồn tại mãi

---

<a id="hardware"></a>
## Phần cứng

| Thuộc tính | Giá trị |
|---|---|
| USB VID | `0x045C` (của Renesas/NEC — thiết bị "mượn" dùng) |
| USB PID | `0x02AA` |
| Lớp USB | Vendor-specific (0xFF) |
| Đầu cuối | 1× Bulk IN (`0x81`), 1× Bulk OUT (`0x01`) |
| Kích thước gói tối đa | 64 byte |
| Tần số sóng mang | Cấu hình được, thường là 38 kHz |
| Hình dạng | Đầu cắm USB-A ~15 × 10 × 5 mm |
| Chipset | SoC không nhãn, nền ARM |
| Tên thiết bị trên Windows | `SMART` (Nhà sản xuất: `SMTCTL`) |

Thiết bị xuất hiện như một thiết bị USB tiêu chuẩn với các đầu cuối bulk riêng của hãng. Không có giao diện HID, không có lớp IR chuẩn nào — mọi thứ đều độc quyền.

```
InstanceId   : USB\VID_045C&PID_02AA\5&33432EA&0&6
FriendlyName : SMART
Manufacturer : SMTCTL
Status       : OK
```

**Đã kiểm thử thêm ở bản fork:** **EKX5S-T** (bản USB-C) — VID `0x045C` / PID `0x0132`, tên thiết bị trên Windows là `Smart IR Blaster` (Nhà sản xuất: `ELKSMART`). Cùng họ giao thức; xem ghi chú của fork về ACK khi phát tại mục [Phát tín hiệu IR](#protocol).

---

<a id="reverse-engineering"></a>
## Cách tiếp cận giải mã ngược

Quá trình giải mã ngược đi theo chiến lược nhiều lớp, từ ngoài vào trong.

### Bước 1: Phân tích mô tả USB (Descriptor)

Bước đầu tiên chỉ đơn giản là cắm thiết bị vào và đọc các mô tả USB bằng `lsusb -v` (Linux) và USBDeview (Windows).

```
Bus 001 Device 007: ID 045c:02aa
  bDeviceClass         0
  bDeviceSubClass      0
  Endpoint Descriptor:
    bEndpointAddress     0x01  EP 1 OUT
    bmAttributes         2        Bulk
    wMaxPacketSize       64
  Endpoint Descriptor:
    bEndpointAddress     0x81  EP 1 IN
    bmAttributes         2        Bulk
    wMaxPacketSize       64
```

Quan sát quan trọng: các đầu cuối là bulk (không phải interrupt/HID), gói tối đa 64 byte, và VID `045C` (vốn đăng ký cho Renesas/NEC — thiết bị mượn VID của họ). PID `02AA` về sau trở nên quan trọng trong lúc bắt tay — firmware thực ra vọng lại chính PID của nó làm mã định danh.

### Bước 2: Giải mã APK (Decompilation)

Ứng dụng Android Ocrustar (`com.payne.okux` v6.2.9) được giải mã bằng **JADX 1.5.1**. Ứng dụng là một lớp vỏ Java/Kotlin bọc quanh ElkSmart IR SDK (`com.esmart.ir`). Các phát hiện chính:

**Lớp Java** — Lớp `UsbHostManager` quản lý giao tiếp USB. Mã dùng `CommunicationRunnable` cho máy trạng thái xác thực, với các mốc rõ ràng cho từng giai đoạn của giao thức. Các câu lệnh log gỡ lỗi còn sót lại trong mã cực kỳ hữu ích để khẳng định cấu trúc lệnh và thứ tự tham số trước khi bắt được bất kỳ gói tin nào.

**Lớp IROTG** — Logic mã hoá IR cốt lõi nằm ở `com.esmart.ir.IROTG`, nơi xử lý đường ống phát WAVZip+Huffman và phép biến đổi byte `~reverseBits(value)`. Phương thức `a(byte)` sau giải mã chính là "tấm bia Rosetta" để hiểu hàm biến đổi này.

**Bộ mã hoá WAVZip** — Nằm ở `com.esmart.ir.otg.b`, file Kotlin này cài đặt phép nén từ điển theo cặp xung. Lớp so sánh `com.esmart.ir.otg.c` tiết lộ hành vi sắp xếp then chốt: các cặp được sắp theo tổng thời lượng, không chỉ theo tần suất.

**Bộ mã hoá Huffman** — Trải từ `b.a` đến `b.f` trong gói HufMZip. Việc dùng `PriorityQueue<e>` trong bộ dựng cây là phát hiện then chốt giải thích vì sao `heapq` của Python cho ra cây sai.

### Bước 3: Phân tích thư viện native

Các thư viện `libelksmart.so` / `libkksdk.so` (ARM, 32-bit) được đưa vào **Ghidra** để phân tích tĩnh. Các hàm quan trọng được xác định:

1. **Nén xung** — Hàm nhận mảng thời gian IR thô và nén bằng cách trích hai cặp xung xuất hiện nhiều nhất làm mục từ điển
2. **Bộ mã hoá LEB128** — Mã hoá số nguyên độ dài biến thiên, nhưng có một điểm ngoặt then chốt: mọi giá trị đều được chia cho 16 trước khi mã hoá (một bước tiền tỉ lệ không được ghi ở bất cứ đâu)
3. **Bộ mã hoá Huffman** — Bộ dựng cây Huffman hoàn chỉnh dùng hàng đợi ưu tiên, áp dụng lên luồng xung đã nén
4. **Biến đổi byte** — Mọi byte của giao thức đều bị đảo bit rồi đảo ngược (invert) trước khi truyền
5. **Checksum** — Một thuật toán tổng kiểm tra cụ thể áp dụng cho mỗi khung 62 byte

Thư viện native của Kookong SDK (`libkksdk.so`) cũng chứa khoá mã hoá 16 byte `Kf9j8Si15EKM9h4u` dùng cho mã hoá dữ liệu API, dù bản thân thuật toán là tuỳ biến (không phải AES chuẩn).

### Bước 4: Bắt gói tin & đối chiếu

Khi giao thức đã được hiểu một phần từ phân tích tĩnh, lưu lượng USB được bắt bằng **Wireshark** với plugin USBPcap (Windows) và `usbmon` (Linux). Các tín hiệu IR đã biết (lệnh giao thức NEC với mẫu bit dự đoán được) được gửi qua ứng dụng, và các gói USB thu được đem đối chiếu với đầu ra mã hoá kỳ vọng.

Bước này khẳng định mọi tầng mã hoá và tiết lộ định dạng khung chính xác, gồm cả trường mã hoá tần số và độ dài dữ liệu.

**Cài đặt USBPcap trên Windows:**

```powershell
# Install USBPcap from https://desowin.org/usbpcap/ and reboot
# Identify your USB root hub:
USBPcapCMD.exe
# Start capture (pick the hub with the SMART device):
USBPcapCMD.exe -d \\.\USBPcap1 -A -o capture.pcapng
# In another terminal, run the script:
python ocrustar.py --send-test
# Stop capture with Ctrl+C, open in Wireshark
# Useful filters: usb.transfer_type == 3 (bulk), usb.data_len > 0
```

---

<a id="protocol"></a>
## Đặc tả giao thức

### Tầng vận chuyển USB

Mọi giao tiếp dùng truyền bulk trên đầu cuối `0x01` (OUT, máy chủ → thiết bị) và `0x81` (IN, thiết bị → máy chủ). Kích thước truyền tối đa là 64 byte.

Dữ liệu lớn bị cắt thành các khung 63 byte: 62 byte dữ liệu + 1 byte checksum. Mảnh cuối có thể ngắn hơn và không có checksum.

### Trình tự bắt tay

Mỗi phiên làm việc bắt đầu bằng cái bắt tay ba bước:

```
Host  →  Device:   FC FC FC FC          (4 bytes: "hello")
Device →  Host:    FC FC FC FC XX YY    (6 bytes: "hello + device type")
Host  →  Device:   FA FA FA FA          (4 bytes: "acknowledged")
```

Hai byte `XX YY` trong phản hồi của thiết bị xác định biến thể phần cứng:

| XX | YY | Loại thiết bị | Mã hoá |
|---|---|---|---|
| `0x02` | `0xAA` | D226 / D571 | Nén xung + Huffman |
| `0x70` | `0x01` | D552 | Chỉ nén xung |

D226 là biến thể mới hơn, phổ biến hơn. D552 là đời cũ hơn, bỏ qua tầng Huffman.

**Quan trọng**: Cái bắt tay phải hoàn tất trong ~1 giây. Nếu thiết bị không đáp `FC FC FC FC` trong 200ms, thử lại tối đa 3 lần. Việc xả (flush) đầu cuối USB trước lần thử đầu tiên giúp tránh dữ liệu cũ làm nhiễu cái bắt tay.

ACK `FA FA FA FA` là **bắt buộc**. Bỏ qua nó (như một số bản cài đặt bên thứ ba vẫn làm) khiến thiết bị ở trạng thái chưa sẵn sàng: nó vẫn nhận lệnh phát nhưng phớt lờ.

### Định danh thiết bị

Hai byte `XX YY` trong phản hồi bắt tay tương ứng với USB PID (`02 AA` → `0x02AA`). Đây không phải trùng hợp — firmware vọng lại chính PID của nó làm mã định danh.

Nếu 4 byte đầu của phản hồi là `FA FA FA FA` thay vì `FC FC FC FC`, thì byte 4–5 chứa dữ liệu phiên bản firmware thay vì loại thiết bị.

### Phát tín hiệu IR

Sau khi bắt tay, tín hiệu IR được gửi dưới dạng dữ liệu đã mã hoá với phần đầu cố định:

```
FF FF FF FF [freq_hi] [freq_mid] [freq_lo] [len_hi] [len_lo] [payload...]
```

- **`FF FF FF FF`** — Tiền tố (4 byte)
- **Tần số** — 3 byte, đã biến đổi, mã hoá thành `(carrier_hz + 0x7FFFF)`, chia vào các byte theo thứ tự `[bits 15:8] [bits 23:16] [bits 7:0]`
- **Độ dài dữ liệu** — 2 byte, đã biến đổi, big-endian
- **Dữ liệu** — Tín hiệu IR đã mã hoá (xem [Đường ống mã hoá](#encoding))

Mỗi byte trong phần đầu (trường tần số và độ dài) đều bị **biến đổi**: đảo bit rồi đảo ngược bit (invert).

Thiết bị đáp lại bằng `FF FF FF FF` khi thành công (vọng lại tiền tố làm ACK).

**Ghi chú của fork:** EKX5S-T (PID `0x0132`) thì đáp lại bằng `FA FA FA FA 22 01` sau khi phát thành công. Driver trong bản fork này chấp nhận **cả hai** dạng `FF FF FF FF` và `FA FA FA FA` làm ACK của lệnh phát.

### Học tín hiệu IR

Chế độ học bắt tín hiệu IR từ remote thật:

```
Host  →  Device:   FE FE FE FE          ("start learning")
Device →  Host:    FE FE FE FE [len_hi] [len_lo] [raw_data...]
Host  →  Device:   FD FD FD FD          ("stop learning")
```

Thiết bị phản hồi khi phát hiện tín hiệu IR. Trường `len` cho biết tổng số byte dữ liệu thô sẽ theo sau. Dữ liệu có thể đến qua nhiều lần truyền USB — cứ cộng dồn đến khi đủ `len` byte.

Dữ liệu thô được giải mã như sau:

1. Với mỗi byte `b` mà `b < 0xFF`: giá trị thời gian = `b × 16 + carry`
2. Với mỗi byte `b == 0xFF`: cộng dồn `carry += 0xFF0` (dấu tràn 4080µs)

Kết quả là một mảng các giá trị thời gian tính bằng micro giây (xen kẽ mark/space). Cơ chế carry cho phép mã hoá các giá trị lớn hơn 4064µs (254 × 16).

### Truy vấn số sê-ri

Số sê-ri của thiết bị lấy được bằng:

```
Host  →  Device:   FB FB FB FB
Device →  Host:    FB FB FB FB [serial_data...]
```

Nếu phản hồi dài đúng 15 byte, số sê-ri được giải mã thành: 6 ký tự ASCII (byte 4–9), tiếp theo là 3 giá trị nguyên (byte 10–12), 1 ký tự ASCII (byte 13) và 1 số nguyên (byte 14), nối lại thành một chuỗi.

---

<a id="encoding"></a>
## Đường ống mã hoá

Đây là phần cốt lõi của giao thức và là nơi tốn nhiều công sức giải mã ngược nhất. Đường ống biến một mảng giá trị thời gian IR thô (tính bằng micro giây) thành dữ liệu nén mà thiết bị kỳ vọng.

```
Raw timings (µs)
       │
       ▼
┌─────────────────────┐
│  Pulse Compression   │  Dictionary encode top-2 pairs ("WAVZip")
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Huffman Encoding    │  D226 only (skipped for D552)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Framing + Checksum  │  62-byte chunks, mangled header
└──────────┬──────────┘
           │
           ▼
     USB bulk writes (2ms interval)
```

<p align="center">
  <img src="images/encoding_pipeline.svg" alt="Encoding Pipeline Diagram" width="800">
</p>

### Giai đoạn 1: Nén xung (WAVZip)

Cái tên "WAVZip" lấy từ tên lớp sau giải mã `com.esmart.ir.otg.b` (WAVZip.kt). Tín hiệu IR có tính lặp lại rất cao — một lệnh NEC điển hình có ~34 cặp xung nhưng chỉ dùng 2–3 thời lượng (mark, space) phân biệt. Bộ mã hoá khai thác điều này:

1. **Đếm tần suất** — Đếm số lần mỗi cặp `(mark, space)` xuất hiện
2. **Trích 2 cặp nhiều nhất** — Lấy hai cặp xuất hiện thường xuyên nhất
3. **Sắp theo thời lượng** — Cặp ngắn hơn thành chỉ số `0x00`, cặp dài hơn thành `0x01` (sắp theo tổng mark + space)
4. **Dựng phần đầu từ điển** — Phát ra hai cặp tham chiếu (mã hoá LEB128)
5. **Mã hoá tín hiệu** — Thay các cặp khớp bằng `0x00` hoặc `0x01`; các cặp không khớp được mã hoá trực tiếp

Định dạng đầu ra:

```
[pair1_mark] [pair1_space] [pair0_mark] [pair0_space] FF FF FF [encoded_pulses...]
```

Lưu ý **thứ tự ngược trực giác**: pair1 (chỉ số `0x01`, cặp dài hơn) được phát ra trước trong phần đầu, tiếp theo là pair0 (chỉ số `0x00`, cặp ngắn hơn). Dấu phân tách `FF FF FF` đánh dấu điểm kết thúc của từ điển.

**Ví dụ** — Tín hiệu NEC với các cặp 560µs/560µs (ngắn) và 560µs/1690µs (dài):

```
Dictionary: pair1=(560,1690), pair0=(560,560)
Header: LEB128(560) LEB128(1690) LEB128(560) LEB128(560) FF FF FF
Body: 00 00 00 ... 01 01 ... (0x00 for short pair, 0x01 for long pair)
```

### Giai đoạn 2: LEB128 với tiền tỉ lệ ÷16

Từng giá trị thời gian được mã hoá bằng [LEB128](https://en.wikipedia.org/wiki/LEB128) (Little-Endian Base 128), một phép mã hoá số nguyên độ dài biến thiên. Tuy nhiên, có một **bước tiền tỉ lệ then chốt** không dễ thấy chỉ từ mã nguồn:

```
encoded_value = LEB128( round(raw_microseconds / 16) )
```

Mọi giá trị thời gian đều được **chia cho 16** (có làm tròn) trước khi mã hoá LEB128. Bước tiền tỉ lệ này là thứ ánh xạ các thời gian chính xác đến micro giây vào miền byte mà thiết bị kỳ vọng. Phần cứng của thiết bị bên trong vận hành theo tick 16µs, nên tiền tỉ lệ là phép đổi micro giây thành tick của thiết bị. Thiếu bước này, các giá trị mã hoá sẽ lớn gấp 16 lần và thiết bị lặng lẽ từ chối dữ liệu.

Bản thân phép mã hoá LEB128:

```python
def leb128_encode(value):
    result = []
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            byte |= 0x80  # set continuation bit
        if (byte & 0xFF) == 0xFF:
            byte = 0xFE   # escape: 0xFF is reserved as separator
        result.append(byte)
        if not value:
            break
    return result
```

Trường hợp đặc biệt: các giá trị ≤ 1 được phát thẳng không qua tiền tỉ lệ (chúng là các byte chỉ số từ điển `0x00`/`0x01`, không phải giá trị thời gian).

**Ghi chú của fork (hiệu chỉnh):** tiền tỉ lệ mô tả ở trên chỉ áp dụng cho các giá trị **≤ 2032µs**, và chúng mã hoá thành *một* byte duy nhất `round(µs / 16)`. Giá trị **lớn hơn 2032µs** được mã hoá LEB128 từ **số micro giây thô, không tiền tỉ lệ** — bit tiếp nối (continuation bit) của byte đầu tiên là cách firmware phân biệt hai chế độ. Mọi xung mark mở đầu (lead-in, ví dụ 9000µs) đều rơi vào chế độ thô, nên cách hiểu "chia tất cả cho 16" sẽ làm hỏng đúng những xung đó: nếu tiền tỉ lệ, chúng bị gửi ngắn đi ~16 lần và đầu thu không giải mã được, dù đèn LED vẫn chớp thấy rõ. Trong chế độ thô, 4500µs mã hoá thành `94 23` và 9000µs thành `A8 46`. Bảng ví dụ dưới đây vì thế chỉ mô tả chế độ ≤ 2032µs; xem hàm `leb128_encode` trong `ocrustar.py` để thấy cài đặt thực tế.

**Ví dụ tiền tỉ lệ (chế độ ≤ 2032µs):**

| Thô (µs) | ÷16 (làm tròn) | LEB128 |
|---|---|---|
| 560 | 35 | `0x23` |
| 1690 | 106 | `0x6A` |
| 4500 | 281 | `0x99 0x02` |
| 9000 | 563 | `0xB3 0x04` |
| 40000 | 2500 | `0xC4 0x13` |

*(Ba hàng cuối là bảng gốc của tác giả theo cách hiểu cũ; theo cơ chế hai chế độ hiện tại, các giá trị > 2032µs dùng mã hoá thô như ghi chú của fork ở trên.)*

### Giai đoạn 3: Mã hoá Huffman (chỉ D226)

Biến thể D226 thêm một tầng nén Huffman lên trên dữ liệu đã nén xung. Đây là phần phức tạp nhất của giao thức.

**Dựng cây:**

1. Đếm tần suất byte trong luồng đã nén xung
2. Dựng cây Huffman bằng **hàng đợi ưu tiên min-heap**
3. Hàng đợi ưu tiên phải khớp chính xác hành vi xử lý hoà (tie-breaking) của `java.util.PriorityQueue` — firmware được biên dịch từ mã Java/JNI dùng lớp này

**Định dạng tuần tự hoá:**

```
[symbol_count_hi] [symbol_count_lo]    — number of unique symbols (2 bytes)
[sym0] [weight0_hi] [weight0_lo]       — symbol and its FREQUENCY (3 bytes each)
[sym1] [weight1_hi] [weight1_lo]
...
[pad_bits]                              — number of padding bits in last byte (1 byte)
[huffman_bitstream...]                  — the compressed data
```

**Chi tiết then chốt:** Bảng ký hiệu lưu **số đếm tần suất** (từ trọng số nút gốc), KHÔNG phải độ dài mã Huffman. Firmware của thiết bị dùng các tần suất này để dựng lại đúng cây Huffman đó để giải mã. Cách làm này khác thường — hầu hết các cài đặt Huffman truyền độ dài mã hoặc mã canonical. Các ký hiệu được sắp theo giá trị (tăng dần) trong bản tuần tự hoá.

**Vì sao điều này quan trọng cho tương thích**: Nếu cây Huffman không khớp chính xác cây mà firmware kỳ vọng, việc giải nén cho ra rác. Hình dạng cây phụ thuộc vào thứ tự xử lý hoà trong hàng đợi ưu tiên, đó là lý do việc mô phỏng `PriorityQueue` của Java là thiết yếu.

### Giai đoạn 4: Đóng khung

Dữ liệu đã mã hoá cuối cùng (sau Huffman) được bọc vào các khung USB:

1. Thêm vào trước `FF FF FF FF` + tần số đã biến đổi (3 byte) + độ dài đã biến đổi (2 byte)
2. Chia thành các đoạn 62 byte
3. Với mỗi đoạn đủ 62 byte: thêm 1 byte checksum (tổng: 63 byte mỗi khung)
4. Đoạn cuối (nếu ngắn hơn 62 byte) được gửi nguyên trạng, không checksum

**Thuật toán checksum:**

```python
def checksum(frame_62_bytes):
    s = sum(frame_62_bytes)
    raw = (s & 0xF0) | ((s >> 8) & 0x0F)
    return mangle(raw)
```

**Phép biến đổi byte** (dùng cho tần số, độ dài và checksum):

```python
def mangle(byte):
    # Reverse bits, then invert
    reversed = 0
    for i in range(8):
        reversed = (reversed << 1) | (byte & 1)
        byte >>= 1
    return (~reversed) & 0xFF
```

Các khung được gửi cách nhau 2ms qua các lần ghi USB bulk. APK dùng một `Timer` chu kỳ 2ms để lên lịch ghi từng đoạn.

---

<a id="gotchas"></a>
## Những cái bẫy

Đây là những cái bẫy không hiển nhiên, tốn rất nhiều thời gian gỡ lỗi:

### 1. Tiền tỉ lệ ÷16

Phép mã hoá LEB128 chia mọi giá trị thời gian cho 16 trước khi mã hoá (với các giá trị nhỏ — xem ghi chú của fork ở Giai đoạn 2 về cơ chế hai chế độ). Đây không phải lỗi hay tối ưu — đó là cách firmware diễn giải dữ liệu đến. Phần cứng thiết bị bên trong vận hành theo tick 16µs, nên tiền tỉ lệ đổi micro giây thành tick của thiết bị. Thiếu nó sẽ cho ra IR chậm gấp 16 lần (và hoàn toàn không hoạt động). Thiết bị không báo lỗi — nó lặng lẽ nhận dữ liệu và không phát ra gì.

### 2. Thứ tự cặp trong từ điển

Hai cặp xung thường xuyên nhất được sắp theo tổng thời lượng (mark + space), không theo tần suất. Cặp ngắn hơn nhận chỉ số `0x00`, cặp dài hơn nhận `0x01`. Trong phần đầu, chúng được phát theo **thứ tự ngược**: pair1 trước, rồi pair0. Rất dễ làm ngược, và khi ngược, mọi `0` giải mã thành độ rộng xung sai này và mọi `1` thành độ rộng xung sai kia — cho ra tín hiệu IR đảo ngược, không nhận dạng được.

### 3. Xử lý hoà của PriorityQueue trong Java

Khi hai nút Huffman có trọng số bằng nhau, các phương thức `siftUp`/`siftDown` của `java.util.PriorityQueue` quyết định nút nào đi đâu. `heapq` của Python KHÔNG khớp hành vi này. Cây phải được dựng bằng một bản port trung thực của cài đặt Java, nếu không các mã Huffman tạo ra sẽ khác và thiết bị giải mã ra rác.

### 4. Thoát 0xFF trong LEB128

Byte `0xFF` được dùng làm dấu phân tách trong định dạng nén xung (`FF FF FF` đánh dấu cuối từ điển). Nếu mã hoá LEB128 tạo ra byte `0xFF`, nó phải được thay bằng `0xFE`. Đây là cơ chế tránh va chạm đơn giản.

### 5. Thứ tự byte của mã hoá tần số

Tần số sóng mang được mã hoá thành `freq + 0x7FFFF` và tách thành 3 byte, nhưng thứ tự byte **không** phải big-endian đơn giản. Thứ tự là `[bits 15:8]`, `[bits 23:16]`, `[bits 7:0]` — phần có trọng số trung bình đi trước. Mỗi byte sau đó được biến đổi.

### 6. ACK FA bắt buộc

Một số bản cài đặt bên thứ ba (gồm [iodn/android-ir-blaster](https://github.com/iodn/android-ir-blaster)) bỏ qua ACK `FA FA FA FA` sau phản hồi bắt tay. APK của Ocrustar luôn gửi nó. Bỏ ACK khiến thiết bị ở trạng thái vẫn nhận ghi USB không lỗi nhưng không bao giờ bắn đèn IR.

---

<a id="apk"></a>
## Mổ xẻ bản giải mã APK

Phần sau được trích ra từ việc giải mã `com.payne.okux.apk` (Ocrustar v6.2.9) bằng JADX 1.5.1.

### Kiến trúc ứng dụng

Ứng dụng Ocrustar hỗ trợ ba đường phát IR:

- **USB OTG** — Dongle USB ElkSmart (trọng tâm của tài liệu này). Quản lý bởi `com.esmart.ir.otg.UsbHostManager` và `com.esmart.ir.IROTG`.
- **BLE** — Các bộ phát IR Bluetooth Low Energy. Quản lý bởi `yc.bluetooth.androidble.ELKBLEManager`.
- **IR tích hợp** — Điện thoại có bộ phát IR phần cứng `ConsumerIrManager` (ví dụ Samsung, Xiaomi, Huawei đời cũ). Dùng API tích hợp của Android.

### Các file mã nguồn chính

| File sau giải mã | Mục đích |
|---|---|
| `com.esmart.ir.otg.UsbHostManager` | Vòng đời kết nối USB, I/O bulk, bắt tay xác thực, nhận dữ liệu học |
| `com.esmart.ir.IROTG` | API phát/học IR, mã hoá phát WAVZip+Huffman, biến đổi byte |
| `com.esmart.ir.otg.b` (WAVZip.kt) | Nén WAVZip — khử trùng lặp cặp + mã hoá độ dài biến thiên |
| `b.a` đến `b.f` (HufMZip.java) | Bộ dựng cây Huffman, bộ mã hoá, từ điển, bộ so sánh |
| `a.a` và `a.b` (inner của IROTG.kt) | Tác vụ Timer cho truyền USB theo đoạn |
| `com.payne.okux.view.home.HomeActivityKotlin` | Kiểm tra thiết bị USB (danh sách trắng VID/PID) |
| `com.payne.okux.view.newlearn.KeyLearningActivity` | Giao diện chế độ học + phát thử |
| `com.payne.okux.utils.ArrayUtils` | Chuyển đổi byte↔int array cho dữ liệu thời gian IR |
| `com.payne.okux.model.enu.Magic` | Hằng số byte ma thuật của giao thức BLE |

### Danh sách trắng VID/PID

Mọi dongle ElkSmart được hỗ trợ đều dùng **VID = `0x045C`**. Các PID sau nằm trong danh sách trắng ở `HomeActivityKotlin.getCheckInterface()`:

| PID (hex) | PID (dec) | Nhãn | Thẻ thiết bị | Ghi chú |
|---|---|---|---|---|
| `0x02AA` | 682 | "old" | `"old"` | Mục tiêu chính — D226 (Huffman) |
| `0x014A` | 330 | "old (229)" | `"old"` | Biến thể |
| `0x0134` | 308 | "5s" | `"308"` | |
| `0x0195` | 405 | "4s" | `"405"` | |
| `0x0184` | 388 | "foreign trade" | `"388"` | Mẫu xuất khẩu/quốc tế |
| `0x0130` | 304 | "304" | `"304"` | |
| `0x0189` | 393 | "393" | `"393"` | |
| `0x018F` | 399 | "399" | `"393"` | Dùng chung thẻ với 393 |
| `0x0131` | 305 | "305" | `"305"` | |
| `0x0132` | 306 | "306" | `"306"` | EKX5S-T của bản fork thuộc PID này |
| `0x0133` | 307 | "307" | `"307"` | |

VID `0x4348` / PID `0x55E0` bị **từ chối** tường minh (hiện toast: "PID {pid}, 非合适设备" — thiết bị không hợp lệ).

### Kiểm tra trước khi phát

Ứng dụng kiểm tra dữ liệu IR trước khi mã hoá:

- Mảng dữ liệu không được rỗng
- Độ dài dữ liệu phải chẵn (các cặp mark/space)
- Tổng thời lượng tín hiệu phải < 1.000.000µs (1 giây)
- Không cho phát đồng thời (`tempIndex` phải bằng 0)

Tần số sóng mang mặc định: `38000 Hz` cho USB OTG, `68000 Hz` cho IR tích hợp.

### Cấu hình USB Host Manager

USB host manager được khởi tạo với các tham số sau (từ `HomeActivityKotlin.initOTG()`):

```kotlin
UsbHostManager.Builder(applicationContext)
    .setIndentify("quandoo", "Android2AndroidAccessory1",
                   "showcasing android2android USB communication",
                   "0.1", "http://quandoo.de", "42")
    .setReadWriteRate(5)        // 190ms between read cycles
    .setNeedOrgReadData(true)
    .create()
```

Các định danh "quandoo" là tàn dư của một dự án demo/mẫu — chúng không phục vụ mục đích giao thức nào. Bộ đệm đọc: 16384 byte. Timeout truyền bulk: 100ms. Số lần thử lại quyền tối đa: 2.

---

<a id="cloud"></a>
## Cơ sở dữ liệu IR đám mây (Kookong SDK)

Ứng dụng Ocrustar dùng **Kookong (库控) SDK** làm thư viện mã IR đám mây. Kookong là nhà cung cấp cơ sở dữ liệu IR lớn của Trung Quốc với mã cho hàng nghìn hãng và mẫu thiết bị: TV, điều hoà, đầu thu, quạt và nhiều loại khác.

**Thông tin đăng nhập hardcode tìm thấy trong APK:**

| Thông tin | Giá trị | Nguồn |
|---|---|---|
| Kookong API Key | `E5B72D808C79E3FB129D6C4EF3B22482` | `App.KooKongKey` |
| Khoá mã hoá native | `Kf9j8Si15EKM9h4u` | `libkksdk.so` |

**Các máy chủ API:**

| Dịch vụ | URL | Mục đích |
|---|---|---|
| Kookong SDK | `https://sdk2.kookong.com` | Cơ sở dữ liệu mã IR (hãng, mẫu, remote) |
| ElkSmart API v4.1 | `https://api.elksmart.com/codeLibrary` | Tài khoản người dùng, remote DIY, cập nhật OTA |
| ElkSmart API v2 | `https://elkapi.elksmart.com/codeLibrary` | Quảng cáo, phím DIY, tải lên UIR |
| Bảng điều khiển cũ | `http://console.elksmart.com` | Backend cũ |
| Diễn đàn | `https://bbs.elksmart.com` | Cộng đồng người dùng |
| Chatbot hỗ trợ | `https://www.chatbase.co/chatbot-iframe/VXIZRX-y6vE2sSB6kxwx2` | Hỗ trợ AI |
| Email hỗ trợ | `Alice@ELKsmart.com` | Liên hệ trực tiếp |

### Các endpoint của Kookong API

Tất cả nằm dưới `https://sdk2.kookong.com`:

| Endpoint | Mục đích |
|---|---|
| `/m/brands` | Liệt kê hãng thiết bị theo loại |
| `/m/models` | Liệt kê mẫu remote cho một hãng |
| `/m/remotes` | Lấy bố cục remote |
| `/m/irs` | Lấy dữ liệu IR cho nhiều phím |
| `/m/ir` | Lấy dữ liệu IR cho một phím |
| `/m/irsinglekey` | Lấy mã IR một phím |
| `/m/decodeir` | Giải mã tín hiệu IR thô thành giao thức |
| `/m/rctestkey` | Lấy phím kiểm tra để khớp remote |
| `/m/samekeyremotes` | Tìm remote có phím khớp |
| `/m/filterrc` | Lọc remote |
| `/m/tvboxir` | Mã IR đầu thu |
| `/m/stb` | Cơ sở dữ liệu đầu thu |
| `/m/countrylist` | Quốc gia được hỗ trợ |
| `/m/programguide` | Lịch phát sóng TV |
| `/m/appver` | Kiểm tra phiên bản ứng dụng |

### Các endpoint backend ElkSmart

Nằm dưới `https://api.elksmart.com/codeLibrary`:

| Endpoint | Xác thực | Mục đích |
|---|---|---|
| `/Oauth/login` | Không | Đăng nhập điện thoại (mã SMS) |
| `/Oauth/emailLogin` | Không | Đăng nhập email |
| `/Oauth/register` | Không | Đăng ký email |
| `/Oauth/sendPhoneSms` | Không | Yêu cầu mã xác thực SMS |
| `/Oauth/sendEmailCode` | Không | Yêu cầu mã xác thực email |
| `/Oauth/getAllKeys` | Không | Lấy mọi định nghĩa phím DIY |
| `/Oauth/getAppPoster` | Không | Lấy banner quảng cáo |
| `/app/learn/get` | Token | Lấy remote đã học của người dùng |
| `/app/learn/batchUpdate` | Token | Cập nhật hàng loạt dữ liệu đã học |
| `/app/learn/uirUpload` | Không | Tải lên UIR (dữ liệu IR đã học) |
| `/app/learn/deleteUserDiy` | Token | Xoá remote DIY của người dùng |
| `/app/version/checkUpdate` | Không | Kiểm tra cập nhật ứng dụng |
| `/app/version/getAdData` | Không | Lấy dữ liệu quảng cáo |
| `/app/version/getModuleConfig` | Không | Lấy cấu hình module |

Các yêu cầu cần xác thực dùng bearer token từ `GlobalData.getInstance().getUserInfo().token`.

### Định dạng dữ liệu IR trên đám mây

Định dạng tải lên UIR (User IR) dùng bởi `UirUploadParam`:

```json
{
  "frequency": 38000,
  "irkeys": [
    {
      "keyId": 123,
      "keyName": "power",
      "irData": [9000, 4500, 560, 560, ...]
    }
  ]
}
```

Dữ liệu IR được lưu thành mảng các giá trị thời gian tính bằng micro giây — cùng định dạng dùng bởi `--send-raw`.

### Mã hoá của Kookong SDK

SDK mã hoá dữ liệu API bằng một hàm JNI tuỳ biến trong `libkksdk.so`. Hàm native `enc2` dùng khoá 16 byte `Kf9j8Si15EKM9h4u`, nhưng thuật toán mã hoá là tuỳ biến (không phải AES chuẩn). Muốn phá được sẽ cần giải mã thư viện native ARM64 bằng Ghidra hoặc IDA Pro.

---

<a id="ble"></a>
## Giao thức BLE

Ứng dụng Ocrustar cũng hỗ trợ các bộ phát IR Bluetooth Low Energy dùng một phiên bản đơn giản hoá của giao thức. Đường BLE dùng các mã lệnh khác:

| Lệnh | Byte | Mục đích |
|---|---|---|
| Học qua BLE | `EC EC EC EC` | Vào chế độ học qua BLE |
| Dừng học qua BLE | `ED ED ED ED` | Dừng chế độ học qua BLE |

Mã hoá dữ liệu BLE dùng WAVZip đơn giản hoá, không nén Huffman. Giá trị mark được cộng lệch +2056 rồi chia cho 16. Giá trị space được chia cho 16. Byte `0xFF` thành `0xFE` đối với mark; `0x7F` thành `0x7E` đối với space.

**Hằng số ma thuật BLE** (từ enum `Magic`):

| Enum | Hex | Mục đích |
|---|---|---|
| `IR_SINGLE_HEADER` | `0xFF` | Phần đầu IR một phím |
| `IR_SINGLE_DATA` | `0xF0` | Dữ liệu IR một phím |
| `AIR_COND_WHOLE_HEADER` | `0xEF` | Phần đầu khung trọn điều hoà |
| `TV_WHOLE_HEADER` | `0xDF` | Phần đầu khung trọn TV |
| `IPTV_WHOLE_HEADER` | `0xCF` | Phần đầu khung trọn IPTV |
| `TEMP_HUMIDITY_CMD` | `0xAA` | Cảm biến nhiệt độ/độ ẩm |
| `DIY_LEARN` | `0x73` | Chế độ học DIY |
| `VERSION` | `0x76` | Truy vấn phiên bản firmware |

---

<a id="bugs"></a>
## Ba lỗi tốn 15 phiên bản mới sửa xong

Script đã qua 15 vòng lặp trước khi cả học và phát đều chạy đúng. Mọi phiên bản từ v10 trở đi đều bắt tay thành công và thiết bị ACK mọi lần truyền USB — nhưng đèn IR không bao giờ bắn. Firmware lặng lẽ từ chối dữ liệu.

### Lỗi 1 — Lỗi tỉ lệ LEB128 ("Hiệu ứng loa rè")

**Chuyện gì xảy ra:** Các giá trị thời gian IR như `4816` micro giây bị mã hoá thẳng vào định dạng LEB128.

**Vì sao hỏng:** Firmware của vi điều khiển tự động nhân mọi giá trị nhận được với 16 khi dựng lại dữ liệu thời gian. Thế là nó nhận `4816`, nhân 16, được `77.056µs` — một xung dài không tưởng làm tràn bộ định thời PWM. Firmware thấy tràn, coi tín hiệu là không hợp lệ và lặng lẽ huỷ bỏ.

**Cách sửa:** Chia mọi giá trị cho 16 (có làm tròn) trước khi mã hoá: `sv = int(v / 16.0 + 0.5)` — áp dụng cho chế độ giá trị nhỏ; với giá trị lớn, driver hiện tại mã hoá thô theo cơ chế hai chế độ ở Giai đoạn 2.

### Lỗi 2 — Không khớp PriorityQueue của Java ("Sai giọng")

**Chuyện gì xảy ra:** Nén Huffman dựng một cây nhị phân từ tần suất byte. Khi hai byte có tần suất bằng nhau, cấu trúc cây phụ thuộc byte nào đi trái, byte nào đi phải. `heapq` của Python và `PriorityQueue` của Java xử lý các mối hoà này khác nhau.

**Vì sao hỏng:** Ứng dụng Ocrustar viết bằng Java. Cây Huffman của nó được dựng bằng `java.util.PriorityQueue`, vốn dùng thuật toán sift-up/sift-down đặc thù. `heapq` của Python dùng thuật toán khác. Cả hai đều cho cây Huffman hợp lệ, nhưng firmware kỳ vọng giải mã bằng cây hình dạng của Java.

**Cách sửa:** Một lớp `JavaPriorityQueue` tuỳ biến sao chép hoàn hảo phần ruột của `PriorityQueue` trong Java — cùng hành vi sift-up, sift-down và xử lý hoà.

### Lỗi 3 — Hoán đổi từ điển WAVZip ("Mẫu đảo ngược")

**Chuyện gì xảy ra:** Nén WAVZip tìm hai cặp mark/space phổ biến nhất và gán cho chúng mã viết tắt. Các phiên bản đầu sắp theo tần suất (phổ biến nhất = `0`).

**Vì sao hỏng:** Firmware kỳ vọng `0` luôn là cặp *ngắn hơn* (theo tổng thời lượng) và `1` là cặp *dài hơn*. Nếu cặp dài hơn lại xuất hiện nhiều hơn, việc gán bị hoán đổi — tạo ra tín hiệu IR đảo ngược, không nhận dạng được.

**Cách sửa:** Sau khi tìm 2 cặp thường xuyên nhất, sắp xếp chúng nghiêm ngặt theo tổng thời lượng: `top2.sort(key=lambda x: x[0] + x[1])`

---

<a id="working-code"></a>
## Mã nguồn chạy được

Công cụ trong kho này là một script Python độc lập, không phụ thuộc gì ngoài `pyusb`:

```bash
# Install
pip install pyusb libusb-package

# Windows: install WinUSB driver via Zadig first (https://zadig.akeo.ie/)

# Test device connection (handshake only)
python ocrustar.py

# Learn a signal from a physical remote
python ocrustar.py --learn

# Transmit a learned signal
python ocrustar.py --send-raw "9000,4500,560,560,560,1690,..." --freq 38000

# Send NEC test pattern
python ocrustar.py --send-test

# Force D552 encoding (for older hardware revisions)
python ocrustar.py --send-raw "..." --force-d552
```

Xem [`ocrustar.py`](ocrustar.py) để thấy cài đặt đầy đủ và [`docs/PROTOCOL.md`](docs/PROTOCOL.md) để tra cứu giao thức ở mức byte.

### Cài đặt trên Windows (Zadig)

1. Cắm bộ phát IR vào
2. Tải và chạy [Zadig](https://zadig.akeo.ie/)
3. Options → List All Devices → Chọn **SMART** (với EKX5S-T: chọn thiết bị `Smart IR Blaster` có VID 045C)
4. Đặt driver đích là **WinUSB** → Bấm **Replace Driver**
5. Kiểm tra trong Device Manager: thiết bị phải xuất hiện dưới mục Universal Serial Bus devices mà không có tam giác vàng

<p align="center">
  <img src="images/zadig_windows.png" alt="Zadig WinUSB driver setup for SMART device" width="500">
  <br>
  <em>Zadig — chọn thiết bị SMART và thay driver bằng WinUSB</em>
</p>

---

<a id="debugging"></a>
## Gỡ lỗi & khắc phục sự cố

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| "Device not found" | Sai driver hoặc chưa cắm | Cài WinUSB qua Zadig |
| Timeout khi bắt tay | Thiết bị kẹt trạng thái | Rút/cắm lại dongle (chu kỳ nguồn USB) |
| Bắt tay OK nhưng không có IR ra | Lỗi mã hoá | Dùng mã của kho này (cả ba lỗi đã sửa) |
| IR bắn nhưng thiết bị không phản ứng | Sai tần số hoặc dữ liệu học bị nhiễu | Học lại tín hiệu, để remote gần hơn |
| Bắt tay chập chờn | Thiếu ACK FA | Mã này gửi ACK đúng cách |
| `FF FF FF FF` (hoặc `FA FA FA FA …`) sau khi phát | Thành công | Đó là thiết bị xác nhận đã thực thi lệnh — EKX5S-T (PID `0x0132`) dùng dạng `FA` |

### Kiểm chứng IR phát ra

Camera điện thoại nhìn thấy ánh sáng hồng ngoại gần. Mở ứng dụng camera, chĩa vào đèn IR trên dongle và gửi một tín hiệu. Bạn sẽ thấy đèn chớp sáng mờ màu tím/trắng.

<p align="center">
  <img src="images/ir_led_flash.jpeg" alt="IR LED flash visible through phone camera" width="400">
  <br>
  <em>Đèn IR đang bắn — ánh tím vô hình với mắt thường nhưng hiện trên camera điện thoại</em>
</p>

---

<a id="quick-reference"></a>
## Tra cứu nhanh giao thức

| Lệnh | Byte | Hướng |
|---|---|---|
| Khởi tạo bắt tay | `FC FC FC FC` | Host → Device |
| Đáp bắt tay | `FC FC FC FC XX YY` | Device → Host |
| ACK bắt tay | `FA FA FA FA` | Host → Device |
| Phát IR | `FF FF FF FF [freq×3] [len×2] [payload]` | Host → Device |
| ACK phát IR | `FF FF FF FF` (EKX5S-T: `FA FA FA FA 22 01`) | Device → Host |
| Bắt đầu học | `FE FE FE FE` | Host → Device |
| Dữ liệu học | `FE FE FE FE [len×2] [raw]` | Device → Host |
| Dừng học | `FD FD FD FD` | Host → Device |
| Lấy số sê-ri | `FB FB FB FB` | Host → Device |

---

<a id="related-work"></a>
## Công trình liên quan

- **[deadboy18/Tiqiaa-USB-IR-Windows](https://github.com/deadboy18/Tiqiaa-USB-IR-Windows)** — Dự án đồng hành của tác giả: driver Python mã nguồn mở cho bộ phát IR USB Tiqiaa (dùng ứng dụng ZaZa Remote). Cùng họ giao thức (biến thể D552), khác thiết bị. Nếu bạn có thiết bị Tiqiaa thay vì Ocrustar, hãy dùng kho đó.

- **XenRE** — [Giải mã ngược bộ thu phát IR USB Tiqiaa TView](https://habr.com/ru/articles/494800/) (Habr, 2020) + [GitLab](https://gitlab.com/XenRE/tiqiaa-usb-ir). Công trình nền tảng về họ thiết bị này. Bao quát giao thức biến thể D552 rất chi tiết với bản bắt Wireshark và phân tích mã native. Phần phân tích D226 của dự án này xây trên cùng họ giao thức nhưng ghi lại thêm tầng nén Huffman và ba lỗi mã hoá mà D226 mang vào.

- **Pawit Pornkitprasan** — [Tiqiaa USB IR Python](https://gitlab.com/pawitp/tiqiaa-usb-ir-py) + [bài viết Medium](https://pawitp.medium.com/analyzing-remote-control-code-with-tiqiaa-zazaremote-adaptor-2ca17bed89fe). Cài đặt Python cho biến thể Tiqiaa.

- **todormanev/cclairmont** — [tiqiaa_lirc](https://github.com/todormanev/tiqiaa_lirc). Driver LIRC userspace để tích hợp Linux.

- **iodn/android-ir-blaster** — [Ứng dụng Android mã nguồn mở](https://github.com/iodn/android-ir-blaster) của NeroTeam Security Labs với hỗ trợ ElkSmart một phần (Dart/Flutter + Kotlin). Hỗ trợ PID `0x0131`; PID `0x02AA` nhận diện được nhưng phát thất bại (đúng ba lỗi được ghi ở đây).

### Khác biệt giao thức tìm thấy (iodn so với APK Ocrustar)

Trong quá trình phát triển, chúng tôi đối chiếu bản cài đặt iodn/android-ir-blaster với mã nguồn APK Ocrustar và tìm thấy các khác biệt sau:

| Khía cạnh | APK Ocrustar | Bản cài iodn |
|---|---|---|
| ACK xác thực | Gửi `FA FA FA FA` sau khi định danh | KHÔNG gửi ACK |
| Byte đệm Huffman | Ghi số đệm (8 − phần dư) | Ghi phần dư (độ dài % 8) |
| Sắp xếp cặp | Sắp 2 cặp đầu theo tổng thời lượng | Không sắp theo thời lượng, chỉ theo tần suất |
| Luồng đọc nền | Luồng đọc liên tục chạy nền | Không có luồng đọc nền |

---

<a id="versions"></a>
## Lịch sử phiên bản

| Phiên bản | Thay đổi | Kết quả |
|---|---|---|
| v1–v9 | Sai VID (`0x10C4` Silicon Labs), đoán giao thức | Không thấy thiết bị |
| v10 | VID đúng từ giải mã APK, giao thức đầy đủ | Bắt tay được, phát im lặng |
| v11 | Sửa từ điển Huffman (tần suất, không phải độ dài mã) | Vẫn im lặng |
| v12 | Port bản cài iodn, bỏ ACK FA | Vẫn im lặng, bắt tay chập chờn |
| v13 | Khôi phục ACK FA, kiểm thử chế độ học | Học được, phát vẫn im lặng |
| v14 | Sửa byte đệm Huffman | Vẫn im lặng |
| v15 | Tỉ lệ LEB128 ÷16 + mô phỏng PQ của Java + sắp cặp WAVZip theo thời lượng | **Cả học và phát đều chạy** |

---

<a id="repo-structure"></a>
## Cấu trúc kho mã

```
Ocrustar-USB-IR/
├── README.md                  ← Tiếng Việt (bản tiếng Anh: README.en.md;
│                                còn có README.ja.md, README.zh.md, README.ko.md)
├── ocrustar.py                ← Driver Python độc lập
├── web_remote.py              ← Web remote (một file ở nhánh main; file vào ở nhánh mvc-split)
├── docs/
│   ├── PROTOCOL.md            ← Tra cứu giao thức mức byte
│   └── APK_ANALYSIS.md        ← Ghi chép giải mã APK đầy đủ
├── images/                    ← Ảnh và sơ đồ
├── LICENSE                    ← MIT
└── requirements.txt
```

Ở nhánh `mvc-split`, web remote được tách thành `ir_model.py`, `ir_views.py`, `ir_handlers.py`, `ir_gui.py`, `style.css`, `app.js` và `sakuga.js`, và `.github/workflows/build-windows.yml` đảm nhiệm việc build EXE Windows.

---

<a id="fork-additions"></a>
## Những bổ sung của fork: Web Remote & ứng dụng Windows

Toàn bộ phần trên là bài viết giải mã ngược và driver gốc. Bản fork này bổ sung hai thứ trên nền driver đó: một **web remote** biến chiếc PC cắm dongle thành một trung tâm phát IR điều khiển bằng điện thoại, và một **ứng dụng desktop Windows** đóng gói tất cả vào một file EXE duy nhất.

<a id="web-remote"></a>
### Web Remote

`web_remote.py` là một máy chủ web nhỏ chỉ viết bằng thư viện chuẩn của Python (chỉ phần gọi driver mới cần `pyusb`). Nó lắng nghe trong mạng LAN và phục vụ một giao diện web cho điện thoại:

```bash
python web_remote.py            # cửa sổ điều khiển desktop (GUI) + máy chủ web
python web_remote.py --no-gui   # chỉ máy chủ console
python web_remote.py --set-password   # đặt mật khẩu đăng nhập web (CLI)
python web_remote.py --clear-password # xoá mật khẩu
```

**Tính năng**

- **Nhiều remote có tên**, mỗi remote có danh sách nút theo thứ tự. Nút được *học* từ remote thật (điện thoại ra lệnh cho PC vào chế độ học, bạn chĩa remote vào và bấm) và lưu dưới dạng thời gian thô.
- **Chạm để phát**, với phản hồi trung thực: một lần phát chỉ báo thành công khi dongle xác nhận (ACK phát `FF FF FF FF` / `FA FA FA FA` — xem ghi chú của fork ở mục [Phát tín hiệu IR](#protocol)).
- **Nhóm Nhà thông minh** — tạo các "nhà" và gán remote vào. Một remote tại một thời điểm chỉ thuộc tối đa một nhà.
- **Macro** — chuỗi bước có tên (phát bất kỳ nút nào của bất kỳ remote nào, hoặc chờ 0,5–600 giây), chạy theo thứ tự, dừng ở bước lỗi đầu tiên.
- **Đặt lịch** — phát một nút hoặc cả macro vào giờ hẹn: một lần (có chọn ngày tường minh; ngày giờ quá khứ bị từ chối), hằng ngày, hoặc các thứ tuỳ chọn trong tuần. Lịch chỉ chạy khi máy chủ đang chạy.
- **Trạng thái USB trực tiếp** — giao diện kiểm tra sự hiện diện của dongle mỗi 3 giây (VID `045C`, các PID đã biết) và hiện huy hiệu đã kết nối / chưa kết nối.
- **Giao diện sáng / tối**, bố cục đáp ứng (responsive), và **PWA** cài được (Thêm vào Màn hình chính trên iPhone/Android) với icon tự sinh.
- **Hiệu ứng khi phát** — một lần phát thành công làm bùng sáng tại nút vừa bấm, vẽ bởi [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx) (đóng gói kèm dưới tên `sakuga.js`, giấy phép MIT).
- **Cổng cấu hình được** (mặc định `8765`) — cổng ứng viên được kiểm tra chiếm dụng (test-bind) trước khi lưu, và máy chủ từ chối khởi động nếu cổng đã lưu bị chiếm, thay vì hỏng lặng lẽ.

**Dữ liệu** nằm trong một file `remotes.json` duy nhất cạnh script (hoặc cạnh EXE): remote, nhà, macro, lịch và cài đặt. Việc ghi là nguyên tử (file tạm + thay thế) dưới khoá, và file được kiểm tra cấu trúc khi nạp — file hỏng được sao lưu thành `remotes.json.bad` thay vì làm sập máy chủ.

**Bố cục mã** — ở nhánh `main`, web remote là một file duy nhất như bản gốc. Nhánh `mvc-split` tách nó theo vai trò:

| File | Vai trò |
|---|---|
| `web_remote.py` | Điểm vào (điều phối GUI / console / CLI) |
| `ir_model.py` | Dữ liệu, kiểm tra hợp lệ, gọi driver, macro, bộ đặt lịch, bảo mật |
| `ir_views.py` | Trang HTML, manifest, service worker, icon |
| `ir_handlers.py` | Bộ xử lý HTTP và các endpoint API |
| `ir_gui.py` | Cửa sổ điều khiển desktop (tkinter) |
| `style.css` / `app.js` | Kiểu dáng và logic của giao diện web |
| `sakuga.js` | Lõi Sakuga VFX (bên thứ ba, MIT) |

<a id="windows-app"></a>
### Ứng dụng Windows (EXE)

Nhánh `mvc-split` build một ứng dụng Windows dạng một file duy nhất, `IRWebRemote.exe` (~14 MB), bằng GitHub Actions (`.github/workflows/build-windows.yml`, PyInstaller). Tải nó ở trang **Releases** của kho (tag `exe-thu-nghiem`), để vào bất kỳ thư mục ghi được nào, và bấm đúp.

Cửa sổ điều khiển hiện trạng thái USB trực tiếp, nút **kiểm tra driver/libusb** (kiểm tra từng bước bằng chính Python hệ thống: Python → pyusb → backend libusb → dongle), các nút bật/tắt máy chủ, nút "mở giao diện web", hộp thoại đặt/đổi mật khẩu, và **công tắc ngôn ngữ VI / EN**. Dữ liệu (`remotes.json`) được đọc từ — và ghi vào — chính thư mục chứa EXE, nên hãy để `remotes.json` hiện có của bạn cạnh nó để giữ các nút đã học, cổng và mật khẩu.

Hai chi tiết đóng gói đáng biết:

- **PC vẫn cần Python** (kèm `pyusb` + `libusb-package`) — theo thiết kế, driver luôn chạy trên Python hệ thống; EXE đóng vai trò bảng điều khiển và máy chủ web.
- **Driver đóng gói được chép ra ngoài trước khi dùng.** EXE chứa `ocrustar.py`, nhưng nó *không* được chạy từ trong thư mục giải nén tạm của PyInstaller (`_MEIPASS`). Thư mục đó còn chứa các module mở rộng Python 3.12 của chính bản đóng gói (ví dụ `_ctypes.pyd`); Python hệ thống (3.15 trên máy kiểm thử) đặt thư mục chứa script lên đầu `sys.path`, nạp nhầm `_ctypes` bản 3.12 và chết với lỗi `ImportError: Module use of python312.dll conflicts with this version of Python.` Thay vào đó, khi khởi động EXE chép driver vào thư mục `.ir_driver` cạnh EXE và chạy bản chép đó. EXE không có chữ ký số, nên Windows SmartScreen sẽ cảnh báo ở lần chạy đầu ("More info" → "Run anyway").

<a id="security"></a>
### Lưu ý bảo mật

Web remote lắng nghe trong mạng LAN của bạn. Trước khi phơi nó ra xa hơn:

- **Hãy đặt mật khẩu đăng nhập** (trong GUI, Cài đặt → Nâng cao ở giao diện web, hoặc CLI ở trên). Mật khẩu chỉ lưu dưới dạng băm PBKDF2; phiên đăng nhập là cookie ký HMAC và bị vô hiệu khi đổi mật khẩu, và đăng nhập sai nhiều lần sẽ khoá IP nguồn trong 5 phút. Token truy cập tuỳ chọn cũng được hỗ trợ.
- **Đừng mở cổng (port-forward) web remote ra internet** nếu tránh được — kể cả có mật khẩu, nó vẫn là HTTP thuần. Hãy dùng Tailscale hoặc WireGuard để truy cập từ bên ngoài thay thế.
- Không có mật khẩu/token, bất kỳ ai trong mạng cũng có thể phát các lệnh IR đã học của bạn hoặc sửa/xoá remote. Nhưng họ không thể có được shell: máy chủ chỉ chạy driver với danh sách đối số cố định.

<a id="driver-changes"></a>
### Driver đã thay đổi những gì

Những thay đổi nhỏ, có chủ đích, trên nền `ocrustar.py` gốc:

- **ACK của lệnh phát:** EKX5S-T (PID `0x0132`) đáp một lần phát thành công bằng `FA FA FA FA 22 01`, không phải `FF FF FF FF`. `transmit()` chấp nhận cả hai dạng, kiểm tra từng lần ghi khung, trả về `True`/`False`, và CLI thoát với mã `2` khi một lần phát không được xác nhận.
- **Tài liệu LEB128 đã hiệu chỉnh** theo cơ chế hai chế độ mà mã thực tế cài đặt (xem ghi chú của fork ở [Giai đoạn 2](#encoding)).
- **Đã kiểm thử thêm:** EKX5S-T (USB-C, VID `0x045C` / PID `0x0132`, "Smart IR Blaster" của ELKSMART) — bắt tay, học và phát đều chạy mà không cần sửa mã.

---

<a id="license"></a>
## Giấy phép

MIT — xem [LICENSE](LICENSE).

Các bổ sung của fork (web remote, ứng dụng GUI Windows và các thay đổi driver mô tả ở trên) © anhtaidesu và cũng phát hành theo giấy phép MIT. Giao diện web đóng gói kèm [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx) (`sakuga.js`) — © 2026 Justin Finkelman, giấy phép MIT.

Dự án này là một nỗ lực giải mã ngược độc lập vì mục đích tương tác (interoperability). Nó không liên kết với Ocrustar, ElkSmart, Kookong, Tiqiaa hay bất kỳ nhà sản xuất thiết bị nào.
