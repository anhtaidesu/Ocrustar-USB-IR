# Ocrustar USB IR 블래스터 리버스 엔지니어링

**Ocrustar Smart IR Blaster(VID `045C` / PID `02AA`)의 전체 프로토콜 분석 및 오픈소스 드라이버**

<p align="center">
  <img src="images/device_photo.png" alt="Ocrustar USB IR Blaster" width="400">
  <br>
  <em>Ocrustar USB IR 블래스터 — 놀라울 정도로 복잡한 프로토콜을 사용하는 6달러짜리 동글</em>
</p>

> **포크 참고:** 이 저장소는 [anhtaidesu](https://github.com/anhtaidesu)의 포크입니다. 아래의 리버스 엔지니어링 문서와 드라이버는 **deadboy18**의 작업물이며, **"포크 참고"**라고 표시된 작은 수정 사항을 제외하고 원본 그대로 유지됩니다. 이 포크에서 추가된 것: **웹 리모컨**(휴대폰으로 동글 제어), **Windows 데스크톱 앱(EXE)**, 그리고 **EKX5S-T(PID `0132`)** 변형에 대한 테스트/지원 — [포크 추가 사항](#fork-additions)을 참고하세요.
>
> **언어:** [Tiếng Việt](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [中文](README.zh.md) · **한국어**

---

## 목차

- [배경](#background)
- [하드웨어](#hardware)
- [리버스 엔지니어링 접근법](#reverse-engineering)
- [프로토콜 사양](#protocol)
- [인코딩 파이프라인](#encoding)
- [주의할 함정](#gotchas)
- [APK 디컴파일 심층 분석](#apk)
- [클라우드 IR 데이터베이스 (Kookong SDK)](#cloud)
- [BLE 프로토콜](#ble)
- [15개 버전이 걸린 세 가지 버그](#bugs)
- [동작하는 코드](#working-code)
- [디버깅 및 문제 해결](#debugging)
- [프로토콜 빠른 참조](#quick-reference)
- [관련 작업](#related-work)
- [버전 기록](#versions)
- [저장소 구조](#repo-structure)
- [포크 추가 사항: 웹 리모컨 및 Windows 앱](#fork-additions)
  - [웹 리모컨](#web-remote)
  - [Windows 앱 (EXE)](#windows-app)
  - [보안 참고 사항](#security)
  - [드라이버 변경 사항](#driver-changes)
- [라이선스](#license)

---

<a id="background"></a>
## 배경

공식 앱의 이름은 **Ocrustar**([Google Play](https://play.google.com/store/apps/details?id=com.payne.okux&hl=en) · [App Store](https://apps.apple.com/my/app/ocrustar/id1544017376) · [APKPure](https://apkpure.com/ocrustar-remote-control/com.payne.okux))이며, 패키지명은 `com.payne.okux`, ElkSmart IR SDK(`com.esmart.ir`)를 기반으로 만들어졌습니다.

이 기기들은 ElkSmart, ZaZa Remote, Tiqiaa TView, ROCK IR 등 여러 이름으로 등장하는 하나의 설계를 리브랜딩한 변형 제품입니다. 모두 같은 칩셋 계열과 프로토콜 패밀리를 공유하지만, 구체적인 인코딩 세부 사항은 하드웨어 리비전마다 다릅니다. 여기서 다루는 기기는 핸드셰이크 시 **D226**으로 자신을 식별하며, 허프만 압축까지 포함하는 특히 흥미로운 인코딩 파이프라인을 사용합니다. 구형 D552 변형보다 복잡합니다.

널리 판매되고 있음에도 불구하고, 이 USB 프로토콜에 대한 **공식 문서는 전혀 없습니다**. 벤더의 Android 앱 밖에서 이 기기를 제어하는 유일한 방법은 프로토콜을 처음부터 리버스 엔지니어링하는 것뿐입니다. 이 프로젝트가 바로 그 과정을 기록한 것입니다.

### 왜 굳이 이런 일을?

- **홈 오토메이션**: Raspberry Pi, 서버, 스크립트에서 IR 명령 전송
- **휴대폰 의존성 제거**: 어떤 컴퓨터에서든 TV/에어컨/사운드바 제어
- **배치 작업**: 복잡한 IR 매크로를 스크립트로 실행(예: "자정에 전부 끄기")
- **보존**: Ocrustar 앱은 내일이라도 Play Store에서 사라질 수 있으며, 영원히 지속될지 알 수 없는 중국 클라우드 서버에 의존합니다

---

<a id="hardware"></a>
## 하드웨어

| 속성 | 값 |
|---|---|
| USB VID | `0x045C` (Renesas/NEC — 기기가 차용) |
| USB PID | `0x02AA` |
| USB 클래스 | 벤더 전용 (0xFF) |
| 엔드포인트 | 벌크 IN(`0x81`) 1개, 벌크 OUT(`0x01`) 1개 |
| 최대 패킷 크기 | 64바이트 |
| 반송 주파수 | 설정 가능, 일반적으로 38 kHz |
| 폼 팩터 | 약 15 × 10 × 5 mm USB-A 플러그 |
| 칩셋 | 무표시 SoC, ARM 기반 |
| Windows 기기 이름 | `SMART` (제조사: `SMTCTL`) |

이 기기는 벤더 전용 벌크 엔드포인트를 가진 표준 USB 기기로 나타납니다. HID 인터페이스도, 표준 IR 클래스도 없으며, 모든 것이 독점 방식입니다.

```
InstanceId   : USB\VID_045C&PID_02AA\5&33432EA&0&6
FriendlyName : SMART
Manufacturer : SMTCTL
Status       : OK
```

**이 포크에서 추가로 테스트됨:** **EKX5S-T**(USB-C 버전) — VID `0x045C` / PID `0x0132`, Windows 기기 이름 `Smart IR Blaster`(제조사: `ELKSMART`). 같은 프로토콜 패밀리이며, [IR 전송](#protocol) 항목 아래의 전송 ACK 관련 포크 참고를 확인하세요.

---

<a id="reverse-engineering"></a>
## 리버스 엔지니어링 접근법

리버스 엔지니어링은 바깥에서 안쪽으로 파고드는 계층적 전략을 따랐습니다.

### 1단계: USB 디스크립터 분석

첫 단계는 단순히 기기를 연결하고 `lsusb -v`(Linux)와 USBDeview(Windows)로 USB 디스크립터를 읽는 것이었습니다.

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

주요 관찰 사항: 벌크 엔드포인트(인터럽트/HID 아님), 최대 패킷 64바이트, 그리고 VID `045C`(실제로는 Renesas/NEC에 등록된 VID로, 이 기기가 차용하고 있음). PID `02AA`는 핸드셰이크 단계에서 중요해집니다. 펌웨어가 실제로 자신의 PID를 신원 토큰으로 되돌려 보내기 때문입니다.

### 2단계: APK 디컴파일

Ocrustar Android 앱(`com.payne.okux` v6.2.9)을 **JADX 1.5.1**로 디컴파일했습니다. 이 앱은 ElkSmart IR SDK(`com.esmart.ir`)를 감싼 Java/Kotlin 래퍼입니다. 주요 발견 사항은 다음과 같습니다.

**Java 계층** — `UsbHostManager` 클래스가 USB 통신을 관리합니다. 코드는 인증 상태 머신에 `CommunicationRunnable`을 사용하며, 프로토콜의 각 단계마다 명확한 마커가 있습니다. 코드에 남아 있던 디버그 로그 문은 트래픽을 캡처하기도 전에 명령 구조와 파라미터 순서를 확인하는 데 엄청난 도움이 되었습니다.

**IROTG 클래스** — 핵심 IR 인코딩 로직은 `com.esmart.ir.IROTG`에 있으며, WAVZip+허프만 전송 파이프라인과 `~reverseBits(value)` 바이트 맹글링을 처리합니다. 디컴파일된 `a(byte)` 메서드는 맹글링 함수를 이해하는 로제타석이었습니다.

**WAVZip 인코더** — `com.esmart.ir.otg.b`에서 발견된 이 Kotlin 파일은 펄스 쌍 사전 압축을 구현합니다. 비교자 클래스 `com.esmart.ir.otg.c`는 결정적인 정렬 동작을 드러냈습니다. 쌍은 빈도가 아니라 전체 지속 시간 기준으로 정렬됩니다.

**허프만 인코더** — HufMZip 패키지의 `b.a`부터 `b.f`까지에 걸쳐 있습니다. 트리 빌더에서 `PriorityQueue<e>`를 사용한다는 점이, Python의 `heapq`가 왜 잘못된 트리를 만드는지를 설명해 준 핵심 발견이었습니다.

### 3단계: 네이티브 라이브러리 분석

`libelksmart.so` / `libkksdk.so`(ARM, 32비트) 라이브러리를 **Ghidra**에 로드해 정적 분석을 수행했습니다. 식별된 핵심 함수는 다음과 같습니다.

1. **펄스 압축** — 원시 IR 타이밍 배열을 받아 가장 빈번한 펄스 쌍 두 개를 사전 항목으로 추출해 압축하는 함수
2. **LEB128 인코더** — 가변 길이 정수 인코딩이지만 결정적인 반전이 있습니다. 모든 값을 인코딩 전에 16으로 나눕니다(어디에도 문서화되지 않은 사전 스케일링 단계)
3. **허프만 인코더** — 우선순위 큐를 사용하는 완전한 허프만 트리 빌더로, 압축된 펄스 스트림에 적용됩니다
4. **바이트 맹글링** — 모든 프로토콜 바이트는 전송 전에 비트 반전 후 비트 반전(invert)됩니다
5. **체크섬** — 62바이트 프레임마다 적용되는 특정 체크섬 알고리즘

Kookong SDK 네이티브 라이브러리(`libkksdk.so`)에는 API 페이로드 암호화에 사용되는 16바이트 암호화 키 `Kf9j8Si15EKM9h4u`도 들어 있었지만, 암호화 알고리즘 자체는 표준 AES가 아닌 커스텀 방식입니다.

### 4단계: 트래픽 캡처 및 상관 분석

정적 분석으로 프로토콜을 부분적으로 파악한 뒤, USBPcap 플러그인을 사용한 **Wireshark**(Windows)와 `usbmon`(Linux)으로 USB 트래픽을 캡처했습니다. 예측 가능한 비트 패턴을 가진 알려진 IR 신호(NEC 프로토콜 명령)를 앱으로 전송하고, 그 결과로 생성된 USB 패킷을 예상 인코딩 출력과 대조했습니다.

이 단계에서 모든 인코딩 단계가 확인되었고, 주파수 인코딩과 페이로드 길이 필드를 포함한 정확한 프레임 형식이 드러났습니다.

**Windows에서 USBPcap 설정하기:**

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
## 프로토콜 사양

### USB 전송 계층

모든 통신은 엔드포인트 `0x01`(OUT, 호스트→기기)과 `0x81`(IN, 기기→호스트)의 벌크 전송을 사용합니다. 최대 전송 크기는 64바이트입니다.

큰 페이로드는 63바이트 프레임으로 분할됩니다. 데이터 62바이트 + 체크섬 1바이트입니다. 마지막 조각은 더 짧을 수 있으며 체크섬을 생략합니다.

### 핸드셰이크 시퀀스

모든 세션은 3단계 핸드셰이크로 시작합니다.

```
Host  →  Device:   FC FC FC FC          (4 bytes: "hello")
Device →  Host:    FC FC FC FC XX YY    (6 bytes: "hello + device type")
Host  →  Device:   FA FA FA FA          (4 bytes: "acknowledged")
```

기기 응답의 `XX YY` 바이트가 하드웨어 변형을 식별합니다.

| XX | YY | 기기 유형 | 인코딩 |
|---|---|---|---|
| `0x02` | `0xAA` | D226 / D571 | 펄스 압축 + 허프만 |
| `0x70` | `0x01` | D552 | 펄스 압축만 |

D226은 더 최신의, 더 흔한 변형입니다. D552는 허프만 단계를 건너뛰는 구형 리비전입니다.

**중요**: 핸드셰이크는 약 1초 이내에 완료되어야 합니다. 기기가 200ms 이내에 `FC FC FC FC`에 응답하지 않으면 최대 3회까지 재시도하세요. 첫 시도 전에 USB 엔드포인트를 플러시하면 오래된 데이터가 핸드셰이크를 방해하는 것을 막을 수 있습니다.

`FA FA FA FA` 확인 응답은 **필수**입니다. 이를 건너뛰면(일부 서드파티 구현이 그렇게 합니다) 기기는 전송 명령을 수락하되 무시하는 준비되지 않은 상태에 머물게 됩니다.

### 기기 식별

핸드셰이크 응답 바이트 `XX YY`는 USB PID에 대응합니다(`02 AA` → `0x02AA`). 이는 우연이 아닙니다. 펌웨어가 자신의 PID를 신원 토큰으로 되돌려 보내는 것입니다.

응답의 처음 4바이트가 `FC FC FC FC` 대신 `FA FA FA FA`라면, 4–5번째 바이트에는 기기 유형이 아닌 펌웨어 버전 데이터가 들어 있습니다.

### IR 전송

핸드셰이크 후, IR 신호는 고정 헤더와 함께 인코딩된 페이로드로 전송됩니다.

```
FF FF FF FF [freq_hi] [freq_mid] [freq_lo] [len_hi] [len_lo] [payload...]
```

- **`FF FF FF FF`** — 프리앰블(4바이트)
- **주파수** — 3바이트, 맹글링됨, `(carrier_hz + 0x7FFFF)`로 인코딩되며 바이트 분할은 `[bits 15:8] [bits 23:16] [bits 7:0]`
- **페이로드 길이** — 2바이트, 맹글링됨, 빅 엔디언
- **페이로드** — 인코딩된 IR 신호([인코딩 파이프라인](#encoding) 참고)

헤더의 각 바이트(주파수 및 길이 필드)는 **맹글링**됩니다. 비트 반전 후 비트 반전(invert)됩니다.

기기는 성공 시 `FF FF FF FF`로 응답합니다(프리앰블을 ACK로 에코).

**포크 참고:** EKX5S-T(PID `0x0132`)는 전송이 성공하면 대신 `FA FA FA FA 22 01`로 응답합니다. 이 포크의 드라이버는 `FF FF FF FF`와 `FA FA FA FA` **둘 다**를 전송 ACK로 수락합니다.

### IR 학습

학습 모드는 실제 리모컨의 IR 신호를 캡처합니다.

```
Host  →  Device:   FE FE FE FE          ("start learning")
Device →  Host:    FE FE FE FE [len_hi] [len_lo] [raw_data...]
Host  →  Device:   FD FD FD FD          ("stop learning")
```

기기는 IR 신호를 감지하면 응답합니다. `len` 필드는 뒤이어 올 원시 데이터의 전체 바이트 수를 나타냅니다. 데이터는 여러 USB 전송에 걸쳐 도착할 수 있으므로, `len`바이트가 모일 때까지 누적하세요.

원시 데이터는 다음과 같이 디코딩됩니다.

1. `b < 0xFF`인 각 바이트 `b`에 대해: 타이밍 값 = `b × 16 + carry`
2. `b == 0xFF`인 각 바이트 `b`에 대해: `carry += 0xFF0` 누적(4080µs 오버플로 마커)

이렇게 하면 마이크로초 단위의 타이밍 값 배열(마크/스페이스 교대)이 생성됩니다. 캐리 메커니즘 덕분에 4064µs(254 × 16)보다 큰 값도 인코딩할 수 있습니다.

### 시리얼 번호 조회

기기 시리얼 번호는 다음과 같이 조회할 수 있습니다.

```
Host  →  Device:   FB FB FB FB
Device →  Host:    FB FB FB FB [serial_data...]
```

응답이 정확히 15바이트이면 시리얼은 다음과 같이 디코딩됩니다. ASCII 문자 6개(바이트 4–9), 그 뒤에 정수 값 3개(바이트 10–12), ASCII 문자 1개(바이트 13), 정수 1개(바이트 14)를 하나의 문자열로 연결합니다.

---

<a id="encoding"></a>
## 인코딩 파이프라인

이 부분이 프로토콜의 핵심이며 리버스 엔지니어링 노력이 가장 많이 들어간 곳입니다. 이 파이프라인은 원시 IR 타이밍 값 배열(마이크로초)을 기기가 기대하는 압축 페이로드로 변환합니다.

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

### 1단계: 펄스 압축 (WAVZip)

"WAVZip"이라는 이름은 디컴파일된 클래스 이름 `com.esmart.ir.otg.b`(WAVZip.kt)에서 왔습니다. IR 신호는 반복성이 매우 높습니다. 일반적인 NEC 명령은 약 34개의 펄스 쌍을 가지지만 서로 다른 (마크, 스페이스) 지속 시간은 2–3가지만 사용합니다. 인코더는 이를 다음과 같이 활용합니다.

1. **빈도 세기** — 각 `(mark, space)` 쌍이 등장하는 횟수를 셉니다
2. **상위 2개 추출** — 가장 빈번한 쌍 두 개를 선택합니다
3. **지속 시간으로 정렬** — 더 짧은 쌍이 인덱스 `0x00`, 더 긴 쌍이 `0x01`이 됩니다(마크 + 스페이스의 합 기준 정렬)
4. **사전 헤더 구축** — 두 기준 쌍을 출력합니다(LEB128 인코딩)
5. **신호 인코딩** — 일치하는 쌍을 `0x00` 또는 `0x01`로 교체하고, 일치하지 않는 쌍은 인라인으로 인코딩합니다

출력 형식:

```
[pair1_mark] [pair1_space] [pair0_mark] [pair0_space] FF FF FF [encoded_pulses...]
```

**직관에 반하는 순서**에 주목하세요. pair1(인덱스 `0x01`, 더 긴 쌍)이 헤더에 먼저 출력되고, 그 뒤에 pair0(인덱스 `0x00`, 더 짧은 쌍)이 옵니다. `FF FF FF` 구분자가 사전의 끝을 표시합니다.

**예시** — 560µs/560µs(짧은 쌍)와 560µs/1690µs(긴 쌍)를 가진 NEC 신호:

```
Dictionary: pair1=(560,1690), pair0=(560,560)
Header: LEB128(560) LEB128(1690) LEB128(560) LEB128(560) FF FF FF
Body: 00 00 00 ... 01 01 ... (0x00 for short pair, 0x01 for long pair)
```

### 2단계: ÷16 사전 스케일링을 적용한 LEB128

개별 타이밍 값은 [LEB128](https://en.wikipedia.org/wiki/LEB128)(Little-Endian Base 128)이라는 가변 길이 정수 인코딩으로 인코딩됩니다. 그러나 코드만 봐서는 분명하지 않은 **결정적인 사전 스케일링 단계**가 있습니다.

```
encoded_value = LEB128( round(raw_microseconds / 16) )
```

모든 타이밍 값은 LEB128 인코딩 전에 **16으로 나뉩니다**(반올림 적용). 이 사전 스케일링이 마이크로초 정밀도의 타이밍을 기기가 기대하는 바이트 범위로 매핑합니다. 기기 하드웨어는 내부적으로 16µs 틱으로 동작하므로, 사전 스케일링은 마이크로초를 기기 틱으로 변환합니다. 이 단계가 없으면 인코딩된 값이 16배 너무 커져 기기가 페이로드를 조용히 거부합니다.

LEB128 인코딩 자체:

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

특수한 경우: 1 이하의 값은 사전 스케일링 없이 그대로 출력됩니다(이들은 타이밍 값이 아니라 사전 인덱스 바이트 `0x00`/`0x01`입니다).

**포크 참고(수정 사항):** 위에서 설명한 사전 스케일링은 **2032µs 이하**의 값에만 적용되며, 이 값들은 `round(µs / 16)`인 *단일* 바이트로 인코딩됩니다. **2032µs를 초과**하는 값은 **사전 스케일링되지 않은 원시 마이크로초**로 LEB128 인코딩됩니다. 펌웨어는 첫 바이트의 연속 비트(continuation bit)로 두 체제를 구분합니다. 모든 IR 리드인 마크(예: 9000µs)는 원시 체제에 속하므로, "전부 16으로 나누기"는 바로 그 펄스들을 깨뜨립니다. 사전 스케일링을 적용하면 약 16배 짧게 전송되어, LED가 눈에 띄게 발광하더라도 수신기가 디코딩할 수 없게 됩니다. 원시 체제에서는 4500µs가 `94 23`으로, 9000µs가 `A8 46`으로 인코딩됩니다. 따라서 아래 예시 표는 2032µs 이하 체제만을 설명합니다. 구현은 `ocrustar.py`의 `leb128_encode`를 참고하세요.

**사전 스케일링 예시:**

| 원시 값 (µs) | ÷16 (반올림) | LEB128 |
|---|---|---|
| 560 | 35 | `0x23` |
| 1690 | 106 | `0x6A` |
| 4500 | 281 | `0x99 0x02` |
| 9000 | 563 | `0xB3 0x04` |
| 40000 | 2500 | `0xC4 0x13` |

*(마지막 세 행은 기존 이해를 바탕으로 한 저자의 원래 표입니다. 현재의 두 체제 방식에서는 2032µs를 초과하는 값이 위의 포크 참고에서 설명한 원시 인코딩을 사용합니다.)*

### 3단계: 허프만 코딩 (D226 전용)

D226 변형은 펄스 압축된 데이터 위에 허프만 압축 계층을 추가합니다. 프로토콜에서 가장 복잡한 부분입니다.

**트리 구축:**

1. 펄스 압축된 스트림에서 바이트 빈도를 셉니다
2. **최소 힙 우선순위 큐**를 사용해 허프만 트리를 구축합니다
3. 우선순위 큐는 `java.util.PriorityQueue`의 동점 처리 동작과 정확히 일치해야 합니다. 펌웨어가 이 클래스를 사용하는 Java/JNI 코드로 컴파일되었기 때문입니다

**직렬화 형식:**

```
[symbol_count_hi] [symbol_count_lo]    — number of unique symbols (2 bytes)
[sym0] [weight0_hi] [weight0_lo]       — symbol and its FREQUENCY (3 bytes each)
[sym1] [weight1_hi] [weight1_lo]
...
[pad_bits]                              — number of padding bits in last byte (1 byte)
[huffman_bitstream...]                  — the compressed data
```

**결정적인 세부 사항:** 심볼 테이블은 허프만 코드 길이가 아니라 **빈도 수**(원본 노드 가중치)를 저장합니다. 기기 펌웨어는 이 빈도를 사용해 디코딩용으로 동일한 허프만 트리를 재구성합니다. 이는 이례적입니다. 대부분의 허프만 구현은 코드 길이 또는 정규(canonical) 코드를 전송합니다. 심볼은 직렬화 시 값 기준 오름차순으로 정렬됩니다.

**호환성에서 이것이 중요한 이유**: 허프만 트리가 펌웨어가 기대하는 트리와 정확히 일치하지 않으면 압축 해제 결과가 쓰레기가 됩니다. 트리 모양은 우선순위 큐의 동점 처리 순서에 따라 달라지므로, Java `PriorityQueue` 에뮬레이션이 필수입니다.

### 4단계: 프레이밍

최종 인코딩된 페이로드(허프만 적용 후)는 USB 프레임으로 감싸집니다.

1. `FF FF FF FF` + 맹글링된 주파수(3바이트) + 맹글링된 길이(2바이트)를 앞에 붙입니다
2. 62바이트 청크로 나눕니다
3. 가득 찬 62바이트 청크마다 체크섬 바이트 1개를 추가합니다(프레임당 총 63바이트)
4. 마지막 청크(62바이트보다 짧은 경우)는 체크섬 없이 그대로 전송합니다

**체크섬 알고리즘:**

```python
def checksum(frame_62_bytes):
    s = sum(frame_62_bytes)
    raw = (s & 0xF0) | ((s >> 8) & 0x0F)
    return mangle(raw)
```

**바이트 맹글링**(주파수, 길이, 체크섬에 사용):

```python
def mangle(byte):
    # Reverse bits, then invert
    reversed = 0
    for i in range(8):
        reversed = (reversed << 1) | (byte & 1)
        byte >>= 1
    return (~reversed) & 0xFF
```

프레임은 벌크 USB 쓰기를 통해 2ms 간격으로 전송됩니다. APK는 2ms 주기의 `Timer`를 사용해 각 청크 쓰기를 예약합니다.

---

<a id="gotchas"></a>
## 주의할 함정

상당한 디버깅 시간을 잡아먹은, 겉으로는 드러나지 않는 함정들입니다.

### 1. ÷16 사전 스케일링

LEB128 인코딩은 모든 타이밍 값을 인코딩 전에 16으로 나눕니다. 이는 버그도 최적화도 아닙니다. 펌웨어가 수신 데이터를 해석하는 방식 자체가 그렇습니다. 기기 하드웨어는 내부적으로 16µs 틱으로 동작하므로, 사전 스케일링은 마이크로초를 기기 틱으로 변환합니다. 이를 빠뜨리면 IR 출력이 16배 느려져(그리고 완전히 동작하지 않게 됩니다). 기기는 오류를 내지 않습니다. 데이터를 조용히 수락하고 아무것도 만들어 내지 않습니다.

### 2. 사전 쌍 순서

가장 빈번한 펄스 쌍 두 개는 빈도가 아니라 전체 지속 시간(마크 + 스페이스) 기준으로 정렬됩니다. 더 짧은 쌍이 인덱스 `0x00`을, 더 긴 쌍이 `0x01`을 받습니다. 헤더에서는 **역순**으로 출력됩니다. pair1이 먼저, 그다음 pair0입니다. 이는 뒤바꾸기 쉬우며, 뒤바꾸면 모든 `0`이 잘못된 펄스 폭으로, 모든 `1`이 또 다른 잘못된 펄스 폭으로 디코딩되어, 반전된, 알아볼 수 없는 IR 신호가 됩니다.

### 3. Java PriorityQueue 동점 처리

두 허프만 노드의 가중치가 같을 때, `java.util.PriorityQueue`의 `siftUp`/`siftDown` 메서드가 어떤 노드가 어디로 갈지를 결정합니다. Python의 `heapq`는 이 동작과 일치하지 않습니다. 트리는 Java 구현을 충실히 이식한 것으로 구축해야 하며, 그렇지 않으면 결과 허프만 코드가 달라지고 기기가 쓰레기를 디코딩합니다.

### 4. LEB128의 0xFF 이스케이프

바이트 `0xFF`는 펄스 압축 형식에서 구분자로 사용됩니다(`FF FF FF`가 사전의 끝을 표시). LEB128 인코딩이 `0xFF` 바이트를 만들어 내면 `0xFE`로 교체해야 합니다. 단순한 충돌 회피 메커니즘입니다.

### 5. 주파수 인코딩 바이트 순서

반송 주파수는 `freq + 0x7FFFF`로 인코딩되어 3바이트로 나뉘지만, 바이트 순서는 단순한 빅 엔디언이 **아닙니다**. 순서는 `[bits 15:8]`, `[bits 23:16]`, `[bits 7:0]`으로, 중간 자릿수가 먼저 옵니다. 그런 다음 각 바이트가 맹글링됩니다.

### 6. 필수 FA ACK

일부 서드파티 구현([iodn/android-ir-blaster](https://github.com/iodn/android-ir-blaster) 포함)은 핸드셰이크 응답 후의 `FA FA FA FA` 확인 응답을 건너뜁니다. Ocrustar APK는 항상 이를 보냅니다. ACK를 생략하면 기기는 오류 없이 USB 쓰기를 수락하지만 IR LED를 절대 발광하지 않는 상태에 머물게 됩니다.

---

<a id="apk"></a>
## APK 디컴파일 심층 분석

다음 내용은 JADX 1.5.1로 `com.payne.okux.apk`(Ocrustar v6.2.9)를 디컴파일해 추출한 것입니다.

### 앱 아키텍처

Ocrustar 앱은 세 가지 IR 출력 경로를 지원합니다.

- **USB OTG** — ElkSmart USB 동글(이 문서의 초점). `com.esmart.ir.otg.UsbHostManager`와 `com.esmart.ir.IROTG`가 관리합니다.
- **BLE** — Bluetooth Low Energy IR 블래스터. `yc.bluetooth.androidble.ELKBLEManager`가 관리합니다.
- **내장 IR** — `ConsumerIrManager` 하드웨어 IR 송신기를 갖춘 휴대폰(예: 구형 Samsung, Xiaomi, Huawei). Android 내장 API를 사용합니다.

### 주요 소스 파일

| 디컴파일된 파일 | 용도 |
|---|---|
| `com.esmart.ir.otg.UsbHostManager` | USB 연결 수명 주기, 벌크 I/O, 인증 핸드셰이크, 학습 데이터 수신 |
| `com.esmart.ir.IROTG` | IR 송신/학습 API, WAVZip+허프만 전송 인코딩, 바이트 맹글링 |
| `com.esmart.ir.otg.b` (WAVZip.kt) | WAVZip 압축 — 쌍 중복 제거 + 가변 길이 인코딩 |
| `b.a`부터 `b.f`까지 (HufMZip.java) | 허프만 트리 빌더, 인코더, 사전, 비교자 |
| `a.a`와 `a.b` (IROTG.kt 내부) | 청크 단위 USB 전송용 타이머 작업 |
| `com.payne.okux.view.home.HomeActivityKotlin` | USB 기기 검증(VID/PID 화이트리스트) |
| `com.payne.okux.view.newlearn.KeyLearningActivity` | 학습 모드 UI + 테스트 재생 |
| `com.payne.okux.utils.ArrayUtils` | IR 타이밍 데이터용 byte↔int 배열 변환 |
| `com.payne.okux.model.enu.Magic` | BLE 프로토콜 매직 바이트 상수 |

### VID/PID 화이트리스트

지원되는 모든 ElkSmart 동글은 **VID = `0x045C`**를 사용합니다. 다음 PID가 `HomeActivityKotlin.getCheckInterface()`에 화이트리스트로 등록되어 있습니다.

| PID (hex) | PID (dec) | Label | Device Tag | 비고 |
|---|---|---|---|---|
| `0x02AA` | 682 | "old" | `"old"` | 주요 대상 — D226 (허프만) |
| `0x014A` | 330 | "old (229)" | `"old"` | 변형 |
| `0x0134` | 308 | "5s" | `"308"` | |
| `0x0195` | 405 | "4s" | `"405"` | |
| `0x0184` | 388 | "foreign trade" | `"388"` | 수출/해외 모델 |
| `0x0130` | 304 | "304" | `"304"` | |
| `0x0189` | 393 | "393" | `"393"` | |
| `0x018F` | 399 | "399" | `"393"` | 393과 태그 공유 |
| `0x0131` | 305 | "305" | `"305"` | |
| `0x0132` | 306 | "306" | `"306"` | |
| `0x0133` | 307 | "307" | `"307"` | |

VID `0x4348` / PID `0x55E0`은 명시적으로 **거부**됩니다(토스트 표시: "PID {pid}, 非合适设备" — 불법 기기).

### 전송 전 검증

앱은 인코딩 전에 IR 데이터를 검증합니다.

- 데이터 배열이 비어 있으면 안 됩니다
- 데이터 길이는 짝수여야 합니다(마크/스페이스 쌍)
- 전체 신호 지속 시간은 1,000,000µs(1초) 미만이어야 합니다
- 동시 전송은 허용되지 않습니다(`tempIndex`가 0이어야 함)

기본 반송 주파수: USB OTG는 `38000 Hz`, 내장 IR은 `68000 Hz`입니다.

### USB 호스트 관리자 구성

USB 호스트 관리자는 다음 파라미터로 초기화됩니다(`HomeActivityKotlin.initOTG()`에서).

```kotlin
UsbHostManager.Builder(applicationContext)
    .setIndentify("quandoo", "Android2AndroidAccessory1",
                   "showcasing android2android USB communication",
                   "0.1", "http://quandoo.de", "42")
    .setReadWriteRate(5)        // 190ms between read cycles
    .setNeedOrgReadData(true)
    .create()
```

"quandoo" 식별자는 데모/템플릿 프로젝트에서 남은 것으로, 프로토콜상 아무 용도가 없습니다. 읽기 버퍼: 16384바이트. 벌크 전송 타임아웃: 100ms. 최대 권한 재시도: 2회.

---

<a id="cloud"></a>
## 클라우드 IR 데이터베이스 (Kookong SDK)

Ocrustar 앱은 클라우드 IR 코드 라이브러리로 **Kookong(库控) SDK**를 사용합니다. Kookong은 중국의 주요 IR 데이터베이스 제공업체로, TV, 에어컨, 셋톱박스, 선풍기 등 수천 개 가전 브랜드와 모델의 코드를 보유하고 있습니다.

**APK에서 발견된 하드코딩된 자격 증명:**

| 자격 증명 | 값 | 출처 |
|---|---|---|
| Kookong API Key | `E5B72D808C79E3FB129D6C4EF3B22482` | `App.KooKongKey` |
| Native Encryption Key | `Kf9j8Si15EKM9h4u` | `libkksdk.so` |

**API 호스트:**

| 서비스 | URL | 용도 |
|---|---|---|
| Kookong SDK | `https://sdk2.kookong.com` | IR 코드 데이터베이스(브랜드, 모델, 리모컨) |
| ElkSmart API v4.1 | `https://api.elksmart.com/codeLibrary` | 사용자 계정, DIY 리모컨, OTA 업데이트 |
| ElkSmart API v2 | `https://elkapi.elksmart.com/codeLibrary` | 광고, DIY 키, UIR 업로드 |
| Legacy console | `http://console.elksmart.com` | 구형 백엔드 |
| Forum | `https://bbs.elksmart.com` | 사용자 커뮤니티 |
| Support chatbot | `https://www.chatbase.co/chatbot-iframe/VXIZRX-y6vE2sSB6kxwx2` | AI 지원 |
| Support email | `Alice@ELKsmart.com` | 직접 문의 |

### Kookong API 엔드포인트

모두 `https://sdk2.kookong.com` 아래에 있습니다.

| 엔드포인트 | 용도 |
|---|---|
| `/m/brands` | 카테고리별 가전 브랜드 목록 |
| `/m/models` | 브랜드의 리모컨 모델 목록 |
| `/m/remotes` | 리모컨 레이아웃 가져오기 |
| `/m/irs` | 여러 키의 IR 데이터 가져오기 |
| `/m/ir` | 단일 키의 IR 데이터 가져오기 |
| `/m/irsinglekey` | 단일 키 IR 코드 가져오기 |
| `/m/decodeir` | 원시 IR 신호를 프로토콜로 디코딩 |
| `/m/rctestkey` | 리모컨 매칭용 테스트 키 가져오기 |
| `/m/samekeyremotes` | 일치하는 키를 가진 리모컨 찾기 |
| `/m/filterrc` | 리모컨 필터링 |
| `/m/tvboxir` | 셋톱박스 IR 코드 |
| `/m/stb` | 셋톱박스 데이터베이스 |
| `/m/countrylist` | 지원 국가 |
| `/m/programguide` | TV 프로그램 가이드 |
| `/m/appver` | 앱 버전 확인 |

### ElkSmart 백엔드 엔드포인트

`https://api.elksmart.com/codeLibrary` 아래에 있습니다.

| 엔드포인트 | 인증 | 용도 |
|---|---|---|
| `/Oauth/login` | None | 휴대폰 로그인(SMS 코드) |
| `/Oauth/emailLogin` | None | 이메일 로그인 |
| `/Oauth/register` | None | 이메일 회원가입 |
| `/Oauth/sendPhoneSms` | None | SMS 인증 요청 |
| `/Oauth/sendEmailCode` | None | 이메일 인증 요청 |
| `/Oauth/getAllKeys` | None | 모든 DIY 키 정의 가져오기 |
| `/Oauth/getAppPoster` | None | 홍보 배너 가져오기 |
| `/app/learn/get` | Token | 사용자의 학습된 리모컨 가져오기 |
| `/app/learn/batchUpdate` | Token | 학습 데이터 일괄 업데이트 |
| `/app/learn/uirUpload` | None | UIR(학습된 IR 데이터) 업로드 |
| `/app/learn/deleteUserDiy` | Token | 사용자 DIY 리모컨 삭제 |
| `/app/version/checkUpdate` | None | 앱 업데이트 확인 |
| `/app/version/getAdData` | None | 광고 데이터 가져오기 |
| `/app/version/getModuleConfig` | None | 모듈 구성 가져오기 |

인증된 요청은 `GlobalData.getInstance().getUserInfo().token`에서 가져온 bearer 토큰을 사용합니다.

### 클라우드의 IR 데이터 형식

`UirUploadParam`이 사용하는 UIR(User IR) 업로드 형식:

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

IR 데이터는 마이크로초 단위 타이밍 값의 배열로 저장됩니다. `--send-raw`에서 사용하는 것과 같은 형식입니다.

### Kookong SDK 암호화

SDK는 `libkksdk.so`의 커스텀 JNI 함수를 사용해 API 페이로드를 암호화합니다. 네이티브 `enc2` 함수는 16바이트 키 `Kf9j8Si15EKM9h4u`를 사용하지만, 암호화 알고리즘은 커스텀 방식입니다(표준 AES 아님). 이를 깨려면 Ghidra나 IDA Pro로 ARM64 네이티브 라이브러리를 디컴파일해야 합니다.

---

<a id="ble"></a>
## BLE 프로토콜

Ocrustar 앱은 프로토콜을 단순화한 버전을 사용하는 Bluetooth Low Energy IR 블래스터도 지원합니다. BLE 경로는 다른 명령 토큰을 사용합니다.

| 명령 | 바이트 | 용도 |
|---|---|---|
| BLE Learn | `EC EC EC EC` | BLE로 학습 모드 진입 |
| BLE Stop Learn | `ED ED ED ED` | BLE로 학습 모드 중지 |

BLE 데이터 인코딩은 허프만 압축이 없는 단순화된 WAVZip을 사용합니다. 마크 값은 +2056만큼 바이어스된 뒤 16으로 나뉩니다. 스페이스 값은 16으로 나뉩니다. 마크에서는 `0xFF` 바이트가 `0xFE`가 되고, 스페이스에서는 `0x7F`가 `0x7E`가 됩니다.

**BLE 매직 상수**(`Magic` enum에서):

| Enum | Hex | 용도 |
|---|---|---|
| `IR_SINGLE_HEADER` | `0xFF` | 단일 키 IR 헤더 |
| `IR_SINGLE_DATA` | `0xF0` | 단일 키 IR 데이터 |
| `AIR_COND_WHOLE_HEADER` | `0xEF` | 에어컨 전체 프레임 헤더 |
| `TV_WHOLE_HEADER` | `0xDF` | TV 전체 프레임 헤더 |
| `IPTV_WHOLE_HEADER` | `0xCF` | IPTV 전체 프레임 헤더 |
| `TEMP_HUMIDITY_CMD` | `0xAA` | 온도/습도 센서 |
| `DIY_LEARN` | `0x73` | DIY 학습 모드 |
| `VERSION` | `0x76` | 펌웨어 버전 조회 |

---

<a id="bugs"></a>
## 15개 버전이 걸린 세 가지 버그

스크립트는 학습과 전송이 모두 올바르게 동작하기까지 15번의 반복을 거쳤습니다. v10 이후의 모든 버전은 핸드셰이크에 성공했고 기기가 모든 USB 전송에 ACK를 보냈지만, IR LED는 절대 발광하지 않았습니다. 펌웨어가 페이로드 데이터를 조용히 거부하고 있었던 것입니다.

### 버그 1 — LEB128 스케일링 버그("스피커 터짐" 효과)

**무슨 일이 있었나:** `4816`마이크로초 같은 IR 타이밍 값이 LEB128 형식으로 직접 인코딩되고 있었습니다.

**왜 실패했나:** 마이크로컨트롤러 펌웨어는 타이밍 데이터를 재구성할 때 수신한 모든 값에 자동으로 16을 곱합니다. 그래서 `4816`을 받아 16을 곱하면 `77,056µs`가 되는데, 이는 PWM 타이머를 오버플로시키는 불가능하게 긴 펄스입니다. 펌웨어는 오버플로를 확인하고, 신호가 유효하지 않다고 판단해 조용히 중단했습니다.

**수정:** 인코딩 전에 모든 값을 16으로 나눕니다(반올림 적용): `sv = int(v / 16.0 + 0.5)`

### 버그 2 — Java PriorityQueue 불일치("엉뚱한 억양")

**무슨 일이 있었나:** 허프만 압축은 바이트 빈도로 이진 트리를 구축합니다. 두 바이트의 빈도가 같을 때, 트리 구조는 어느 쪽이 왼쪽으로 가고 어느 쪽이 오른쪽으로 가는지에 따라 달라집니다. Python의 `heapq`와 Java의 `PriorityQueue`는 이 동점을 다르게 처리합니다.

**왜 실패했나:** Ocrustar 앱은 Java로 작성되었습니다. 그 허프만 트리는 특정한 sift-up/sift-down 알고리즘을 사용하는 `java.util.PriorityQueue`로 구축되었습니다. Python의 `heapq`는 다른 알고리즘을 사용합니다. 둘 다 유효한 허프만 트리를 만들지만, 펌웨어는 Java 형태의 트리로 디코딩하기를 기대합니다.

**수정:** Java `PriorityQueue`의 내부 동작 — 동일한 sift-up, sift-down, 동점 처리 — 을 완벽하게 재현한 커스텀 `JavaPriorityQueue` 클래스.

### 버그 3 — WAVZip 사전 뒤바뀜("반전된 패턴")

**무슨 일이 있었나:** WAVZip 압축은 가장 흔한 마크/스페이스 쌍 두 개를 찾아 약식 코드를 할당합니다. 초기 버전은 빈도순으로 정렬했습니다(가장 흔한 것 = `0`).

**왜 실패했나:** 펌웨어는 `0`이 항상 (전체 지속 시간 기준) *더 짧은* 쌍이고 `1`이 *더 긴* 쌍이기를 기대합니다. 더 긴 쌍이 우연히 더 빈번하면 할당이 뒤바뀌어, 반전된, 알아볼 수 없는 IR 신호가 생성됩니다.

**수정:** 빈도 상위 2개 쌍을 찾은 뒤, 전체 지속 시간 기준으로 엄격히 정렬합니다: `top2.sort(key=lambda x: x[0] + x[1])`

---

<a id="working-code"></a>
## 동작하는 코드

이 저장소의 도구는 `pyusb` 외에 다른 의존성이 없는 독립 실행형 Python 스크립트입니다.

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

전체 구현은 [`ocrustar.py`](ocrustar.py)를, 바이트 수준의 프로토콜 참조는 [`docs/PROTOCOL.md`](docs/PROTOCOL.md)를 참고하세요.

### Windows 설정 (Zadig)

1. IR 블래스터를 연결합니다
2. [Zadig](https://zadig.akeo.ie/)를 다운로드해 실행합니다
3. Options → List All Devices → **SMART**를 선택합니다
4. 대상 드라이버를 **WinUSB**로 설정 → **Replace Driver**를 클릭합니다
5. 장치 관리자에서 확인합니다. "SMART"가 노란색 삼각형 없이 범용 직렬 버스 장치 아래에 나타나야 합니다

<p align="center">
  <img src="images/zadig_windows.png" alt="Zadig WinUSB driver setup for SMART device" width="500">
  <br>
  <em>Zadig — SMART 기기를 선택하고 드라이버를 WinUSB로 교체하세요</em>
</p>

---

<a id="debugging"></a>
## 디버깅 및 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| "Device not found" | 잘못된 드라이버 또는 미연결 | Zadig로 WinUSB 설치 |
| 핸드셰이크 타임아웃 | 기기가 멈춘 상태 | 동글을 뽑았다 다시 꽂으세요(USB 전원 재시작) |
| 핸드셰이크는 되지만 IR 출력 없음 | 인코딩 버그 | 이 저장소의 코드를 사용하세요(세 가지 버그 모두 수정됨) |
| IR은 발광하지만 가전이 반응하지 않음 | 잘못된 주파수 또는 노이즈가 섞인 학습 데이터 | 리모컨에 더 가까이 대고 신호를 다시 학습하세요 |
| 간헐적인 핸드셰이크 실패 | FA ACK 누락 | 이 코드는 ACK를 올바르게 전송합니다 |
| 전송 후 `FF FF FF FF`(또는 `FA FA FA FA …`) | 성공 | 기기가 명령을 실행했음을 확인하는 것입니다 — EKX5S-T(PID `0x0132`)는 `FA` 형식을 사용합니다 |

### IR 출력 확인

휴대폰 카메라는 근적외선을 볼 수 있습니다. 카메라 앱을 열고 동글의 IR LED를 향한 뒤 신호를 전송해 보세요. LED에서 희미한 보라색/흰색 섬광이 보여야 합니다.

<p align="center">
  <img src="images/ir_led_flash.jpeg" alt="IR LED flash visible through phone camera" width="400">
  <br>
  <em>발광 중인 IR LED — 보라색 빛은 맨눈으로는 보이지 않지만 휴대폰 카메라에는 나타납니다</em>
</p>

---

<a id="quick-reference"></a>
## 프로토콜 빠른 참조

| 명령 | 바이트 | 방향 |
|---|---|---|
| Handshake init | `FC FC FC FC` | Host → Device |
| Handshake resp | `FC FC FC FC XX YY` | Device → Host |
| Handshake ACK | `FA FA FA FA` | Host → Device |
| IR transmit | `FF FF FF FF [freq×3] [len×2] [payload]` | Host → Device |
| IR transmit ACK | `FF FF FF FF` (EKX5S-T: `FA FA FA FA 22 01`) | Device → Host |
| Learn start | `FE FE FE FE` | Host → Device |
| Learn data | `FE FE FE FE [len×2] [raw]` | Device → Host |
| Learn stop | `FD FD FD FD` | Host → Device |
| Get serial | `FB FB FB FB` | Host → Device |

---

<a id="related-work"></a>
## 관련 작업

- **[deadboy18/Tiqiaa-USB-IR-Windows](https://github.com/deadboy18/Tiqiaa-USB-IR-Windows)** — 자매 프로젝트: Tiqiaa USB IR 블래스터(ZaZa Remote 앱 사용)를 위한 오픈소스 Python 드라이버. 같은 프로토콜 패밀리(D552 변형)이지만 다른 기기입니다. Ocrustar가 아닌 Tiqiaa 기기를 가지고 있다면 저 저장소를 사용하세요.

- **XenRE** — [Tiqiaa TView USB IR 트랜시버 리버스 엔지니어링](https://habr.com/ru/articles/494800/)(Habr, 2020) + [GitLab](https://gitlab.com/XenRE/tiqiaa-usb-ir). 이 기기 패밀리에 대한 기초 작업입니다. Wireshark 캡처와 네이티브 코드 분석으로 D552 변형 프로토콜을 상세히 다룹니다. 우리의 D226 분석은 같은 프로토콜 패밀리를 기반으로 하지만, 추가된 허프만 압축 계층과 D226이 도입한 세 가지 인코딩 버그를 문서화합니다.

- **Pawit Pornkitprasan** — [Tiqiaa USB IR Python](https://gitlab.com/pawitp/tiqiaa-usb-ir-py) + [Medium 글](https://pawitp.medium.com/analyzing-remote-control-code-with-tiqiaa-zazaremote-adaptor-2ca17bed89fe). Tiqiaa 변형을 위한 Python 구현.

- **todormanev/cclairmont** — [tiqiaa_lirc](https://github.com/todormanev/tiqiaa_lirc). Linux 통합을 위한 LIRC 유저스페이스 드라이버.

- **iodn/android-ir-blaster** — NeroTeam Security Labs의 [오픈소스 Android 앱](https://github.com/iodn/android-ir-blaster)으로, ElkSmart를 부분적으로 지원합니다(Dart/Flutter + Kotlin). PID `0x0131`을 지원하며, PID `0x02AA`는 감지는 되지만 전송이 실패합니다(여기 문서화된 것과 같은 세 가지 버그).

### 발견된 프로토콜 차이점 (iodn vs Ocrustar APK)

개발 과정에서 iodn/android-ir-blaster 구현을 Ocrustar APK 소스와 비교했고, 다음과 같은 차이를 발견했습니다.

| 항목 | Ocrustar APK | iodn 구현 |
|---|---|---|
| Auth ACK | 식별 후 `FA FA FA FA` 전송 | ACK를 전송하지 않음 |
| Huffman padding byte | 패딩 개수(8 - 나머지)를 기록 | 나머지(길이 % 8)를 기록 |
| Pair sorting | 상위 2개 쌍을 전체 지속 시간으로 정렬 | 지속 시간 정렬 없음, 빈도순만 |
| Background reader | 연속 읽기 스레드 실행 | 백그라운드 리더 없음 |

---

<a id="versions"></a>
## 버전 기록

| 버전 | 변경 사항 | 결과 |
|---|---|---|
| v1–v9 | 잘못된 VID(`0x10C4` Silicon Labs), 추측한 프로토콜 | 기기를 찾지 못함 |
| v10 | APK 디컴파일로 올바른 VID 확보, 전체 프로토콜 | 핸드셰이크 동작, 전송은 무반응 |
| v11 | 허프만 사전 수정(코드 길이가 아닌 빈도) | 여전히 무반응 |
| v12 | iodn 구현 이식, FA ACK 제거 | 여전히 무반응, 간헐적 핸드셰이크 실패 |
| v13 | FA ACK 복원, 학습 모드 테스트 | 학습 동작, 전송은 여전히 무반응 |
| v14 | 허프만 패딩 바이트 수정 | 여전히 무반응 |
| v15 | ÷16 LEB128 스케일링 + Java PQ 에뮬레이션 + 지속 시간 정렬 WAVZip 쌍 | **학습과 전송 모두 동작** |

---

<a id="repo-structure"></a>
## 저장소 구조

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

`mvc-split` 브랜치에서는 웹 리모컨이 `ir_model.py`, `ir_views.py`, `ir_handlers.py`, `ir_gui.py`, `style.css`, `app.js`, `sakuga.js`로 나뉘어 있으며, `.github/workflows/build-windows.yml`이 Windows EXE를 빌드합니다.
---

<a id="fork-additions"></a>
## 포크 추가 사항: 웹 리모컨 및 Windows 앱

위 내용은 원본 리버스 엔지니어링 문서와 드라이버입니다. 이 포크는 드라이버 위에 두 가지를 추가합니다. 동글이 연결된 PC를 휴대폰으로 제어하는 IR 허브로 바꿔 주는 **웹 리모컨**과, 전체를 단일 EXE로 패키징한 **Windows 데스크톱 앱**입니다.

<a id="web-remote"></a>
### 웹 리모컨

`web_remote.py`는 Python 표준 라이브러리만으로 작성된 작은 웹 서버입니다(드라이버 서브프로세스만이 `pyusb`를 필요로 합니다). LAN에 바인딩하고 모바일 웹 UI를 제공합니다.

```bash
python web_remote.py            # desktop control window (GUI) + web server
python web_remote.py --no-gui   # console server only
python web_remote.py --set-password   # set the web login password (CLI)
python web_remote.py --clear-password # remove it
```

**기능**

- **이름이 있는 여러 개의 리모컨**, 각각 순서가 있는 버튼 목록을 가집니다. 버튼은 실제 리모컨으로 *학습*합니다(휴대폰이 PC에 학습 모드 진입을 지시하면, 리모컨을 향하고 버튼을 누릅니다). 원시 타이밍으로 저장됩니다.
- **탭하여 전송**, 정직한 피드백과 함께: 전송은 동글이 확인해 줄 때만 성공으로 보고됩니다(`FF FF FF FF` / `FA FA FA FA` 전송 ACK — [IR 전송](#protocol) 아래의 포크 참고 참고).
- **스마트 홈 그룹화** — "홈"을 만들고 리모컨을 할당합니다. 리모컨은 한 번에 최대 하나의 홈에만 속할 수 있습니다.
- **매크로** — 단계들로 이루어진 이름 있는 시퀀스(어떤 리모컨의 어떤 버튼이든 전송, 또는 0.5–600초 대기)이며, 순서대로 실행되고 실패한 단계에서 멈춥니다.
- **스케줄** — 정해진 시간에 버튼이나 매크로 전체를 실행합니다. 한 번(명시적 날짜 지정; 과거 날짜/시간은 거부됨), 매일, 또는 사용자 지정 요일. 스케줄은 서버가 실행 중일 때만 동작합니다.
- **실시간 USB 상태** — UI가 3초마다 동글 존재 여부를 폴링하고(VID `045C`, 알려진 PID) 연결됨 / 연결 안 됨 배지를 표시합니다.
- **다크 / 라이트 테마**, 반응형 레이아웃, 생성된 아이콘을 갖춘 설치 가능한 **PWA**(iPhone/Android에서 홈 화면에 추가).
- **전송 효과** — 전송이 성공하면 탭한 버튼에서 빛이 터져 나옵니다. [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx)가 그립니다(`sakuga.js`로 번들, MIT).
- **설정 가능한 포트**(기본값 `8765`) — 후보 포트는 저장 전에 테스트 바인딩되며, 서버는 저장된 포트가 점유되어 있으면 조용히 실패하는 대신 시작을 거부합니다.

**데이터**는 스크립트 옆(또는 EXE 옆)의 단일 `remotes.json`에 저장됩니다. 리모컨, 홈, 매크로, 스케줄, 설정이 들어 있습니다. 쓰기는 잠금 하에서 원자적으로(임시 파일 + 교체) 이루어지며, 파일은 로드 시 스키마 검증을 거칩니다. 손상된 파일은 서버를 중단시키는 대신 `remotes.json.bad`로 백업됩니다.

**코드 레이아웃** — `main` 브랜치에서 웹 리모컨은 원본 단일 파일입니다. `mvc-split` 브랜치는 역할별로 나눕니다.

| 파일 | 역할 |
|---|---|
| `web_remote.py` | 진입점(GUI / 콘솔 / CLI 디스패치) |
| `ir_model.py` | 데이터, 검증, 드라이버 호출, 매크로, 스케줄러, 보안 |
| `ir_views.py` | HTML 페이지, 매니페스트, 서비스 워커, 아이콘 |
| `ir_handlers.py` | HTTP 핸들러와 API 엔드포인트 |
| `ir_gui.py` | 데스크톱 제어 창(tkinter) |
| `style.css` / `app.js` | 웹 UI 스타일링과 로직 |
| `sakuga.js` | Sakuga VFX 코어(서드파티, MIT) |

<a id="windows-app"></a>
### Windows 앱 (EXE)

`mvc-split` 브랜치는 GitHub Actions(`.github/workflows/build-windows.yml`, PyInstaller)로 단일 파일 Windows 앱 `IRWebRemote.exe`(약 14 MB)를 빌드합니다. 저장소의 **Releases** 페이지(태그 `exe-thu-nghiem`)에서 다운로드하고, 쓰기 가능한 폴더에 넣어 더블 클릭하세요.

제어 창은 실시간 USB 상태, **드라이버/libusb 진단** 버튼(*시스템* Python으로 단계별로 확인합니다: Python → pyusb → libusb 백엔드 → 동글), 서버 시작/중지 버튼, "웹 UI 열기" 버튼, 비밀번호 설정/변경 대화상자, 그리고 **VI / EN 언어 전환**을 제공합니다. 데이터(`remotes.json`)는 EXE가 있는 폴더에서 읽고 그 폴더에 쓰므로, 학습한 버튼, 포트, 비밀번호를 유지하려면 기존 `remotes.json`을 그 옆에 두세요.

알아 둘 만한 패키징 세부 사항 두 가지:

- **PC에는 여전히 Python이 필요합니다**(`pyusb` + `libusb-package` 포함) — 설계상 드라이버는 항상 시스템 Python에서 실행됩니다. EXE는 제어판이자 웹 서버입니다.
- **번들된 드라이버는 사용 전에 추출됩니다.** EXE에는 `ocrustar.py`가 들어 있지만, PyInstaller의 임시 추출 폴더(`_MEIPASS`) *안에서* 실행되지는 않습니다. 그 폴더에는 번들 자체의 Python 3.12 확장 모듈(예: `_ctypes.pyd`)도 들어 있습니다. 시스템 Python(테스트 기기에서는 3.15)은 스크립트의 폴더를 `sys.path`의 맨 앞에 두기 때문에 3.12용 `_ctypes`를 로드하고 `ImportError: Module use of python312.dll conflicts with this version of Python.` 오류로 죽습니다. 대신 EXE는 시작 시 드라이버를 EXE 옆의 `.ir_driver` 폴더로 복사하고 그 복사본을 실행합니다. EXE는 서명되지 않았으므로, Windows SmartScreen이 첫 실행 시 경고합니다("추가 정보" → "실행").

<a id="security"></a>
### 보안 참고 사항

웹 리모컨은 LAN에서 수신 대기합니다. 그 이상으로 노출하기 전에:

- **로그인 비밀번호를 설정하세요**(GUI, 웹 UI의 설정 → 고급, 또는 위의 CLI). 비밀번호는 PBKDF2 해시로만 저장됩니다. 세션은 HMAC으로 서명된 쿠키이며 비밀번호가 바뀌면 무효화되고, 로그인 실패가 반복되면 출발지 IP가 5분간 잠깁니다. 선택적 액세스 토큰도 지원됩니다.
- **가능하면 웹 리모컨을 인터넷으로 포트 포워딩하지 마세요** — 비밀번호가 있어도 평문 HTTP입니다. 대신 외부에서 접근할 때는 Tailscale이나 WireGuard를 사용하세요.
- 비밀번호/토큰이 없으면 네트워크상의 누구나 학습된 IR 명령을 실행하거나 리모컨을 편집/삭제할 수 있습니다. 셸을 얻을 수는 없습니다. 서버는 고정된 인자 목록으로만 드라이버를 실행합니다.

<a id="driver-changes"></a>
### 드라이버 변경 사항

원본 `ocrustar.py` 위에 가한, 작고 의도적인 변경 사항:

- **전송 ACK:** EKX5S-T(PID `0x0132`)는 전송이 성공하면 `FF FF FF FF`가 아니라 `FA FA FA FA 22 01`로 응답합니다. `transmit()`는 두 형식 모두를 수락하고, 모든 프레임 쓰기를 검증하며, `True`/`False`를 반환하고, 전송이 확인되지 않으면 CLI가 코드 `2`로 종료합니다.
- **LEB128 문서를 수정**해 코드가 실제로 구현하는 두 체제 방식을 반영했습니다([2단계](#encoding) 아래의 포크 참고 참고).
- **추가 테스트:** EKX5S-T(USB-C, VID `0x045C` / PID `0x0132`, ELKSMART의 "Smart IR Blaster") — 코드 변경 없이 핸드셰이크, 학습, 전송이 모두 동작합니다.


<a id="license"></a>
## 라이선스

MIT — [LICENSE](LICENSE)를 참고하세요.

포크 추가 사항(웹 리모컨, Windows GUI 앱, 위에 설명한 드라이버 변경)은 © anhtaidesu이며 MIT License로 공개됩니다. 웹 UI는 [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx)(`sakuga.js`)를 번들합니다 — © 2026 Justin Finkelman, MIT License.

이 프로젝트는 상호운용성을 목적으로 한 독립적인 리버스 엔지니어링 작업입니다. Ocrustar, ElkSmart, Kookong, Tiqiaa 또는 어떤 기기 제조사와도 제휴 관계가 없습니다.
