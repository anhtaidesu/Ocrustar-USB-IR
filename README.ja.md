# Ocrustar USB IR ブラスターのリバースエンジニアリング

**Ocrustar Smart IR Blaster（VID `045C` / PID `02AA`）のプロトコル完全解析とオープンソースドライバ**

<p align="center">
  <img src="images/device_photo.png" alt="Ocrustar USB IR Blaster" width="400">
  <br>
  <em>Ocrustar USB IR ブラスター ― 驚くほど複雑なプロトコルを話す、6ドルのドングル</em>
</p>

> **フォーク注記:** このリポジトリは [anhtaidesu](https://github.com/anhtaidesu) のフォークです。以下のリバースエンジニアリング解説とドライバは **deadboy18** によるもので、**「フォーク注記」** と明記した小さな修正を除き、そのまま保持しています。本フォークの追加要素は、**Webリモコン**（スマートフォンからドングルを操作）、**Windowsデスクトップアプリ（EXE）**、および **EKX5S-T（PID `0132`）** バリアントのテスト／サポートです ― [フォークでの追加機能](#fork-additions) を参照してください。
>
> **Languages:** [Tiếng Việt](README.md) · [English](README.en.md) · **日本語** · [中文](README.zh.md) · [한국어](README.ko.md)

---

## 目次

- [背景](#background)
- [ハードウェア](#hardware)
- [リバースエンジニアリングのアプローチ](#reverse-engineering)
- [プロトコル仕様](#protocol)
- [エンコードパイプライン](#encoding)
- [落とし穴](#gotchas)
- [APK逆コンパイルの深掘り](#apk)
- [クラウドIRデータベース（Kookong SDK）](#cloud)
- [BLEプロトコル](#ble)
- [修正に15バージョンを要した3つのバグ](#bugs)
- [動作するコード](#working-code)
- [デバッグとトラブルシューティング](#debugging)
- [プロトコル・クイックリファレンス](#quick-reference)
- [関連プロジェクト](#related-work)
- [バージョン履歴](#versions)
- [リポジトリ構成](#repo-structure)
- [フォークでの追加機能：WebリモコンとWindowsアプリ](#fork-additions)
  - [Webリモコン](#web-remote)
  - [Windowsアプリ（EXE）](#windows-app)
  - [セキュリティに関する注意](#security)
  - [ドライバの変更点](#driver-changes)
- [ライセンス](#license)

---

<a id="background"></a>
## 背景

公式アプリは **Ocrustar**（[Google Play](https://play.google.com/store/apps/details?id=com.payne.okux&hl=en) · [App Store](https://apps.apple.com/my/app/ocrustar/id1544017376) · [APKPure](https://apkpure.com/ocrustar-remote-control/com.payne.okux)）で、パッケージ名は `com.payne.okux`、ElkSmart IR SDK（`com.esmart.ir`）の上に構築されています。

これらのデバイスは、ElkSmart、ZaZa Remote、Tiqiaa TView、ROCK IR など、多くの名前で現れる設計のリブランド品です。いずれも共通のチップセットとプロトコルファミリーを共有しますが、具体的なエンコードの詳細はハードウェアのリビジョンによって異なります。ここで扱うデバイスはハンドシェイク時に **D226** と名乗り、ハフマン圧縮を含む特に興味深いエンコードパイプラインを使用します ― 旧型の D552 バリアントよりも複雑です。

広く販売されているにもかかわらず、この USB プロトコルには**公式ドキュメントが一切存在しません**。ベンダーの Android アプリ以外でこのデバイスを制御する唯一の方法は、プロトコルをゼロからリバースエンジニアリングすることです。それがこのプロジェクトの記録です。

### なぜやるのか？

- **スマートホーム自動化**: Raspberry Pi、サーバー、スクリプトから IR コマンドを送信する
- **スマートフォン不要**: どのコンピュータからでもテレビ／エアコン／サウンドバーを制御する
- **バッチ処理**: 複雑な IR マクロをスクリプト化する（例：「真夜中にすべてオフ」）
- **保存**: Ocrustar アプリはいつ Play Store から消えてもおかしくありません ― しかも、いつまで存続するか分からない中国のクラウドサーバーに依存しています

---

<a id="hardware"></a>
## ハードウェア

| 項目 | 値 |
|---|---|
| USB VID | `0x045C`（Renesas/NEC ― デバイスが流用） |
| USB PID | `0x02AA` |
| USB クラス | ベンダー固有（0xFF） |
| エンドポイント | Bulk IN（`0x81`）×1、Bulk OUT（`0x01`）×1 |
| 最大パケットサイズ | 64 バイト |
| キャリア周波数 | 設定可能、通常 38 kHz |
| 形状 | 約 15 × 10 × 5 mm、USB-A プラグ |
| チップセット | 刻印なし SoC、ARM ベース |
| Windows デバイス名 | `SMART`（製造元: `SMTCTL`） |

このデバイスは、ベンダー固有のバルクエンドポイントを持つ標準的な USB デバイスとして認識されます。HID インターフェースも標準 IR クラスもなく、すべてが独自仕様です。

```
InstanceId   : USB\VID_045C&PID_02AA\5&33432EA&0&6
FriendlyName : SMART
Manufacturer : SMTCTL
Status       : OK
```

**本フォークで追加テスト済み:** **EKX5S-T**（USB-C 版）― VID `0x045C` / PID `0x0132`、Windows デバイス名 `Smart IR Blaster`（製造元: `ELKSMART`）。同じプロトコルファミリーです。送信 ACK については [IR送信](#protocol) のフォーク注記を参照してください。

---

<a id="reverse-engineering"></a>
## リバースエンジニアリングのアプローチ

リバースエンジニアリングは、外側から内側へと進む階層的な戦略に沿って行われました。

### ステップ1：USBディスクリプタの解析

最初のステップは、単にデバイスを接続し、`lsusb -v`（Linux）と USBDeview（Windows）で USB ディスクリプタを読み取ることでした。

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

主な観察点：バルクエンドポイント（インタラプト／HID ではない）、最大パケット 64 バイト、そして VID `045C`（実際には Renesas/NEC に登録されている VID で、デバイスが流用しています）。PID `02AA` は後のハンドシェイクで重要になります ― ファームウェアは自身の PID を識別トークンとしてそのまま返してくるのです。

### ステップ2：APKの逆コンパイル

Ocrustar の Android アプリ（`com.payne.okux` v6.2.9）を **JADX 1.5.1** で逆コンパイルしました。このアプリは ElkSmart IR SDK（`com.esmart.ir`）を包む Java/Kotlin ラッパーです。主な発見は次のとおりです。

**Java 層** ― `UsbHostManager` クラスが USB 通信を管理します。コードは認証ステートマシンに `CommunicationRunnable` を使い、プロトコルの各フェーズに明確なマーカーがあります。コード内に残されていたデバッグログ文は、トラフィックを一切キャプチャする前に、コマンド構造とパラメータの順序を確認するうえで非常に役立ちました。

**IROTG クラス** ― IR エンコードの中核ロジックは `com.esmart.ir.IROTG` にあり、WAVZip＋ハフマンの送信パイプラインと `~reverseBits(value)` によるバイト変換を担います。逆コンパイルされた `a(byte)` メソッドは、この変換関数を理解するためのロゼッタストーンでした。

**WAVZip エンコーダ** ― `com.esmart.ir.otg.b` にあるこの Kotlin ファイルが、パルスペアの辞書圧縮を実装しています。コンパレータクラス `com.esmart.ir.otg.c` から重要なソート挙動が判明しました：ペアは出現頻度ではなく、合計持続時間でソートされます。

**ハフマンエンコーダ** ― HufMZip パッケージの `b.a` から `b.f` に分散しています。ツリービルダーでの `PriorityQueue<e>` の使用こそが、Python の `heapq` では正しいツリーが得られない理由を説明する鍵となる発見でした。

### ステップ3：ネイティブライブラリの解析

`libelksmart.so` / `libkksdk.so`（ARM、32ビット）ライブラリを **Ghidra** に読み込んで静的解析を行いました。特定された重要な関数は次のとおりです。

1. **パルス圧縮** ― 生の IR タイミング配列を受け取り、最も頻度の高い2つのパルスペアを辞書エントリとして抽出して圧縮する関数
2. **LEB128 エンコーダ** ― 可変長整数エンコード。ただし重要なひねりがあります：すべての値がエンコード前に16で割られます（どこにも文書化されていないプリスケーリング工程）
3. **ハフマンエンコーダ** ― 優先度付きキューを使う本格的なハフマン木構築器で、圧縮されたパルスストリームに適用されます
4. **バイト変換** ― プロトコルの全バイトは、送信前にビット反転され、さらに反転（NOT）されます
5. **チェックサム** ― 62バイトのフレームごとに適用される固有のチェックサムアルゴリズム

Kookong SDK のネイティブライブラリ（`libkksdk.so`）には、API ペイロードの暗号化に使う16バイトの暗号鍵 `Kf9j8Si15EKM9h4u` も含まれていましたが、暗号化アルゴリズム自体は独自仕様です（標準 AES ではありません）。

### ステップ4：トラフィックキャプチャと相関付け

静的解析でプロトコルが部分的に理解できたところで、**Wireshark** と USBPcap プラグイン（Windows）、および `usbmon`（Linux）を使って USB トラフィックをキャプチャしました。既知の IR 信号（予測可能なビットパターンを持つ NEC プロトコルのコマンド）をアプリから送信し、得られた USB パケットを期待されるエンコード出力と突き合わせました。

このステップでエンコードの全段階が確認され、周波数エンコードやペイロード長フィールドを含む正確なフレーム形式が明らかになりました。

**Windows で USBPcap をセットアップする：**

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
## プロトコル仕様

### USBトランスポート層

すべての通信は、エンドポイント `0x01`（OUT、ホスト→デバイス）と `0x81`（IN、デバイス→ホスト）のバルク転送で行われます。最大転送サイズは64バイトです。

大きなペイロードは63バイトのフレームに分割されます：62バイトのデータ＋1バイトのチェックサムです。最後の断片はそれより短くなることがあり、その場合はチェックサムを省略します。

### ハンドシェイクシーケンス

すべてのセッションは3ステップのハンドシェイクから始まります：

```
Host  →  Device:   FC FC FC FC          (4 bytes: "hello")
Device →  Host:    FC FC FC FC XX YY    (6 bytes: "hello + device type")
Host  →  Device:   FA FA FA FA          (4 bytes: "acknowledged")
```

デバイス応答の `XX YY` バイトがハードウェアバリアントを識別します：

| XX | YY | デバイス種別 | エンコード |
|---|---|---|---|
| `0x02` | `0xAA` | D226 / D571 | パルス圧縮＋ハフマン |
| `0x70` | `0x01` | D552 | パルス圧縮のみ |

D226 はより新しく、一般的なバリアントです。D552 はハフマン段階を省略する旧リビジョンです。

**重要**: ハンドシェイクは約1秒以内に完了しなければなりません。デバイスが `FC FC FC FC` に200ms以内に応答しない場合は、最大3回まで再試行してください。最初の試行前に USB エンドポイントをフラッシュしておくと、古いデータがハンドシェイクを混乱させるのを防げます。

`FA FA FA FA` の確認応答は**必須**です。これを省略すると（一部のサードパーティ実装がそうしています）、デバイスは送信コマンドを受け付けても無視する、準備未完了の状態のままになります。

### デバイス識別

ハンドシェイク応答のバイト `XX YY` は USB PID に対応します（`02 AA` → `0x02AA`）。これは偶然ではありません ― ファームウェアが自身の PID を識別トークンとして返しているのです。

応答の先頭4バイトが `FC FC FC FC` ではなく `FA FA FA FA` の場合、バイト4–5にはデバイス種別ではなくファームウェアバージョンのデータが含まれます。

### IR送信

ハンドシェイク後、IR 信号は固定ヘッダ付きのエンコード済みペイロードとして送信されます：

```
FF FF FF FF [freq_hi] [freq_mid] [freq_lo] [len_hi] [len_lo] [payload...]
```

- **`FF FF FF FF`** ― プリアンブル（4バイト）
- **周波数** ― 3バイト、変換済み。`(carrier_hz + 0x7FFFF)` としてエンコードされ、`[bits 15:8] [bits 23:16] [bits 7:0]` の順に分割されます
- **ペイロード長** ― 2バイト、変換済み、ビッグエンディアン
- **ペイロード** ― エンコードされた IR 信号（[エンコードパイプライン](#encoding) を参照）

ヘッダ内の各バイト（周波数フィールドと長さフィールド）は**変換**されます：ビット反転のうえビット反転（NOT）です。

デバイスは成功時に `FF FF FF FF` を応答します（プリアンブルを ACK としてエコーします）。

**フォーク注記:** EKX5S-T（PID `0x0132`）は、送信成功後に代わりに `FA FA FA FA 22 01` を返します。本フォークのドライバは、送信 ACK として `FF FF FF FF` と `FA FA FA FA` の**どちらも**受け付けます。

### IR学習

学習モードでは、物理リモコンからの IR 信号を取り込みます：

```
Host  →  Device:   FE FE FE FE          ("start learning")
Device →  Host:    FE FE FE FE [len_hi] [len_lo] [raw_data...]
Host  →  Device:   FD FD FD FD          ("stop learning")
```

デバイスは IR 信号を検出すると応答します。`len` フィールドは、続く生データの総バイト数を示します。データは複数の USB 転送に分かれて届くことがあるため、`len` バイト集まるまで蓄積してください。

生データのデコード方法：

1. `b < 0xFF` の各バイト `b` について：タイミング値 = `b × 16 + carry`
2. `b == 0xFF` の各バイト `b` について：`carry += 0xFF0`（4080µs のオーバーフローマーカー）を蓄積

これにより、マイクロ秒単位のタイミング値の配列（マーク／スペース交互）が得られます。キャリー機構により、4064µs（254 × 16）より大きな値もエンコードできます。

### シリアル番号の取得

デバイスのシリアル番号は次のコマンドで取得できます：

```
Host  →  Device:   FB FB FB FB
Device →  Host:    FB FB FB FB [serial_data...]
```

応答がちょうど15バイトの場合、シリアルは次のようにデコードされます：6文字の ASCII 文字（バイト4–9）、続いて3つの整数値（バイト10–12）、1文字の ASCII 文字（バイト13）、1つの整数（バイト14）を連結した文字列です。

---

<a id="encoding"></a>
## エンコードパイプライン

ここがプロトコルの核心であり、リバースエンジニアリングの労力の大半が費やされた場所です。このパイプラインは、生の IR タイミング値（マイクロ秒）の配列を、デバイスが期待する圧縮ペイロードへ変換します。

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

### ステージ1：パルス圧縮（WAVZip）

「WAVZip」という名前は、逆コンパイルされたクラス名 `com.esmart.ir.otg.b`（WAVZip.kt）に由来します。IR 信号は非常に反復的です ― 典型的な NEC コマンドには約34個のパルスペアがありますが、実際に使われる（マーク、スペース）の持続時間の組み合わせは2–3種類だけです。エンコーダはこれを利用します：

1. **頻度を数える** ― 各 `(mark, space)` ペアの出現回数を集計する
2. **上位2つを抽出** ― 最も頻度の高い2ペアを取る
3. **持続時間でソート** ― 短い方のペアがインデックス `0x00`、長い方が `0x01` になる（マーク＋スペースの合計でソート）
4. **辞書ヘッダを構築** ― 2つの参照ペアを出力する（LEB128 エンコード）
5. **信号をエンコード** ― 一致するペアを `0x00` または `0x01` に置き換え、一致しないペアはインラインでエンコードする

出力形式：

```
[pair1_mark] [pair1_space] [pair0_mark] [pair0_space] FF FF FF [encoded_pulses...]
```

**直感に反する順序**に注意してください：pair1（インデックス `0x01`、長い方のペア）がヘッダの先に、続いて pair0（インデックス `0x00`、短い方のペア）が出力されます。`FF FF FF` のセパレータが辞書の終わりを示します。

**例** ― 560µs/560µs（短）と 560µs/1690µs（長）のペアを持つ NEC 信号：

```
Dictionary: pair1=(560,1690), pair0=(560,560)
Header: LEB128(560) LEB128(1690) LEB128(560) LEB128(560) FF FF FF
Body: 00 00 00 ... 01 01 ... (0x00 for short pair, 0x01 for long pair)
```

### ステージ2：÷16プリスケーリング付きLEB128

個々のタイミング値は [LEB128](https://en.wikipedia.org/wiki/LEB128)（Little-Endian Base 128）という可変長整数エンコードで符号化されます。ただし、コードだけでは分かりにくい**重要なプリスケーリング工程**があります：

```
encoded_value = LEB128( round(raw_microseconds / 16) )
```

すべてのタイミング値は、LEB128 エンコードの前に **16で割られます**（四捨五入）。このプリスケーリングこそが、マイクロ秒精度のタイミングをデバイスが期待するバイト範囲へ写像します。デバイスのハードウェアは内部的に16µsティックで動作するため、プリスケーリングはマイクロ秒をデバイティックへ変換するのです。この工程を欠くと、エンコード値は16倍大きくなり、デバイスはペイロードを黙って拒否します。

LEB128 エンコード自体は次のとおりです：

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

特殊ケース：1以下の値はプリスケーリングなしでそのまま出力されます（これらはタイミング値ではなく、辞書インデックスのバイト `0x00`/`0x01` です）。

**フォーク注記（訂正）:** 上記のプリスケーリングが適用されるのは **2032µs 以下** の値のみであり、`round(µs / 16)` として*単一バイト*にエンコードされます。**2032µs を超える**値は、**プリスケーリングされない生のマイクロ秒**から LEB128 エンコードされます ― ファームウェアは最初のバイトの継続ビットによって、この2つの方式を判別します。すべての IR リードインマーク（例：9000µs）は生の方式に該当するため、「すべてを16で割る」やり方では、まさにそれらのパルスが壊れてしまいます。プリスケーリングすると約16分の1の短さで送信され、LED は目に見えて発光しても、受信側はデコードできません。生の方式では、4500µs は `94 23`、9000µs は `A8 46` とエンコードされます。したがって、以下の例の表は 2032µs 以下の方式のみを説明するものです。実装については `ocrustar.py` の `leb128_encode` を参照してください。

**プリスケーリングの例：**

| 生の値 (µs) | ÷16（四捨五入） | LEB128 |
|---|---|---|
| 560 | 35 | `0x23` |
| 1690 | 106 | `0x6A` |
| 4500 | 281 | `0x99 0x02` |
| 9000 | 563 | `0xB3 0x04` |
| 40000 | 2500 | `0xC4 0x13` |

*（最後の3行は、旧来の理解に基づく著者の元の表です。現在の2方式スキームでは、2032µs を超える値は上記のフォーク注記で説明した生のエンコードを使用します。）*

### ステージ3：ハフマン符号化（D226のみ）

D226 バリアントは、パルス圧縮されたデータの上にハフマン圧縮層を追加します。これがプロトコルで最も複雑な部分です。

**ツリーの構築：**

1. パルス圧縮ストリーム内のバイト頻度を数える
2. **最小ヒープ優先度付きキュー**を使ってハフマン木を構築する
3. 優先度付きキューは `java.util.PriorityQueue` の同点時の処理を正確に再現しなければなりません ― ファームウェアはこのクラスを使う Java/JNI コードからコンパイルされたものです

**シリアル化形式：**

```
[symbol_count_hi] [symbol_count_lo]    — number of unique symbols (2 bytes)
[sym0] [weight0_hi] [weight0_lo]       — symbol and its FREQUENCY (3 bytes each)
[sym1] [weight1_hi] [weight1_lo]
...
[pad_bits]                              — number of padding bits in last byte (1 byte)
[huffman_bitstream...]                  — the compressed data
```

**重要な詳細：** シンボルテーブルに格納されるのは、ハフマン符号長ではなく、**頻度カウント**（元のノードの重み）です。デバイスのファームウェアはこれらの頻度を使って、デコード用に同一のハフマン木を再構築します。これは通常とは異なります ― 多くのハフマン実装は符号長や正規符号を送信します。シンボルはシリアル化の際、値の昇順にソートされます。

**互換性において重要な理由**：ハフマン木がファームウェアの期待するツリーと正確に一致しないと、展開結果はゴミになります。ツリーの形は優先度付きキューでの同点時の処理順序に依存するため、Java の `PriorityQueue` の再現が不可欠なのです。

### ステージ4：フレーミング

最終的なエンコード済みペイロード（ハフマン後）は、USB フレームに包まれます：

1. `FF FF FF FF` ＋変換済み周波数（3バイト）＋変換済み長さ（2バイト）を先頭に付ける
2. 62バイトのチャンクに分割する
3. 満杯の62バイトチャンクごとに、チェックサム1バイトを付加する（合計：1フレーム63バイト）
4. 最後のチャンク（62バイト未満の場合）は、チェックサムなしでそのまま送信する

**チェックサムアルゴリズム：**

```python
def checksum(frame_62_bytes):
    s = sum(frame_62_bytes)
    raw = (s & 0xF0) | ((s >> 8) & 0x0F)
    return mangle(raw)
```

**バイト変換**（周波数、長さ、チェックサムに使用）：

```python
def mangle(byte):
    # Reverse bits, then invert
    reversed = 0
    for i in range(8):
        reversed = (reversed << 1) | (byte & 1)
        byte >>= 1
    return (~reversed) & 0xFF
```

フレームはバルク USB 書き込みで2ms間隔で送信されます。APK は周期2msの `Timer` を使って各チャンクの書き込みをスケジュールします。

---

<a id="gotchas"></a>
## 落とし穴

デバッグに多大な時間を費やす原因となった、気づきにくい罠の数々です：

### 1. ÷16プリスケーリング

LEB128 エンコードは、すべてのタイミング値をエンコード前に16で割ります。これはバグでも最適化でもなく、ファームウェアが受信データを解釈する方法そのものです。デバイスのハードウェアは内部的に16µsティックで動作するため、プリスケーリングはマイクロ秒をデバイティックへ変換します。これを欠くと、IR 出力は16倍遅くなり（そして完全に機能しません）。デバイスはエラーになりません ― データを黙って受け付け、何も生み出しません。

### 2. 辞書ペアの順序

最も頻度の高い2つのパルスペアは、頻度ではなく合計持続時間（マーク＋スペース）でソートされます。短い方のペアがインデックス `0x00`、長い方が `0x01` を得ます。ヘッダ内では**逆順**に出力されます：先に pair1、次に pair0 です。これを取り違えやすく、取り違えると、すべての `0` が間違ったパルス幅に、すべての `1` がもう一方の間違ったパルス幅にデコードされ、反転した認識不能な IR 信号になります。

### 3. Java PriorityQueue の同点処理

2つのハフマンノードの重みが等しい場合、`java.util.PriorityQueue` の `siftUp`／`siftDown` メソッドが、どちらのノードがどこに行くかを決定します。Python の `heapq` はこの挙動と一致しません。Java 実装の忠実な移植でツリーを構築しなければ、得られるハフマン符号が異なり、デバイスはゴミをデコードします。

### 4. LEB128 における 0xFF エスケープ

バイト `0xFF` はパルス圧縮形式のセパレータとして使われます（`FF FF FF` が辞書の終わりを示します）。LEB128 エンコードで `0xFF` バイトが生成された場合は、`0xFE` に置き換えなければなりません。これは単純な衝突回避の仕組みです。

### 5. 周波数エンコードのバイト順

キャリア周波数は `freq + 0x7FFFF` としてエンコードされ3バイトに分割されますが、バイト順は単純なビッグエンディアンでは**ありません**。順序は `[bits 15:8]`、`[bits 23:16]`、`[bits 7:0]` ― つまり中間の桁が先です。各バイトはその後変換されます。

### 6. 必須の FA ACK

一部のサードパーティ実装（[iodn/android-ir-blaster](https://github.com/iodn/android-ir-blaster) を含む）は、ハンドシェイク応答後の `FA FA FA FA` 確認応答を省略しています。Ocrustar の APK は常にこれを送信します。ACK を省略すると、デバイスは USB 書き込みをエラーなく受け付けるのに IR LED が決して発光しない状態のままになります。

---

<a id="apk"></a>
## APK逆コンパイルの深掘り

以下は、JADX 1.5.1 で `com.payne.okux.apk`（Ocrustar v6.2.9）を逆コンパイルして抽出した内容です。

### アプリのアーキテクチャ

Ocrustar アプリは3つの IR 出力経路をサポートします：

- **USB OTG** ― ElkSmart USB ドングル（本書の主題）。`com.esmart.ir.otg.UsbHostManager` と `com.esmart.ir.IROTG` が管理します。
- **BLE** ― Bluetooth Low Energy の IR ブラスター。`yc.bluetooth.androidble.ELKBLEManager` が管理します。
- **内蔵 IR** ― `ConsumerIrManager` ハードウェア IR エミッタを搭載したスマートフォン（例：旧型の Samsung、Xiaomi、Huawei）。Android の標準 API を使用します。

### 主要なソースファイル

| 逆コンパイルされたファイル | 役割 |
|---|---|
| `com.esmart.ir.otg.UsbHostManager` | USB 接続のライフサイクル、バルク I/O、認証ハンドシェイク、学習データの受信 |
| `com.esmart.ir.IROTG` | IR 送受信 API、WAVZip＋ハフマンの送信エンコード、バイト変換 |
| `com.esmart.ir.otg.b` (WAVZip.kt) | WAVZip 圧縮 ― ペアの重複排除＋可変長エンコード |
| `b.a` から `b.f` (HufMZip.java) | ハフマン木ビルダー、エンコーダ、辞書、コンパレータ |
| `a.a` と `a.b` (IROTG.kt inner) | チャンク分割 USB 送信用のタイマータスク |
| `com.payne.okux.view.home.HomeActivityKotlin` | USB デバイス検証（VID/PID ホワイトリスト） |
| `com.payne.okux.view.newlearn.KeyLearningActivity` | 学習モード UI＋テスト再生 |
| `com.payne.okux.utils.ArrayUtils` | IR タイミングデータの byte↔int 配列変換 |
| `com.payne.okux.model.enu.Magic` | BLE プロトコルのマジックバイト定数 |

### VID/PIDホワイトリスト

サポートされる ElkSmart ドングルはすべて **VID = `0x045C`** を使用します。以下の PID が `HomeActivityKotlin.getCheckInterface()` でホワイトリスト登録されています：

| PID (hex) | PID (dec) | ラベル | デバイスタグ | 備考 |
|---|---|---|---|---|
| `0x02AA` | 682 | "old" | `"old"` | 主な対象 ― D226（ハフマン） |
| `0x014A` | 330 | "old (229)" | `"old"` | バリアント |
| `0x0134` | 308 | "5s" | `"308"` | |
| `0x0195` | 405 | "4s" | `"405"` | |
| `0x0184` | 388 | "foreign trade" | `"388"` | 輸出／国際モデル |
| `0x0130` | 304 | "304" | `"304"` | |
| `0x0189` | 393 | "393" | `"393"` | |
| `0x018F` | 399 | "399" | `"393"` | 393 とタグを共有 |
| `0x0131` | 305 | "305" | `"305"` | |
| `0x0132` | 306 | "306" | `"306"` | |
| `0x0133` | 307 | "307" | `"307"` | |

VID `0x4348` / PID `0x55E0` は明示的に**拒否**されます（トースト表示: "PID {pid}, 非合适设备" ― 不正なデバイス）。

### 送信前の検証

アプリはエンコード前に IR データを検証します：

- データ配列が空でないこと
- データ長が偶数であること（マーク／スペースのペア）
- 信号の総持続時間が 1,000,000µs（1秒）未満であること
- 同時送信が許可されないこと（`tempIndex` が 0 でなければならない）

デフォルトのキャリア周波数：USB OTG は `38000 Hz`、内蔵 IR は `68000 Hz`。

### USBホストマネージャの設定

USB ホストマネージャは次のパラメータで初期化されます（`HomeActivityKotlin.initOTG()` より）：

```kotlin
UsbHostManager.Builder(applicationContext)
    .setIndentify("quandoo", "Android2AndroidAccessory1",
                   "showcasing android2android USB communication",
                   "0.1", "http://quandoo.de", "42")
    .setReadWriteRate(5)        // 190ms between read cycles
    .setNeedOrgReadData(true)
    .create()
```

「quandoo」の識別子はデモ／テンプレートプロジェクトの残骸であり、プロトコル上の役割はありません。読み取りバッファ：16384バイト。バルク転送タイムアウト：100ms。権限の再試行上限：2回。

---

<a id="cloud"></a>
## クラウドIRデータベース（Kookong SDK）

Ocrustar アプリは、クラウド IR コードライブラリとして **Kookong（库控）SDK** を使用します。Kookong は中国の主要な IR データベースプロバイダで、テレビ、エアコン、セットトップボックス、扇風機など、数千の家電ブランドとモデル向けのコードを保有しています。

**APK 内に見つかったハードコードされた認証情報：**

| 認証情報 | 値 | 出所 |
|---|---|---|
| Kookong API Key | `E5B72D808C79E3FB129D6C4EF3B22482` | `App.KooKongKey` |
| Native Encryption Key | `Kf9j8Si15EKM9h4u` | `libkksdk.so` |

**API ホスト：**

| サービス | URL | 用途 |
|---|---|---|
| Kookong SDK | `https://sdk2.kookong.com` | IR コードデータベース（ブランド、モデル、リモコン） |
| ElkSmart API v4.1 | `https://api.elksmart.com/codeLibrary` | ユーザーアカウント、DIY リモコン、OTA アップデート |
| ElkSmart API v2 | `https://elkapi.elksmart.com/codeLibrary` | 広告、DIY キー、UIR アップロード |
| Legacy console | `http://console.elksmart.com` | 旧バックエンド |
| Forum | `https://bbs.elksmart.com` | ユーザーコミュニティ |
| Support chatbot | `https://www.chatbase.co/chatbot-iframe/VXIZRX-y6vE2sSB6kxwx2` | AI サポート |
| Support email | `Alice@ELKsmart.com` | 直接の連絡先 |

### Kookong APIエンドポイント

すべて `https://sdk2.kookong.com` 配下：

| エンドポイント | 用途 |
|---|---|
| `/m/brands` | カテゴリ別に家電ブランドを一覧 |
| `/m/models` | ブランドのリモコンモデルを一覧 |
| `/m/remotes` | リモコンのレイアウトを取得 |
| `/m/irs` | 複数キーの IR データを取得 |
| `/m/ir` | 単一キーの IR データを取得 |
| `/m/irsinglekey` | 単一キーの IR コードを取得 |
| `/m/decodeir` | 生の IR 信号をプロトコルにデコード |
| `/m/rctestkey` | リモコンマッチング用のテストキーを取得 |
| `/m/samekeyremotes` | 一致するキーを持つリモコンを検索 |
| `/m/filterrc` | リモコンを絞り込み |
| `/m/tvboxir` | セットトップボックスの IR コード |
| `/m/stb` | セットトップボックスのデータベース |
| `/m/countrylist` | 対応国一覧 |
| `/m/programguide` | テレビ番組表 |
| `/m/appver` | アプリのバージョンチェック |

### ElkSmartバックエンドのエンドポイント

`https://api.elksmart.com/codeLibrary` 配下：

| エンドポイント | 認証 | 用途 |
|---|---|---|
| `/Oauth/login` | なし | 電話ログイン（SMS コード） |
| `/Oauth/emailLogin` | なし | メールログイン |
| `/Oauth/register` | なし | メール登録 |
| `/Oauth/sendPhoneSms` | なし | SMS 認証をリクエスト |
| `/Oauth/sendEmailCode` | なし | メール認証をリクエスト |
| `/Oauth/getAllKeys` | なし | すべての DIY キー定義を取得 |
| `/Oauth/getAppPoster` | なし | プロモーションバナーを取得 |
| `/app/learn/get` | トークン | ユーザーの学習済みリモコンを取得 |
| `/app/learn/batchUpdate` | トークン | 学習データを一括更新 |
| `/app/learn/uirUpload` | なし | UIR（学習済み IR データ）をアップロード |
| `/app/learn/deleteUserDiy` | トークン | ユーザーの DIY リモコンを削除 |
| `/app/version/checkUpdate` | なし | アプリのアップデートを確認 |
| `/app/version/getAdData` | なし | 広告データを取得 |
| `/app/version/getModuleConfig` | なし | モジュール設定を取得 |

認証付きリクエストは、`GlobalData.getInstance().getUserInfo().token` のベアラートークンを使用します。

### クラウド上のIRデータ形式

`UirUploadParam` が使用する UIR（User IR）アップロード形式：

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

IR データはマイクロ秒単位のタイミング値の配列として保存されます ― `--send-raw` で使う形式と同じです。

### Kookong SDKの暗号化

SDK は、`libkksdk.so` 内の独自 JNI 関数で API ペイロードを暗号化します。ネイティブの `enc2` 関数は16バイトの鍵 `Kf9j8Si15EKM9h4u` を使用しますが、暗号化アルゴリズムは独自仕様です（標準 AES ではありません）。これを解読するには、Ghidra や IDA Pro で ARM64 ネイティブライブラリを逆コンパイルする必要があります。

---

<a id="ble"></a>
## BLEプロトコル

Ocrustar アプリは、プロトコルを簡略化したバージョンを使う Bluetooth Low Energy の IR ブラスターもサポートします。BLE 経路では異なるコマンドトークンを使用します：

| コマンド | バイト | 用途 |
|---|---|---|
| BLE Learn | `EC EC EC EC` | BLE で学習モードに入る |
| BLE Stop Learn | `ED ED ED ED` | BLE で学習モードを停止する |

BLE のデータエンコードは、ハフマン圧縮なしの簡略化された WAVZip を使用します。マーク値は +2056 のバイアスを加えて16で割ります。スペース値は16で割ります。マークでは `0xFF` バイトが `0xFE` に、スペースでは `0x7F` が `0x7E` になります。

**BLE マジック定数**（`Magic` 列挙型より）：

| 列挙子 | Hex | 用途 |
|---|---|---|
| `IR_SINGLE_HEADER` | `0xFF` | 単一キー IR ヘッダ |
| `IR_SINGLE_DATA` | `0xF0` | 単一キー IR データ |
| `AIR_COND_WHOLE_HEADER` | `0xEF` | エアコン全体フレームヘッダ |
| `TV_WHOLE_HEADER` | `0xDF` | テレビ全体フレームヘッダ |
| `IPTV_WHOLE_HEADER` | `0xCF` | IPTV 全体フレームヘッダ |
| `TEMP_HUMIDITY_CMD` | `0xAA` | 温湿度センサー |
| `DIY_LEARN` | `0x73` | DIY 学習モード |
| `VERSION` | `0x76` | ファームウェアバージョン取得 |

---

<a id="bugs"></a>
## 修正に15バージョンを要した3つのバグ

スクリプトは、学習と送信の両方が正しく動作するまでに15回のイテレーションを要しました。v10 以降のすべてのバージョンでハンドシェイクは成功し、デバイスはすべての USB 転送に ACK を返していました ― しかし IR LED は決して発光しませんでした。ファームウェアがペイロードデータを黙って拒否していたのです。

### バグ1 ― LEB128 スケーリングのバグ（「スピーカーが吹き飛んだ」効果）

**何が起きたか:** `4816` マイクロ秒のような IR タイミング値が、そのまま LEB128 形式にエンコードされていました。

**なぜ失敗したか:** マイクロコントローラのファームウェアは、タイミングデータを再構築する際、受信したすべての値を自動的に16倍します。そのため `4816` を受け取ると16倍して `77,056µs` となり、PWM タイマーをオーバーフローする、あり得ないほど長いパルスになりました。ファームウェアはオーバーフローを検知し、信号を無効と判断して黙って中止しました。

**修正:** エンコード前にすべての値を16で割る（四捨五入）：`sv = int(v / 16.0 + 0.5)`

### バグ2 ― Java PriorityQueue の不一致（「訛りの違い」）

**何が起きたか:** ハフマン圧縮はバイト頻度から二分木を構築します。2つのバイトの頻度が同じ場合、ツリー構造はどちらが左でどちらが右かによって決まります。Python の `heapq` と Java の `PriorityQueue` では、この同点の処理方法が異なります。

**なぜ失敗したか:** Ocrustar アプリは Java で書かれています。そのハフマン木は、固有の sift-up／sift-down アルゴリズムを使う `java.util.PriorityQueue` で構築されました。Python の `heapq` は別のアルゴリズムを使います。どちらも正しいハフマン木を生成しますが、ファームウェアは Java 形のツリーでデコードすることを期待しています。

**修正:** Java の `PriorityQueue` の内部動作 ― 同じ sift-up、sift-down、同点処理 ― を完全に再現する、カスタムの `JavaPriorityQueue` クラス。

### バグ3 ― WAVZip 辞書の入れ替わり（「反転パターン」）

**何が起きたか:** WAVZip 圧縮は、最も一般的なマーク／スペースのペア2つを見つけて短縮コードを割り当てます。初期のバージョンは頻度順にソートしていました（最も一般的なもの = `0`）。

**なぜ失敗したか:** ファームウェアは、`0` が常に（合計持続時間で）*短い方*のペア、`1` が*長い方*のペアであることを期待します。長い方のペアの方が頻度が高い場合、割り当てが入れ替わり、反転した認識不能な IR 信号になりました。

**修正:** 頻度上位2つのペアを見つけた後、合計持続時間で厳密にソートします：`top2.sort(key=lambda x: x[0] + x[1])`

---

<a id="working-code"></a>
## 動作するコード

このリポジトリのツールは、`pyusb` 以外に依存関係のないスタンドアロンの Python スクリプトです：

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

完全な実装は [`ocrustar.py`](ocrustar.py) を、バイトレベルのプロトコルリファレンスは [`docs/PROTOCOL.md`](docs/PROTOCOL.md) を参照してください。

### Windowsのセットアップ（Zadig）

1. IR ブラスターを接続する
2. [Zadig](https://zadig.akeo.ie/) をダウンロードして実行する
3. Options → List All Devices → **SMART** を選択する
4. ターゲットドライバを **WinUSB** に設定 → **Replace Driver** をクリックする
5. デバイスマネージャーで確認：「SMART」が黄色い三角なしで「ユニバーサル シリアル バス デバイス」の下に表示されればOK

<p align="center">
  <img src="images/zadig_windows.png" alt="Zadig WinUSB driver setup for SMART device" width="500">
  <br>
  <em>Zadig ― SMART デバイスを選択し、ドライバを WinUSB に置き換える</em>
</p>

---

<a id="debugging"></a>
## デバッグとトラブルシューティング

| 症状 | 原因 | 対処 |
|---|---|---|
| 「Device not found」 | ドライバが違う、または未接続 | Zadig で WinUSB をインストールする |
| ハンドシェイクのタイムアウト | デバイスがスタック状態 | ドングルを抜き差しする（USB の電源再投入） |
| ハンドシェイクはOKだが IR が出ない | エンコードのバグ | 本リポジトリのコードを使う（3つのバグはすべて修正済み） |
| IR は出るが家電が反応しない | 周波数が違う、または学習データにノイズ | リモコンに近づけて再学習する |
| ハンドシェイクが断続的に失敗する | FA ACK の欠落 | 本コードは ACK を正しく送信する |
| 送信後に `FF FF FF FF`（または `FA FA FA FA …`） | 成功 | デバイスがコマンド実行を確認した合図です ― EKX5S-T（PID `0x0132`）は `FA` の形を使います |

### IR出力を確認する

スマートフォンのカメラは近赤外線を見ることができます。カメラアプリを開き、ドングルの IR LED に向けて信号を送信してください。LED が淡い紫／白に光るのが見えるはずです。

<p align="center">
  <img src="images/ir_led_flash.jpeg" alt="IR LED flash visible through phone camera" width="400">
  <br>
  <em>発光する IR LED ― 紫色の光は肉眼では見えないが、スマートフォンのカメラには映る</em>
</p>

---

<a id="quick-reference"></a>
## プロトコル・クイックリファレンス

| コマンド | バイト | 方向 |
|---|---|---|
| ハンドシェイク開始 | `FC FC FC FC` | ホスト → デバイス |
| ハンドシェイク応答 | `FC FC FC FC XX YY` | デバイス → ホスト |
| ハンドシェイク ACK | `FA FA FA FA` | ホスト → デバイス |
| IR 送信 | `FF FF FF FF [freq×3] [len×2] [payload]` | ホスト → デバイス |
| IR 送信 ACK | `FF FF FF FF`（EKX5S-T: `FA FA FA FA 22 01`） | デバイス → ホスト |
| 学習開始 | `FE FE FE FE` | ホスト → デバイス |
| 学習データ | `FE FE FE FE [len×2] [raw]` | デバイス → ホスト |
| 学習停止 | `FD FD FD FD` | ホスト → デバイス |
| シリアル取得 | `FB FB FB FB` | ホスト → デバイス |

---

<a id="related-work"></a>
## 関連プロジェクト

- **[deadboy18/Tiqiaa-USB-IR-Windows](https://github.com/deadboy18/Tiqiaa-USB-IR-Windows)** ― 姉妹プロジェクト：Tiqiaa USB IR ブラスター（ZaZa Remote アプリを使用）向けのオープンソース Python ドライバ。同じプロトコルファミリー（D552 バリアント）ですが、デバイスは別です。Ocrustar ではなく Tiqiaa のデバイスをお持ちの場合は、そちらのリポジトリを使ってください。

- **XenRE** ― [Tiqiaa TView USB IR トランシーバのリバースエンジニアリング](https://habr.com/ru/articles/494800/)（Habr、2020）＋ [GitLab](https://gitlab.com/XenRE/tiqiaa-usb-ir)。このファミリーのデバイスに関する基礎的な研究です。Wireshark キャプチャとネイティブコード解析を交えて D552 バリアントのプロトコルを詳細にカバーしています。私たちの D226 解析は同じプロトコルファミリーの上に成り立っていますが、追加のハフマン圧縮層と、D226 が持ち込む3つのエンコードバグを文書化しています。

- **Pawit Pornkitprasan** ― [Tiqiaa USB IR Python](https://gitlab.com/pawitp/tiqiaa-usb-ir-py) ＋ [Medium の解説記事](https://pawitp.medium.com/analyzing-remote-control-code-with-tiqiaa-zazaremote-adaptor-2ca17bed89fe)。Tiqiaa バリアント向けの Python 実装。

- **todormanev/cclairmont** ― [tiqiaa_lirc](https://github.com/todormanev/tiqiaa_lirc)。Linux 連携用の LIRC ユーザースペースドライバ。

- **iodn/android-ir-blaster** ― NeroTeam Security Labs による[オープンソース Android アプリ](https://github.com/iodn/android-ir-blaster)。ElkSmart を部分的にサポートします（Dart/Flutter ＋ Kotlin）。PID `0x0131` をサポート。PID `0x02AA` の検出は動作しますが送信は失敗します（本書で文書化した同じ3つのバグ）。

### 判明したプロトコルの相違点（iodn と Ocrustar APK の比較）

開発中、iodn/android-ir-blaster の実装を Ocrustar APK のソースと比較し、次の相違点が見つかりました：

| 観点 | Ocrustar APK | iodn の実装 |
|---|---|---|
| 認証 ACK | 識別後に `FA FA FA FA` を送信 | ACK を送信しない |
| ハフマンのパディングバイト | パディング数（8 − 余り）を書き込む | 余り（length % 8）を書き込む |
| ペアのソート | 上位2ペアを合計持続時間でソート | 持続時間ソートなし、頻度順のみ |
| バックグラウンドリーダ | 継続的な読み取りスレッドが動作 | バックグラウンドリーダなし |

---

<a id="versions"></a>
## バージョン履歴

| バージョン | 変更内容 | 結果 |
|---|---|---|
| v1–v9 | VID が誤り（`0x10C4` Silicon Labs）、プロトコルは推測 | デバイスが見つからない |
| v10 | APK 逆コンパイルで正しい VID、完全なプロトコル | ハンドシェイク動作、送信は無音 |
| v11 | ハフマン辞書を修正（符号長ではなく頻度） | 依然として無音 |
| v12 | iodn の実装を移植、FA ACK を削除 | 依然として無音、ハンドシェイクが断続的に失敗 |
| v13 | FA ACK を復活、学習モードをテスト | 学習は動作、送信は依然として無音 |
| v14 | ハフマンのパディングバイトを修正 | 依然として無音 |
| v15 | ÷16 LEB128 スケーリング＋Java PQ 再現＋持続時間ソートの WAVZip ペア | **学習と送信の両方が動作** |

---

<a id="repo-structure"></a>
## リポジトリ構成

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

`mvc-split` ブランチでは、Webリモコンは `ir_model.py`、`ir_views.py`、`ir_handlers.py`、`ir_gui.py`、`style.css`、`app.js`、`sakuga.js` に分割されており、`.github/workflows/build-windows.yml` が Windows EXE をビルドします。
---

<a id="fork-additions"></a>
## フォークでの追加機能：WebリモコンとWindowsアプリ

ここまでは元のリバースエンジニアリング解説とドライバです。本フォークは、その上に2つの要素を追加します：ドングルを接続した PC をスマートフォンから操作できる IR ハブに変える **Webリモコン** と、全体を単一の EXE にパッケージ化した **Windows デスクトップアプリ** です。

<a id="web-remote"></a>
### Webリモコン

`web_remote.py` は、Python 標準ライブラリのみで書かれた小さな Web サーバーです（`pyusb` が必要なのはドライバのサブプロセス部分だけです）。LAN にバインドし、モバイル向け Web UI を提供します：

```bash
python web_remote.py            # desktop control window (GUI) + web server
python web_remote.py --no-gui   # console server only
python web_remote.py --set-password   # set the web login password (CLI)
python web_remote.py --clear-password # remove it
```

**機能**

- **名前付きの複数リモコン**。それぞれに順序付きのボタンリストを持ちます。ボタンは物理リモコンから*学習*します（スマートフォンが PC に学習モードへの移行を指示し、あなたがリモコンを向けて押します）。生のタイミングとして保存されます。
- **タップで送信**、正直なフィードバック付き：送信が成功と報告されるのは、ドングルが確認を返したときだけです（`FF FF FF FF` / `FA FA FA FA` の送信 ACK ― [IR送信](#protocol) のフォーク注記を参照）。
- **スマートホームのグループ化** ― 「ホーム」を作成し、リモコンを割り当てます。1つのリモコンが同時に所属できるホームは最大1つです。
- **マクロ** ― 名前付きのステップ列（任意のリモコンの任意のボタンを送信、または 0.5–600 秒待機）。順番に実行され、最初に失敗したステップで停止します。
- **スケジュール** ― 設定した時刻にボタンまたはマクロ全体を発動します：一回限り（明示的な日付付き。過去の日時は拒否されます）、毎日、または曜日指定。スケジュールはサーバーが動作している間だけ実行されます。
- **USB 状態のライブ表示** ― UI は3秒ごとにドングルの有無（VID `045C`、既知の PID 群）をポーリングし、接続／未接続のバッジを表示します。
- **ダーク／ライトテーマ**、レスポンシブレイアウト、そして生成アイコン付きのインストール可能な **PWA**（iPhone/Android の「ホーム画面に追加」）。
- **送信エフェクト** ― 送信が成功すると、タップしたボタンで光が弾けます。[Sakuga VFX](https://github.com/finktheartist/sakuga-vfx) が描画します（`sakuga.js` として同梱、MIT）。
- **設定可能なポート**（デフォルト `8765`）― 候補ポートは保存前にテストバインドされ、保存済みポートが占有されている場合、サーバーは黙って失敗するのではなく起動を拒否します。

**データ**は、スクリプトの隣（または EXE の隣）にある単一の `remotes.json` に保存されます：リモコン、ホーム、マクロ、スケジュール、設定です。書き込みはロックのもとでアトミックに行われ（テンポラリファイル＋置換）、ファイルは読み込み時にスキーマ検証されます ― 破損したファイルは、サーバーをクラッシュさせる代わりに `remotes.json.bad` にバックアップされます。

**コード構成** ― `main` ブランチでは、Webリモコンは元の単一ファイルです。`mvc-split` ブランチでは、役割ごとに分割されています：

| ファイル | 役割 |
|---|---|
| `web_remote.py` | エントリポイント（GUI／コンソール／CLI の振り分け） |
| `ir_model.py` | データ、検証、ドライバ呼び出し、マクロ、スケジューラ、セキュリティ |
| `ir_views.py` | HTML ページ、マニフェスト、サービスワーカー、アイコン |
| `ir_handlers.py` | HTTP ハンドラと API エンドポイント |
| `ir_gui.py` | デスクトップ制御ウィンドウ（tkinter） |
| `style.css` / `app.js` | Web UI のスタイルとロジック |
| `sakuga.js` | Sakuga VFX コア（サードパーティ、MIT） |

<a id="windows-app"></a>
### Windowsアプリ（EXE）

`mvc-split` ブランチは、単一ファイルの Windows アプリ `IRWebRemote.exe`（約14 MB）を GitHub Actions（`.github/workflows/build-windows.yml`、PyInstaller）でビルドします。リポジトリの **Releases** ページ（タグ `exe-thu-nghiem`）からダウンロードし、書き込み可能な任意のフォルダに置いてダブルクリックしてください。

制御ウィンドウには、USB 状態のライブ表示、**ドライバ／libusb 診断**ボタン（*システム* Python を使って Python → pyusb → libusb バックエンド → ドングルの順に段階的にチェックします）、サーバーの開始／停止ボタン、「Web UI を開く」ボタン、パスワード設定／変更ダイアログ、そして **VI / EN 言語切り替え**があります。データ（`remotes.json`）は EXE のあるフォルダから読み書きされるため、学習済みボタン、ポート、パスワードを保持するには、既存の `remotes.json` を EXE の隣に置いてください。

知っておくべきパッケージングの詳細が2点あります：

- **PC には依然として Python が必要です**（`pyusb` ＋ `libusb-package` 付き）― 設計上、ドライバは常にシステム Python で動作します。EXE はコントロールパネルと Web サーバーです。
- **同梱ドライバは使用前に展開されます。** EXE には `ocrustar.py` が含まれていますが、PyInstaller の一時展開フォルダ（`_MEIPASS`）の中からは*実行されません*。そのフォルダにはバンドル自身の Python 3.12 拡張モジュール（例：`_ctypes.pyd`）も含まれています。システム Python（テスト機では 3.15）はスクリプトのフォルダを `sys.path` の先頭に置くため、3.12 の `_ctypes` を読み込んでしまい、`ImportError: Module use of python312.dll conflicts with this version of Python.` で異常終了します。代わりに、EXE は起動時にドライバを EXE の隣の `.ir_driver` フォルダへコピーし、そのコピーを実行します。EXE は署名されていないため、初回実行時に Windows SmartScreen が警告します（「詳細情報」→「実行」）。

<a id="security"></a>
### セキュリティに関する注意

Webリモコンは LAN 上で待ち受けます。さらに外部へ公開する前に：

- **ログインパスワードを設定してください**（GUI、Web UI の 設定 → 高度な設定、または上記の CLI）。パスワードは PBKDF2 ハッシュとしてのみ保存され、セッションは HMAC 署名付き Cookie で、パスワードを変更すると無効化されます。ログイン失敗が繰り返されると、送信元 IP は5分間ロックアウトされます。任意のアクセストークンもサポートされています。
- **Webリモコンをインターネットへポートフォワーディングしないでください**（可能な限り）― パスワードを設定しても平文 HTTP です。外部からアクセスするには、代わりに Tailscale や WireGuard を使ってください。
- パスワード／トークンがない場合、ネットワーク上の誰でも、学習済み IR コマンドを発射したり、リモコンを編集／削除したりできます。シェルを取られることはありません：サーバーがドライバを実行する際は、常に固定の引数リストのみを使用します。

<a id="driver-changes"></a>
### ドライバの変更点

元の `ocrustar.py` に対する、小さく意図的な変更です：

- **送信 ACK:** EKX5S-T（PID `0x0132`）は送信成功時に `FF FF FF FF` ではなく `FA FA FA FA 22 01` を返します。`transmit()` はどちらの形式も受け付け、すべてのフレーム書き込みを検証し、`True`/`False` を返します。送信が確認できない場合、CLI はコード `2` で終了します。
- **LEB128 のドキュメントを訂正**し、コードが実際に実装している2方式スキームに合わせました（[ステージ2](#encoding) のフォーク注記を参照）。
- **追加テスト済み:** EKX5S-T（USB-C、VID `0x045C` / PID `0x0132`、ELKSMART の「Smart IR Blaster」）― ハンドシェイク、学習、送信のすべてがコード変更なしで動作します。


<a id="license"></a>
## ライセンス

MIT ― [LICENSE](LICENSE) を参照してください。

フォークの追加要素（Webリモコン、Windows GUI アプリ、および上記のドライバ変更）は © anhtaidesu で、同じく MIT License のもとで公開されています。Web UI には [Sakuga VFX](https://github.com/finktheartist/sakuga-vfx)（`sakuga.js`）が同梱されています ― © 2026 Justin Finkelman、MIT License。

本プロジェクトは、相互運用性を目的とした独立したリバースエンジニアリングの取り組みです。Ocrustar、ElkSmart、Kookong、Tiqiaa、その他いかなるデバイスメーカーとも提携していません。
