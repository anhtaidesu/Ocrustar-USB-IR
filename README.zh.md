# Ocrustar USB 红外发射器逆向工程

**Ocrustar Smart IR Blaster（VID `045C` / PID `02AA`）的完整协议分析与开源驱动**

<p align="center">
  <img src="images/device_photo.png" alt="Ocrustar USB IR Blaster" width="400">
  <br>
  <em>Ocrustar USB 红外发射器——一个 6 美元的小设备，却说着出人意料地复杂的协议</em>
</p>

> **Fork 注记：** 本仓库是 [anhtaidesu](https://github.com/anhtaidesu) 的 fork。下面的逆向工程说明和驱动由 **deadboy18** 编写，除标有 **"Fork 注记"** 的少量更正外保持原样。本 fork 新增：**Web 遥控**（用手机控制该 dongle）、**Windows 桌面应用（EXE）**，以及对 **EKX5S-T（PID `0132`）** 变体的测试/支持——见 [Fork 新增内容](#fork-additions)。
>
> **语言：** [Tiếng Việt](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **中文** · [한국어](README.ko.md)

---

## 目录

- [背景](#background)
- [硬件](#hardware)
- [逆向工程方法](#reverse-engineering)
- [协议规范](#protocol)
- [编码流水线](#encoding)
- [那些坑](#gotchas)
- [APK 反编译深挖](#apk)
- [云端红外数据库（Kookong SDK）](#cloud)
- [BLE 协议](#ble)
- [耗费 15 个版本才修好的三个 Bug](#bugs)
- [可运行的代码](#working-code)
- [调试与故障排除](#debugging)
- [协议速查](#quick-reference)
- [相关工作](#related-work)
- [版本历史](#versions)
- [仓库结构](#repo-structure)
- [Fork 新增内容：Web 遥控与 Windows 应用](#fork-additions)
  - [Web 遥控](#web-remote)
  - [Windows 应用（EXE）](#windows-app)
  - [安全说明](#security)
  - [驱动的变更](#driver-changes)
- [许可证](#license)

---

<a id="background"></a>
## 背景

官方应用名为 **Ocrustar**（[Google Play](https://play.google.com/store/apps/details?id=com.payne.okux&hl=en) · [App Store](https://apps.apple.com/my/app/ocrustar/id1544017376) · [APKPure](https://apkpure.com/ocrustar-remote-control/com.payne.okux)），包名 `com.payne.okux`，基于 ElkSmart IR SDK（`com.esmart.ir`）构建。

这类设备是同一设计的换牌变体，以许多名字出现：ElkSmart、ZaZa Remote、Tiqiaa TView、ROCK IR 等等。它们共用同一芯片组和协议家族，但具体的编码细节因硬件修订版本而异。本文分析的设备在握手时自报为 **D226**，并使用一条特别有意思的编码流水线，其中包括霍夫曼压缩——比旧款 D552 变体复杂得多。

尽管这类设备销量很大，但其 USB 协议**没有任何官方文档**。要在厂商的 Android 应用之外控制这台设备，唯一的办法就是从零逆向出协议。这正是本项目所记录的工作。

### 为什么要做这件事？

- **智能家居自动化**：从 Raspberry Pi、服务器或脚本发送红外命令
- **不依赖手机**：从任何一台电脑控制电视/空调/回音壁
- **批量操作**：为复杂的红外宏编写脚本（例如"午夜关闭所有设备"）
- **留存**：Ocrustar 应用明天就可能从 Play Store 消失——而且它依赖的中国云服务器也未必能永远存在

---

<a id="hardware"></a>
## 硬件

| 属性 | 值 |
|---|---|
| USB VID | `0x045C`（Renesas/NEC——被该设备借用） |
| USB PID | `0x02AA` |
| USB 类别 | 厂商专用（0xFF） |
| 端点 | 1× Bulk IN（`0x81`）、1× Bulk OUT（`0x01`） |
| 最大包长 | 64 字节 |
| 载波频率 | 可配置，通常为 38 kHz |
| 外形 | 约 15 × 10 × 5 mm 的 USB-A 插头 |
| 芯片组 | 无标记 SoC，基于 ARM |
| Windows 设备名 | `SMART`（Manufacturer：`SMTCTL`） |

该设备呈现为带厂商专用 bulk 端点的标准 USB 设备。没有 HID 接口，没有标准的红外类别——一切都是专有协议。

```
InstanceId   : USB\VID_045C&PID_02AA\5&33432EA&0&6
FriendlyName : SMART
Manufacturer : SMTCTL
Status       : OK
```

**本 fork 还测试了：** **EKX5S-T**（USB-C 版本）——VID `0x045C` / PID `0x0132`，Windows 设备名 `Smart IR Blaster`（Manufacturer：`ELKSMART`）。同属一个协议家族；见 [红外发送](#protocol) 下关于发送 ACK 的 fork 注记。

---

<a id="reverse-engineering"></a>
## 逆向工程方法

逆向工程采用分层策略，由外向内推进。

### 步骤 1：USB 描述符分析

第一步只是把设备插上，用 `lsusb -v`（Linux）和 USBDeview（Windows）读取它的 USB 描述符。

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

关键观察：使用 bulk 端点（而非中断/HID）、最大包长 64 字节，以及 VID `045C`（它实际上注册在 Renesas/NEC 名下——该设备借用了他们的 VID）。PID `02AA` 在后面的握手环节变得重要——固件实际上会把自己的 PID 回显为身份令牌。

### 步骤 2：APK 反编译

使用 **JADX 1.5.1** 对 Ocrustar Android 应用（`com.payne.okux` v6.2.9）进行了反编译。该应用是 ElkSmart IR SDK（`com.esmart.ir`）之上的 Java/Kotlin 封装。主要发现：

**Java 层**——`UsbHostManager` 类管理 USB 通信。代码使用 `CommunicationRunnable` 实现鉴权状态机，协议的每个阶段都有清晰的标记。代码中留下的调试日志语句非常有帮助，在抓到任何流量之前就确认了命令结构和参数顺序。

**IROTG 类**——核心红外编码逻辑位于 `com.esmart.ir.IROTG`，它处理 WAVZip+霍夫曼发送流水线以及 `~reverseBits(value)` 字节搅乱（mangling）。反编译出的 `a(byte)` 方法是理解搅乱函数的"罗塞塔石碑"。

**WAVZip 编码器**——位于 `com.esmart.ir.otg.b`，这个 Kotlin 文件实现了脉冲对字典压缩。比较器类 `com.esmart.ir.otg.c` 揭示了关键的排序行为：脉冲对按总时长排序，而不只是按频率。

**霍夫曼编码器**——分布在 HufMZip 包的 `b.a` 到 `b.f` 中。树构建器中使用 `PriorityQueue<e>` 是关键发现，它解释了为什么 Python 的 `heapq` 会生成错误的树。

### 步骤 3：原生库分析

将 `libelksmart.so` / `libkksdk.so`（ARM，32 位）库载入 **Ghidra** 做静态分析。识别出的关键函数：

1. **脉冲压缩**——一个接收原始红外时序数组的函数，通过提取两个最常见的脉冲对作为字典项来压缩
2. **LEB128 编码器**——变长整数编码，但有一个关键转折：所有值在编码前先除以 16（一个任何地方都没有文档记录的预缩放步骤）
3. **霍夫曼编码器**——一个使用优先队列的完整霍夫曼树构建器，作用于压缩后的脉冲流
4. **字节搅乱**——每个协议字节在发送前都先做位反转再取反
5. **校验和**——对每个 62 字节帧应用的特定校验和算法

Kookong SDK 原生库（`libkksdk.so`）中还包含用于 API 载荷加密的 16 字节加密密钥 `Kf9j8Si15EKM9h4u`，不过加密算法本身是自定义的（不是标准 AES）。

### 步骤 4：流量抓取与关联

在通过静态分析部分理解协议之后，使用 **Wireshark** 配合 USBPcap 插件（Windows）和 `usbmon`（Linux）抓取 USB 流量。通过应用发送已知的红外信号（比特模式可预测的 NEC 协议命令），并将得到的 USB 数据包与预期的编码输出关联起来。

这一步确认了每个编码阶段，并揭示了确切的帧格式，包括频率编码和载荷长度字段。

**在 Windows 上设置 USBPcap：**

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
## 协议规范

### USB 传输层

所有通信都使用端点 `0x01`（OUT，主机→设备）和 `0x81`（IN，设备→主机）上的 bulk 传输。最大传输大小为 64 字节。

大载荷被分片为 63 字节的帧：62 字节数据 + 1 字节校验和。最后一个分片可以更短，且省略校验和。

### 握手流程

每个会话都以三步握手开始：

```
Host  →  Device:   FC FC FC FC          (4 bytes: "hello")
Device →  Host:    FC FC FC FC XX YY    (6 bytes: "hello + device type")
Host  →  Device:   FA FA FA FA          (4 bytes: "acknowledged")
```

设备响应中的 `XX YY` 字节标识硬件变体：

| XX | YY | 设备类型 | 编码 |
|---|---|---|---|
| `0x02` | `0xAA` | D226 / D571 | 脉冲压缩 + 霍夫曼 |
| `0x70` | `0x01` | D552 | 仅脉冲压缩 |

D226 是较新的、更常见的变体。D552 是较旧的修订版本，跳过了霍夫曼阶段。

**重要**：握手必须在约 1 秒内完成。如果设备在 200ms 内没有响应 `FC FC FC FC`，最多重试 3 次。第一次尝试前先刷新一次 USB 端点，可防止陈旧数据干扰握手。

`FA FA FA FA` 确认是**强制的**。跳过它（如某些第三方实现所做的）会使设备处于未就绪状态：它会接受发送命令，但并不执行。

### 设备识别

握手响应字节 `XX YY` 对应于 USB PID（`02 AA` → `0x02AA`）。这不是巧合——固件把自己的 PID 回显为身份令牌。

如果响应的前 4 个字节是 `FA FA FA FA` 而不是 `FC FC FC FC`，那么第 4–5 字节包含的是固件版本数据，而不是设备类型。

### 红外发送

握手之后，红外信号以带固定头部的编码载荷发送：

```
FF FF FF FF [freq_hi] [freq_mid] [freq_lo] [len_hi] [len_lo] [payload...]
```

- **`FF FF FF FF`**——前导码（4 字节）
- **频率**——3 字节，经搅乱，编码为 `(carrier_hz + 0x7FFFF)`，按 `[bits 15:8] [bits 23:16] [bits 7:0]` 拆分到各字节
- **载荷长度**——2 字节，经搅乱，大端序
- **载荷**——编码后的红外信号（见 [编码流水线](#encoding)）

头部中的每个字节（频率和长度字段）都要**搅乱**：先位反转，再按位取反。

设备成功时以 `FF FF FF FF` 响应（回显前导码作为 ACK）。

**Fork 注记：** EKX5S-T（PID `0x0132`）在成功发送后则回复 `FA FA FA FA 22 01`。本 fork 中的驱动接受 `FF FF FF FF` 或 `FA FA FA FA` **任意一种**作为发送 ACK。

### 红外学习

学习模式从实体遥控器捕获红外信号：

```
Host  →  Device:   FE FE FE FE          ("start learning")
Device →  Host:    FE FE FE FE [len_hi] [len_lo] [raw_data...]
Host  →  Device:   FD FD FD FD          ("stop learning")
```

设备在检测到红外信号时响应。`len` 字段指示后续原始数据的总字节数。数据可能分多次 USB 传输到达——累积直到收集满 `len` 字节。

原始数据按以下方式解码：

1. 对每个字节 `b`（其中 `b < 0xFF`）：时序值 = `b × 16 + carry`
2. 对每个字节 `b == 0xFF`：累积 `carry += 0xFF0`（4080µs 溢出标记）

这样得到一个以微秒为单位的时序值数组（mark/space 交替）。进位机制使得大于 4064µs（254 × 16）的值也能编码。

### 序列号查询

可用以下方式获取设备序列号：

```
Host  →  Device:   FB FB FB FB
Device →  Host:    FB FB FB FB [serial_data...]
```

如果响应恰好是 15 字节，序列号的解码方式为：6 个 ASCII 字符（字节 4–9），接着 3 个整数值（字节 10–12）、1 个 ASCII 字符（字节 13）和 1 个整数（字节 14），拼接成一个字符串。

---

<a id="encoding"></a>
## 编码流水线

这是协议的核心，也是逆向工程投入精力最多的地方。该流水线把原始红外时序值数组（以微秒为单位）变换成设备期望的压缩载荷。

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

### 阶段 1：脉冲压缩（WAVZip）

"WAVZip"这个名字来自反编译出的类名 `com.esmart.ir.otg.b`（WAVZip.kt）。红外信号高度重复——一条典型的 NEC 命令有约 34 个脉冲对，却只用到 2–3 种不同的（mark, space）时长。编码器正是利用了这一点：

1. **统计频率**——统计每个 `(mark, space)` 对出现的次数
2. **提取前 2 名**——取两个最常见的对
3. **按时长排序**——较短的对成为索引 `0x00`，较长的成为 `0x01`（按 mark + space 之和排序）
4. **构建字典头**——输出这两个参考对（LEB128 编码）
5. **编码信号**——匹配的对替换为 `0x00` 或 `0x01`；不匹配的对内联编码

输出格式：

```
[pair1_mark] [pair1_space] [pair0_mark] [pair0_space] FF FF FF [encoded_pulses...]
```

注意这个**反直觉的顺序**：pair1（索引 `0x01`，较长的对）先在头部输出，然后是 pair0（索引 `0x00`，较短的对）。`FF FF FF` 分隔符标记字典的结束。

**示例**——带有 560µs/560µs（短）和 560µs/1690µs（长）脉冲对的 NEC 信号：

```
Dictionary: pair1=(560,1690), pair0=(560,560)
Header: LEB128(560) LEB128(1690) LEB128(560) LEB128(560) FF FF FF
Body: 00 00 00 ... 01 01 ... (0x00 for short pair, 0x01 for long pair)
```

### 阶段 2：LEB128 与 ÷16 预缩放

单个时序值使用 [LEB128](https://en.wikipedia.org/wiki/LEB128)（小端 Base 128）编码，这是一种变长整数编码。然而，这里有一个**关键的预缩放步骤**，仅从代码本身并不明显：

```
encoded_value = LEB128( round(raw_microseconds / 16) )
```

每个时序值在 LEB128 编码之前都**除以 16**（并四舍五入）。这个预缩放把微秒精度的时序映射到设备期望的字节范围。设备硬件内部以 16µs 为节拍工作，因此预缩放把微秒换算为设备节拍。没有这一步，编码出的值会大 16 倍，设备会静默拒绝该载荷。

LEB128 编码本身：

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

特殊情况：值 ≤ 1 时直接输出，不做预缩放（这些是字典索引字节 `0x00`/`0x01`，而不是时序值）。

**Fork 注记（更正）：** 上述预缩放只适用于 **≤ 2032µs** 的值，它们编码为*单个*字节 `round(µs / 16)`。**大于 2032µs** 的值则从**原始微秒数（不做预缩放）**进行 LEB128 编码——第一个字节的延续位正是固件区分这两种情形的依据。每个红外引导 mark（例如 9000µs）都落在原始编码情形内，因此"全部除以 16"恰恰会破坏这些脉冲：做了预缩放后，它们发出时会短约 16 倍，接收端无法解码，尽管 LED 看得见在闪。在原始编码情形下，4500µs 编码为 `94 23`，9000µs 编码为 `A8 46`。因此下面的示例表只描述 ≤ 2032µs 的情形；实现见 `ocrustar.py` 中的 `leb128_encode`。

**预缩放示例：**

| 原始值 (µs) | ÷16（四舍五入） | LEB128 |
|---|---|---|
| 560 | 35 | `0x23` |
| 1690 | 106 | `0x6A` |
| 4500 | 281 | `0x99 0x02` |
| 9000 | 563 | `0xB3 0x04` |
| 40000 | 2500 | `0xC4 0x13` |

*（最后三行是作者在旧理解下的原始表格；按照现行的双情形方案，> 2032µs 的值使用上面 fork 注记中描述的原始编码。）*

### 阶段 3：霍夫曼编码（仅 D226）

D226 变体在脉冲压缩数据之上又加了一层霍夫曼压缩。这是协议中最复杂的部分。

**树的构建：**

1. 统计脉冲压缩流中的字节频率
2. 使用**最小堆优先队列**构建霍夫曼树
3. 优先队列必须与 `java.util.PriorityQueue` 的平局处理行为完全一致——固件是由使用该类的 Java/JNI 代码编译而来的

**序列化格式：**

```
[symbol_count_hi] [symbol_count_lo]    — number of unique symbols (2 bytes)
[sym0] [weight0_hi] [weight0_lo]       — symbol and its FREQUENCY (3 bytes each)
[sym1] [weight1_hi] [weight1_lo]
...
[pad_bits]                              — number of padding bits in last byte (1 byte)
[huffman_bitstream...]                  — the compressed data
```

**关键细节：** 符号表存储的是**频率计数**（来自原始节点权重），而**不是**霍夫曼码长。设备固件用这些频率重建出完全相同的霍夫曼树来解码。这很不寻常——大多数霍夫曼实现传输的是码长或规范码。序列化中符号按值升序排列。

**为什么这对兼容性重要**：如果霍夫曼树与固件期望的树不完全一致，解压就会产生乱码。树的形状取决于优先队列中的平局处理顺序，这正是 Java `PriorityQueue` 仿真不可或缺的原因。

### 阶段 4：组帧

最终的编码载荷（经霍夫曼之后）被包装成 USB 帧：

1. 前置 `FF FF FF FF` + 搅乱后的频率（3 字节）+ 搅乱后的长度（2 字节）
2. 切分为 62 字节的块
3. 对每个完整的 62 字节块：追加 1 个校验和字节（每帧共 63 字节）
4. 最后一块（如果短于 62 字节）原样发送，不带校验和

**校验和算法：**

```python
def checksum(frame_62_bytes):
    s = sum(frame_62_bytes)
    raw = (s & 0xF0) | ((s >> 8) & 0x0F)
    return mangle(raw)
```

**字节搅乱**（用于频率、长度和校验和）：

```python
def mangle(byte):
    # Reverse bits, then invert
    reversed = 0
    for i in range(8):
        reversed = (reversed << 1) | (byte & 1)
        byte >>= 1
    return (~reversed) & 0xFF
```

帧通过 bulk USB 写入以 2ms 间隔发送。APK 使用周期为 2ms 的 `Timer` 来调度每个块的写入。

---

<a id="gotchas"></a>
## 那些坑

以下是耗费了大量调试时间的非显而易见的陷阱：

### 1. ÷16 预缩放

LEB128 编码在编码前把所有时序值除以 16。这不是 bug，也不是优化——固件就是这样解释传入数据的。设备硬件内部以 16µs 为节拍工作，因此预缩放把微秒换算为设备节拍。漏掉这一步会产生慢 16 倍的红外输出（且完全无法工作）。设备不会报错——它会静默接受数据，然后什么也不产生。

### 2. 字典对的排序

两个最常见的脉冲对按总时长（mark + space）排序，而不是按频率。较短的对得到索引 `0x00`，较长的得到 `0x01`。在头部中，它们以**相反顺序**输出：先 pair1，再 pair0。这一点很容易弄反，一旦弄反，每个 `0` 都会解码成错误的脉冲宽度，每个 `1` 也会解码成另一个错误的脉冲宽度——产生一个反转的、无法识别的红外信号。

### 3. Java PriorityQueue 的平局处理

当两个霍夫曼节点权重相等时，`java.util.PriorityQueue` 的 `siftUp`/`siftDown` 方法决定哪个节点放在哪里。Python 的 `heapq` **并不**与此行为一致。必须用对 Java 实现的忠实移植来建树，否则生成的霍夫曼码会不同，设备解码出来的就是乱码。

### 4. LEB128 中的 0xFF 转义

字节 `0xFF` 在脉冲压缩格式中用作分隔符（`FF FF FF` 标记字典结束）。如果 LEB128 编码产生了 `0xFF` 字节，必须将其替换为 `0xFE`。这是一种简单的冲突避免机制。

### 5. 频率编码的字节顺序

载波频率编码为 `freq + 0x7FFFF` 并拆成 3 个字节，但字节顺序**不是**简单的大端序。顺序是 `[bits 15:8]`、`[bits 23:16]`、`[bits 7:0]`——中间重要度的先行。然后每个字节再做搅乱。

### 6. 强制的 FA ACK

某些第三方实现（包括 [iodn/android-ir-blaster](https://github.com/iodn/android-ir-blaster)）跳过了握手响应之后的 `FA FA FA FA` 确认。Ocrustar APK 总是会发送它。省略 ACK 会使设备处于这样一种状态：它接受 USB 写入且不报错，但永远不会点亮红外 LED。

---

<a id="apk"></a>
## APK 反编译深挖

以下内容是通过 JADX 1.5.1 反编译 `com.payne.okux.apk`（Ocrustar v6.2.9）提取的。

### 应用架构

Ocrustar 应用支持三条红外输出路径：

- **USB OTG**——ElkSmart USB dongle（本文重点）。由 `com.esmart.ir.otg.UsbHostManager` 和 `com.esmart.ir.IROTG` 管理。
- **BLE**——低功耗蓝牙红外发射器。由 `yc.bluetooth.androidble.ELKBLEManager` 管理。
- **内置红外**——带有 `ConsumerIrManager` 硬件红外发射器的手机（例如较旧的三星、小米、华为）。使用 Android 内置 API。

### 关键源文件

| 反编译文件 | 用途 |
|---|---|
| `com.esmart.ir.otg.UsbHostManager` | USB 连接生命周期、bulk I/O、鉴权握手、学习数据接收 |
| `com.esmart.ir.IROTG` | 红外发送/学习 API、WAVZip+霍夫曼发送编码、字节搅乱 |
| `com.esmart.ir.otg.b`（WAVZip.kt） | WAVZip 压缩——脉冲对去重 + 变长编码 |
| `b.a` 到 `b.f`（HufMZip.java） | 霍夫曼树构建器、编码器、字典、比较器 |
| `a.a` 和 `a.b`（IROTG.kt 内部类） | 分块 USB 传输的定时任务 |
| `com.payne.okux.view.home.HomeActivityKotlin` | USB 设备校验（VID/PID 白名单） |
| `com.payne.okux.view.newlearn.KeyLearningActivity` | 学习模式 UI + 测试回放 |
| `com.payne.okux.utils.ArrayUtils` | 红外时序数据的 byte↔int 数组转换 |
| `com.payne.okux.model.enu.Magic` | BLE 协议魔数字节常量 |

### VID/PID 白名单

所有受支持的 ElkSmart dongle 都使用 **VID = `0x045C`**。以下 PID 在 `HomeActivityKotlin.getCheckInterface()` 中被列入白名单：

| PID（十六进制） | PID（十进制） | 标签 | 设备标记 | 备注 |
|---|---|---|---|---|
| `0x02AA` | 682 | "old" | `"old"` | 主要目标——D226（霍夫曼） |
| `0x014A` | 330 | "old (229)" | `"old"` | 变体 |
| `0x0134` | 308 | "5s" | `"308"` | |
| `0x0195` | 405 | "4s" | `"405"` | |
| `0x0184` | 388 | "foreign trade" | `"388"` | 出口/国际版型号 |
| `0x0130` | 304 | "304" | `"304"` | |
| `0x0189` | 393 | "393" | `"393"` | |
| `0x018F` | 399 | "399" | `"393"` | 与 393 共用标记 |
| `0x0131` | 305 | "305" | `"305"` | |
| `0x0132` | 306 | "306" | `"306"` | |
| `0x0133` | 307 | "307" | `"307"` | |

VID `0x4348` / PID `0x55E0` 被明确**拒绝**（显示 toast："PID {pid}, 非合适设备"——非法设备）。

### 发送前校验

应用在编码前校验红外数据：

- 数据数组不得为空
- 数据长度必须为偶数（mark/space 对）
- 信号总时长必须 < 1,000,000µs（1 秒）
- 不允许并发发送（`tempIndex` 必须为 0）

默认载波频率：USB OTG 为 `38000 Hz`，内置红外为 `68000 Hz`。

### USB Host Manager 配置

USB host manager 以以下参数初始化（来自 `HomeActivityKotlin.initOTG()`）：

```kotlin
UsbHostManager.Builder(applicationContext)
    .setIndentify("quandoo", "Android2AndroidAccessory1",
                   "showcasing android2android USB communication",
                   "0.1", "http://quandoo.de", "42")
    .setReadWriteRate(5)        // 190ms between read cycles
    .setNeedOrgReadData(true)
    .create()
```

这些 "quandoo" 标识符是某个演示/模板项目遗留下来的——它们对协议没有任何作用。读缓冲区：16384 字节。Bulk 传输超时：100ms。权限重试上限：2 次。

---

<a id="cloud"></a>
## 云端红外数据库（Kookong SDK）

Ocrustar 应用使用 **Kookong（库控）SDK** 作为其云端红外码库。Kookong 是中国一家主要的红外数据库提供商，拥有数千个家电品牌和型号的码库，涵盖电视、空调、机顶盒、风扇等。

**在 APK 中发现的硬编码凭据：**

| 凭据 | 值 | 来源 |
|---|---|---|
| Kookong API Key | `E5B72D808C79E3FB129D6C4EF3B22482` | `App.KooKongKey` |
| Native Encryption Key | `Kf9j8Si15EKM9h4u` | `libkksdk.so` |

**API 主机：**

| 服务 | URL | 用途 |
|---|---|---|
| Kookong SDK | `https://sdk2.kookong.com` | 红外码数据库（品牌、型号、遥控器） |
| ElkSmart API v4.1 | `https://api.elksmart.com/codeLibrary` | 用户账户、DIY 遥控器、OTA 更新 |
| ElkSmart API v2 | `https://elkapi.elksmart.com/codeLibrary` | 广告、DIY 按键、UIR 上传 |
| Legacy console | `http://console.elksmart.com` | 旧版后端 |
| Forum | `https://bbs.elksmart.com` | 用户社区 |
| Support chatbot | `https://www.chatbase.co/chatbot-iframe/VXIZRX-y6vE2sSB6kxwx2` | AI 客服 |
| Support email | `Alice@ELKsmart.com` | 直接联系 |

### Kookong API 接口

全部位于 `https://sdk2.kookong.com` 之下：

| 接口 | 用途 |
|---|---|
| `/m/brands` | 按类别列出家电品牌 |
| `/m/models` | 列出某品牌的遥控器型号 |
| `/m/remotes` | 获取遥控器布局 |
| `/m/irs` | 获取多个按键的红外数据 |
| `/m/ir` | 获取单个按键的红外数据 |
| `/m/irsinglekey` | 获取单键红外码 |
| `/m/decodeir` | 将原始红外信号解码为协议 |
| `/m/rctestkey` | 获取用于遥控器匹配的测试按键 |
| `/m/samekeyremotes` | 查找按键匹配的遥控器 |
| `/m/filterrc` | 筛选遥控器 |
| `/m/tvboxir` | 机顶盒红外码 |
| `/m/stb` | 机顶盒数据库 |
| `/m/countrylist` | 支持的国家 |
| `/m/programguide` | 电视节目指南 |
| `/m/appver` | 应用版本检查 |

### ElkSmart 后端接口

位于 `https://api.elksmart.com/codeLibrary` 之下：

| 接口 | 鉴权 | 用途 |
|---|---|---|
| `/Oauth/login` | None | 手机登录（短信验证码） |
| `/Oauth/emailLogin` | None | 邮箱登录 |
| `/Oauth/register` | None | 邮箱注册 |
| `/Oauth/sendPhoneSms` | None | 请求短信验证 |
| `/Oauth/sendEmailCode` | None | 请求邮箱验证 |
| `/Oauth/getAllKeys` | None | 获取所有 DIY 按键定义 |
| `/Oauth/getAppPoster` | None | 获取推广横幅 |
| `/app/learn/get` | Token | 获取用户学习到的遥控器 |
| `/app/learn/batchUpdate` | Token | 批量更新学习数据 |
| `/app/learn/uirUpload` | None | 上传 UIR（学习到的红外数据） |
| `/app/learn/deleteUserDiy` | Token | 删除用户 DIY 遥控器 |
| `/app/version/checkUpdate` | None | 检查应用更新 |
| `/app/version/getAdData` | None | 获取广告数据 |
| `/app/version/getModuleConfig` | None | 获取模块配置 |

需鉴权的请求使用来自 `GlobalData.getInstance().getUserInfo().token` 的 bearer token。

### 云端红外数据格式

`UirUploadParam` 使用的 UIR（User IR）上传格式：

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

红外数据以微秒为单位的时序值数组存储——与 `--send-raw` 使用的格式相同。

### Kookong SDK 加密

该 SDK 使用 `libkksdk.so` 中的自定义 JNI 函数加密 API 载荷。原生 `enc2` 函数使用 16 字节密钥 `Kf9j8Si15EKM9h4u`，但加密算法是自定义的（不是标准 AES）。要破解它，需要用 Ghidra 或 IDA Pro 反编译 ARM64 原生库。

---

<a id="ble"></a>
## BLE 协议

Ocrustar 应用还支持使用该协议简化版本的低功耗蓝牙红外发射器。BLE 路径使用不同的命令令牌：

| 命令 | 字节 | 用途 |
|---|---|---|
| BLE Learn | `EC EC EC EC` | 通过 BLE 进入学习模式 |
| BLE Stop Learn | `ED ED ED ED` | 通过 BLE 停止学习模式 |

BLE 数据编码使用简化的 WAVZip，没有霍夫曼压缩。Mark 值加上 +2056 偏置后除以 16。Space 值除以 16。Mark 的 `0xFF` 字节变为 `0xFE`；space 的 `0x7F` 变为 `0x7E`。

**BLE 魔数常量**（来自 `Magic` 枚举）：

| 枚举 | 十六进制 | 用途 |
|---|---|---|
| `IR_SINGLE_HEADER` | `0xFF` | 单键红外头 |
| `IR_SINGLE_DATA` | `0xF0` | 单键红外数据 |
| `AIR_COND_WHOLE_HEADER` | `0xEF` | 空调整帧头 |
| `TV_WHOLE_HEADER` | `0xDF` | 电视整帧头 |
| `IPTV_WHOLE_HEADER` | `0xCF` | IPTV 整帧头 |
| `TEMP_HUMIDITY_CMD` | `0xAA` | 温湿度传感器 |
| `DIY_LEARN` | `0x73` | DIY 学习模式 |
| `VERSION` | `0x76` | 固件版本查询 |

---

<a id="bugs"></a>
## 耗费 15 个版本才修好的三个 Bug

该脚本经历了 15 次迭代，学习和发送才都正确工作。从 v10 起的每个版本握手都成功，设备也对每次 USB 传输都回了 ACK——但红外 LED 从不发光。固件在静默拒绝载荷数据。

### Bug 1——LEB128 缩放 Bug（"喇叭爆音"效应）

**发生了什么：** 像 `4816` 微秒这样的红外时序值被直接编码成 LEB128 格式。

**为什么失败：** 微控制器固件在重建时序数据时，会自动把收到的每个值乘以 16。于是它收到 `4816`，乘以 16，得到 `77,056µs`——一个长得不可能的脉冲，使 PWM 定时器溢出。固件看到溢出，判定信号无效，然后静默中止。

**修复：** 编码前把每个值除以 16（并四舍五入）：`sv = int(v / 16.0 + 0.5)`

### Bug 2——Java PriorityQueue 不匹配（"口音不对"）

**发生了什么：** 霍夫曼压缩根据字节频率构建二叉树。当两个字节频率相同时，树的结构取决于哪个放左、哪个放右。Python 的 `heapq` 和 Java 的 `PriorityQueue` 处理这种平局的方式不同。

**为什么失败：** Ocrustar 应用是用 Java 写的。它的霍夫曼树是用 `java.util.PriorityQueue` 构建的，该类使用特定的 sift-up/sift-down 算法。Python 的 `heapq` 使用不同的算法。两者都能生成有效的霍夫曼树，但固件期望用 Java 形状的树来解码。

**修复：** 一个自定义的 `JavaPriorityQueue` 类，完美复刻 Java `PriorityQueue` 的内部机制——相同的 sift-up、sift-down 和平局处理行为。

### Bug 3——WAVZip 字典对调（"图案反转"）

**发生了什么：** WAVZip 压缩找出两个最常见的 mark/space 对，并给它们分配简写码。早期版本按频率排序（最常见的 = `0`）。

**为什么失败：** 固件期望 `0` 永远是*较短的*对（按总时长），`1` 是*较长的*对。如果较长的对恰好更常见，分配就会对调——产生一个反转的、无法识别的红外信号。

**修复：** 找出前 2 个最常见的对之后，严格按总时长排序：`top2.sort(key=lambda x: x[0] + x[1])`

---

<a id="working-code"></a>
## 可运行的代码

本仓库中的工具是一个独立的 Python 脚本，除 `pyusb` 外没有其他依赖：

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

完整实现见 [`ocrustar.py`](ocrustar.py)，字节级协议参考见 [`docs/PROTOCOL.md`](docs/PROTOCOL.md)。

### Windows 设置（Zadig）

1. 插上红外发射器
2. 下载并运行 [Zadig](https://zadig.akeo.ie/)
3. Options → List All Devices → 选择 **SMART**
4. 把目标驱动设为 **WinUSB** → 点击 **Replace Driver**
5. 在设备管理器中确认："SMART" 应出现在 Universal Serial Bus devices 之下，且没有黄色三角

<p align="center">
  <img src="images/zadig_windows.png" alt="Zadig WinUSB driver setup for SMART device" width="500">
  <br>
  <em>Zadig——选择 SMART 设备，并将驱动替换为 WinUSB</em>
</p>

---

<a id="debugging"></a>
## 调试与故障排除

| 症状 | 原因 | 修复 |
|---|---|---|
| "Device not found" | 驱动不对或未插上 | 通过 Zadig 安装 WinUSB |
| 握手超时 | 设备处于卡死状态 | 拔下/重新插上 dongle（USB 断电重启） |
| 握手正常但没有红外输出 | 编码 bug | 使用本仓库的代码（三个 bug 都已修复） |
| 红外发出了但家电没反应 | 频率不对或学习数据有噪声 | 离遥控器更近重新学习信号 |
| 握手间歇性失败 | 缺少 FA ACK | 本代码正确发送了 ACK |
| 发送后出现 `FF FF FF FF`（或 `FA FA FA FA …`） | 成功 | 这是设备在确认它已执行命令——EKX5S-T（PID `0x0132`）使用 `FA` 形式 |

### 验证红外输出

手机摄像头能看见近红外光。打开相机应用，对准 dongle 上的红外 LED 并发送信号。你应该能看到 LED 发出淡淡的紫色/白色闪光。

<p align="center">
  <img src="images/ir_led_flash.jpeg" alt="IR LED flash visible through phone camera" width="400">
  <br>
  <em>红外 LED 发射中——紫色光晕肉眼不可见，但能在手机摄像头上显现</em>
</p>

---

<a id="quick-reference"></a>
## 协议速查

| 命令 | 字节 | 方向 |
|---|---|---|
| Handshake init | `FC FC FC FC` | Host → Device |
| Handshake resp | `FC FC FC FC XX YY` | Device → Host |
| Handshake ACK | `FA FA FA FA` | Host → Device |
| IR transmit | `FF FF FF FF [freq×3] [len×2] [payload]` | Host → Device |
| IR transmit ACK | `FF FF FF FF`（EKX5S-T：`FA FA FA FA 22 01`） | Device → Host |
| Learn start | `FE FE FE FE` | Host → Device |
| Learn data | `FE FE FE FE [len×2] [raw]` | Device → Host |
| Learn stop | `FD FD FD FD` | Host → Device |
| Get serial | `FB FB FB FB` | Host → Device |

---

<a id="related-work"></a>
## 相关工作

- **[deadboy18/Tiqiaa-USB-IR-Windows](https://github.com/deadboy18/Tiqiaa-USB-IR-Windows)**——我们的姊妹项目：Tiqiaa USB 红外发射器（使用 ZaZa Remote 应用）的开源 Python 驱动。同一个协议家族（D552 变体），不同的设备。如果你的是 Tiqiaa 设备而不是 Ocrustar，请用那个仓库。

- **XenRE**——[Tiqiaa TView USB 红外收发器逆向工程](https://habr.com/ru/articles/494800/)（Habr，2020）+ [GitLab](https://gitlab.com/XenRE/tiqiaa-usb-ir)。这一家族设备的奠基性工作。详细涵盖了 D552 变体协议，附有 Wireshark 抓包和原生代码分析。我们的 D226 分析建立在同一协议家族之上，但记录了额外的霍夫曼压缩层，以及 D226 引入的三个编码 bug。

- **Pawit Pornkitprasan**——[Tiqiaa USB IR Python](https://gitlab.com/pawitp/tiqiaa-usb-ir-py) + [Medium 文章](https://pawitp.medium.com/analyzing-remote-control-code-with-tiqiaa-zazaremote-adaptor-2ca17bed89fe)。Tiqiaa 变体的 Python 实现。

- **todormanev/cclairmont**——[tiqiaa_lirc](https://github.com/todormanev/tiqiaa_lirc)。用于 Linux 集成的 LIRC 用户空间驱动。

- **iodn/android-ir-blaster**——由 NeroTeam Security Labs 开发的[开源 Android 应用](https://github.com/iodn/android-ir-blaster)，对 ElkSmart 有部分支持（Dart/Flutter + Kotlin）。支持 PID `0x0131`；PID `0x02AA` 的检测可用但发送失败（就是这里记录的三个 bug）。

### 发现的协议差异（iodn vs Ocrustar APK）

开发期间，我们将 iodn/android-ir-blaster 的实现与 Ocrustar APK 源码做了对比，发现了以下差异：

| 方面 | Ocrustar APK | iodn 实现 |
|---|---|---|
| Auth ACK | 在 identify 后发送 `FA FA FA FA` | 不发送 ACK |
| Huffman padding byte | 写入填充计数（8 − 余数） | 写入余数（length % 8） |
| Pair sorting | 按总时长对前 2 对排序 | 不做时长排序，仅按频率顺序 |
| Background reader | 持续运行读取线程 | 没有后台读取线程 |

---

<a id="versions"></a>
## 版本历史

| 版本 | 变更内容 | 结果 |
|---|---|---|
| v1–v9 | VID 用错（`0x10C4` Silicon Labs），协议靠猜 | 找不到设备 |
| v10 | 从 APK 反编译得到正确 VID，协议完整 | 握手可用，发送静默 |
| v11 | 修复霍夫曼字典（用频率而非码长） | 仍然静默 |
| v12 | 移植 iodn 实现，移除了 FA ACK | 仍然静默，握手间歇性失败 |
| v13 | 恢复 FA ACK，测试了学习模式 | 学习可用，发送仍然静默 |
| v14 | 修复霍夫曼填充字节 | 仍然静默 |
| v15 | ÷16 LEB128 缩放 + Java PQ 仿真 + 按时长排序的 WAVZip 脉冲对 | **学习和发送都可用了** |

---

<a id="repo-structure"></a>
## 仓库结构

```
Ocrustar-USB-IR/
├── README.md                  ← Vietnamese (this document in English: README.en.md;
│                                also README.ja.md, README.zh.md, README.ko.md)
├── ocrustar.py                ← Standalone Python driver
├── web_remote.py              ← Web remote (single file on main; entry point on mvc-split)
├── docs/
│   ├── PROTOCOL.md            ← Byte-level protocol reference
│   └── APK_ANALYSIS.md        ← Full APK decompilation notes
├── images/                    ← Photos and diagrams
├── LICENSE                    ← MIT
└── requirements.txt
```

在 `mvc-split` 分支上，Web 遥控被拆分为 `ir_model.py`、`ir_views.py`、`ir_handlers.py`、`ir_gui.py`、`style.css`、`app.js` 和 `sakuga.js`，并且 `.github/workflows/build-windows.yml` 负责构建 Windows EXE。
---

<a id="fork-additions"></a>
## Fork 新增内容：Web 遥控与 Windows 应用

以上全部是原始的逆向工程说明和驱动。本 fork 在驱动之上增加了两样东西：一个把装有 dongle 的 PC 变成手机控制的红外中枢的 **Web 遥控**，以及一个把整套东西打包成单个 EXE 的 **Windows 桌面应用**。

<a id="web-remote"></a>
### Web 遥控

`web_remote.py` 是一个只用 Python 标准库写成的小型 Web 服务器（只有驱动子进程需要 `pyusb`）。它绑定到局域网并提供一个移动端 Web UI：

```bash
python web_remote.py            # desktop control window (GUI) + web server
python web_remote.py --no-gui   # console server only
python web_remote.py --set-password   # set the web login password (CLI)
python web_remote.py --clear-password # remove it
```

**功能**

- **多个命名的遥控器**，每个都有一组有序的按键。按键是从实体遥控器*学习*来的（手机让 PC 进入学习模式，你对着按一下），并以原始时序存储。
- **点按即发送**，且反馈诚实：只有 dongle 确认后才报告发送成功（`FF FF FF FF` / `FA FA FA FA` 发送 ACK——见 [协议](#protocol) 下红外发送部分的 fork 注记）。
- **智能家居分组**——创建"家庭"并把遥控器分配给它们。一个遥控器同一时间最多属于一个家庭。
- **宏**——命名的步骤序列（发送任意遥控器的任意按键，或等待 0.5–600 秒），按顺序运行，在第一个失败步骤处停止。
- **定时**——在设定时间触发某个按键或整个宏：一次性（带明确日期；过去的日期时间会被拒绝）、每天，或自定义星期几。定时只在服务器运行时才生效。
- **实时 USB 状态**——UI 每 3 秒轮询一次 dongle 是否存在（VID `045C`，已知 PID），并显示已连接/未连接徽标。
- **深色/浅色主题**、响应式布局，以及可安装的 **PWA**（在 iPhone/Android 上添加到主屏幕），带生成的图标。
- **发送特效**——发送成功时，被点的按键处会迸发光效，由 [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx) 绘制（以 `sakuga.js` 打包，MIT）。
- **可配置端口**（默认 `8765`）——候选端口在保存前会先试绑定，服务器拒绝在已被占用的已保存端口上启动，而不是静默失败。

**数据**存放在脚本旁边（或 EXE 旁边）的单个 `remotes.json` 中：遥控器、家庭、宏、定时和设置。写入是原子的（临时文件 + 替换）且在锁保护下进行，文件在加载时做模式校验——损坏的文件会被备份为 `remotes.json.bad`，而不是让服务器崩溃。

**代码布局**——在 `main` 分支上，Web 遥控是原始的单文件。`mvc-split` 分支按职责将其拆分：

| 文件 | 职责 |
|---|---|
| `web_remote.py` | 入口点（GUI / 控制台 / CLI 分发） |
| `ir_model.py` | 数据、校验、驱动调用、宏、调度器、安全 |
| `ir_views.py` | HTML 页面、manifest、service worker、图标 |
| `ir_handlers.py` | HTTP handler 和 API 接口 |
| `ir_gui.py` | 桌面控制窗口（tkinter） |
| `style.css` / `app.js` | Web UI 样式与逻辑 |
| `sakuga.js` | Sakuga VFX 核心（第三方，MIT） |

<a id="windows-app"></a>
### Windows 应用（EXE）

`mvc-split` 分支通过 GitHub Actions（`.github/workflows/build-windows.yml`，PyInstaller）构建单文件 Windows 应用 `IRWebRemote.exe`（约 14 MB）。从仓库的 **Releases** 页面（标签 `exe-thu-nghiem`）下载它，放到任何可写文件夹中，双击即可。

控制窗口显示实时 USB 状态、一个**驱动/libusb 诊断**按钮（它用*系统* Python 逐步检查：Python → pyusb → libusb 后端 → dongle）、启动/停止服务器按钮、一个"打开 Web UI"按钮、设置/修改密码对话框，以及 **VI / EN 语言切换**。你的数据（`remotes.json`）从 EXE 所在的文件夹读取并写入该文件夹，因此请把你现有的 `remotes.json` 放在它旁边，以保留你学习到的按键、端口和密码。

两个值得知道的打包细节：

- **PC 仍然需要 Python**（带 `pyusb` + `libusb-package`）——这是有意设计的，驱动始终在系统 Python 上运行；EXE 是控制面板和 Web 服务器。
- **打包的驱动在使用前会被解出。** EXE 内含 `ocrustar.py`，但它*不会*从 PyInstaller 的临时解压文件夹（`_MEIPASS`）内部运行。那个文件夹还包含捆绑包自己的 Python 3.12 扩展模块（例如 `_ctypes.pyd`）；系统 Python（测试机上是 3.15）会把脚本所在文件夹放在 `sys.path` 最前面，加载 3.12 的 `_ctypes`，然后以 `ImportError: Module use of python312.dll conflicts with this version of Python.` 报错退出。取而代之的是，EXE 在启动时会把驱动复制到 EXE 旁边的 `.ir_driver` 文件夹，并运行那份副本。该 EXE 未签名，因此 Windows SmartScreen 会在首次运行时发出警告（"更多信息" → "仍要运行"）。

<a id="security"></a>
### 安全说明

Web 遥控监听你的局域网。在将其进一步暴露之前：

- **设置登录密码**（GUI、Web UI 中的 Settings → Advanced，或上面的 CLI）。密码只以 PBKDF2 哈希存储；会话是 HMAC 签名的 cookie，在密码更改时失效，反复登录失败会把来源 IP 锁定 5 分钟。还支持可选的访问令牌。
- **尽量不要把 Web 遥控通过端口转发暴露到互联网**——即使有密码，它也是明文 HTTP。改用 Tailscale 或 WireGuard 从外部访问。
- 没有密码/令牌时，网络上的任何人都可以触发你学习到的红外命令，或编辑/删除你的遥控器。但他们无法获得 shell：服务器只以固定的参数列表运行驱动。

<a id="driver-changes"></a>
### 驱动的变更

在原始 `ocrustar.py` 之上所做的少量、有意的变更：

- **发送 ACK：** EKX5S-T（PID `0x0132`）对成功发送的回复是 `FA FA FA FA 22 01`，而不是 `FF FF FF FF`。`transmit()` 接受任意一种形式，校验每一帧的写入，返回 `True`/`False`，并且当发送未得到确认时 CLI 以退出码 `2` 退出。
- **LEB128 文档已更正**为代码实际实现的双情形方案（见 [编码](#encoding) 下阶段 2 部分的 fork 注记）。
- **还测试了：** EKX5S-T（USB-C，VID `0x045C` / PID `0x0132`，ELKSMART 出品的 "Smart IR Blaster"）——握手、学习和发送都无需改代码即可工作。


<a id="license"></a>
## 许可证

MIT——见 [LICENSE](LICENSE)。

Fork 新增内容（Web 遥控、Windows GUI 应用以及上述驱动变更）© anhtaidesu，同样以 MIT License 发布。Web UI 打包了 [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx)（`sakuga.js`）——© 2026 Justin Finkelman，MIT License。

本项目是一项以互操作为目的的独立逆向工程工作。它与 Ocrustar、ElkSmart、Kookong、Tiqiaa 或任何设备制造商均无关联。
