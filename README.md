<div align="center">

# Anime Desktop Clock · 动漫桌面时钟

A networked picture clock for the Seeed Wio Terminal: full-screen wallpaper with a light‑gray, pencil‑style time (hour / minute) in the top‑right corner, auto‑synced via NTP.<br/>
Wio Terminal 上的**联网图片时钟**：全屏壁纸 + 右上角浅灰素描风格时间（小时 / 分钟两行），通过 NTP 自动校时。

![Platform](https://img.shields.io/badge/platform-Arduino-00979D?logo=arduino&logoColor=white)
![Board](https://img.shields.io/badge/board-Seeed%20Wio%20Terminal-6f42c1)
![Language](https://img.shields.io/badge/language-C%2B%2B%20%7C%20Python-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**[English](#english) · [中文](#中文)**

</div>

---

## English

### Features

| Feature | Description |
|---------|-------------|
| Full-screen wallpaper | 320×240 image compiled into firmware Flash |
| Clock display | Two rows in the top-right: `HH` / `MM`, light-gray pencil style |
| NTP sync | Fetches Beijing time from an NTP server after Wi-Fi connects |
| Manual sync | Press the Wio Terminal **center button** to resync instantly |
| Auto sync | Automatically resyncs every 6 hours |

### Requirements

**Hardware**

- [Seeed Wio Terminal](https://wiki.seeedstudio.com/Wio-Terminal-Getting-Started/) (320×240 screen)

**Software (pick one to compile)**

- [Arduino IDE](https://www.arduino.cc/en/software) + Wio Terminal board support, or
- [arduino-cli](https://arduino.github.io/arduino-cli/) (command line)

**Python wallpaper script**

- Python 3.8+
- Pillow: `pip install pillow`

**Arduino libraries (auto-installed by the IDE)**

- `Seeed_GFX` (TFT display)
- `rpcWiFi` (Wio Terminal networking)

### Project structure

```
AnimeDesktopClock/
├── AnimeDesktopClock.ino      # Main sketch (clock + Wi-Fi + display)
├── convert_clock_bg.py    # Wallpaper converter (image → clock_bg.h)
├── clock_bg.h             # Generated RGB565 background data (do not edit)
├── clock_bg_preview.png   # Converted preview image (320×240)
├── wallpapers/            # Source wallpapers (png / jpg / bmp …)
├── build/                 # Build output (contains the .bin firmware)
├── test_net_photo_clock.py
├── verify_digit_alignment.py
└── README.md              # This document
```

### Quick start

#### 1. Configure Wi-Fi

Open `AnimeDesktopClock.ino` and edit lines 16–17:

```cpp
const char* WIFI_SSID = "Your WiFi Name";
const char* WIFI_PASS = "Your WiFi Password";
```

Time zone defaults to UTC+8 (`TZ_OFFSET = 8L * 3600L`); the NTP server defaults to `ntp.aliyun.com`.

#### 2. Prepare a background image

Drop an image into the `wallpapers/` folder.

- Recommended resolution: **at least 320×240** (larger is sharper)
- Supported formats: png, jpg, bmp, gif, webp, etc.

#### 3. Generate background data

Run inside the `AnimeDesktopClock` directory:

```powershell
cd AnimeDesktopClock
py convert_clock_bg.py
```

The script generates `clock_bg.h` and `clock_bg_preview.png`. Check the preview before compiling.

**Image selection rules**

1. If `wallpapers/default.png` exists → use it
2. Otherwise → use the **most recently modified** image in `wallpapers/`

**Pick a specific image**

```powershell
py convert_clock_bg.py wmremove-transformed.png
py convert_clock_bg.py wallpapers\art.png
```

**Fit modes**

| Mode | Command | Effect |
|------|---------|--------|
| `cover` (default) | `py convert_clock_bg.py` | Fills the screen, crops overflow, no borders |
| `contain` | `py convert_clock_bg.py img.png --fit contain` | Shows the whole image with padding |
| Custom padding color | `py convert_clock_bg.py img.png --fit contain --bg 250,250,248` | Fill color (R,G,B) for `contain` |

#### 4. Compile and flash

**Option A — Arduino IDE**

1. Open `AnimeDesktopClock.ino`
2. Board: **Seeed Wio Terminal**
3. Click **Upload**

**Option B — arduino-cli**

```powershell
arduino-cli compile --fqbn Seeeduino:samd:seeed_wio_terminal `
  --build-path "AnimeDesktopClock\build" `
  "AnimeDesktopClock"
```

After a successful build, the firmware is at:

```
AnimeDesktopClock\build\AnimeDesktopClock.ino.bin
```

**Option C — online simulator (no hardware)**

1. Open the [Wio Terminal simulator](https://wio.seeed.cc/)
2. Upload `build\AnimeDesktopClock.ino.bin`
3. View the full-screen background + clock

### Changing the wallpaper

Every wallpaper change requires **convert + reflash** (the image is compiled into Flash and cannot be swapped on-device).

```powershell
# 1. Put the new image into wallpapers/
# 2. Convert
py convert_clock_bg.py your_image.png

# 3. Check the preview
#    Open clock_bg_preview.png to confirm

# 4. Recompile and flash (IDE upload or arduino-cli)
```

### Device usage

| Action | Behavior |
|--------|----------|
| Power on | Shows compile time first, then switches to NTP time once online |
| Center button (short press) | Immediately resyncs NTP and refreshes the display |
| Refresh | Redraws once per minute |
| No Wi-Fi | Keeps running on the compile-time local clock (lower accuracy) |

**Clock layout**

- Position: top-right corner
- Top row: hour (e.g. `15`)
- Bottom row: minute (e.g. `23`)
- Color: light-gray pencil style (`#D6D8D2` main + soft shadow)

### Customization

Editable constants in `AnimeDesktopClock.ino`:

| Constant | Default | Purpose |
|----------|---------|---------|
| `TIME_CENTER_X` | 276 | Horizontal center of the clock group |
| `TIME_GROUP_CENTER_Y` | 64 | Vertical center of the clock group |
| `TIME_ROW_GAP` | 52 | Gap between hour and minute rows |
| `TIME_FONT` | 6 | Font index (6 = FreeSansBold 48px) |
| `C_PENCIL` / `C_SOFT` | light gray | Main / shadow color |
| `TZ_OFFSET` | 28800 (UTC+8) | Time-zone offset (seconds) |
| `NTP_SERVER` | ntp.aliyun.com | NTP server |
| `RESYNC_MS` | 6 hours | Auto resync interval |

Recompile and flash after editing.

### Local verification

Run the Python test (wallpaper conversion, code structure, digit alignment):

```powershell
cd AnimeDesktopClock
py test_net_photo_clock.py
```

`OK` means it passed.

### FAQ

<details>
<summary>Build error: <code>clock_bg.h: No such file or directory</code></summary>

Run the converter first: `py convert_clock_bg.py`
</details>

<details>
<summary>Image looks green / purple on the device</summary>

The code sets `tft.setSwapBytes(true)` to fix PC-generated RGB565 byte order. If it still looks off, make sure `clock_bg.h` was produced by `convert_clock_bg.py` and not edited by hand.
</details>

<details>
<summary>Nothing changes after swapping the wallpaper</summary>

The background is compiled into firmware. Replacing files in `wallpapers/` is not enough — you must run `py convert_clock_bg.py` and then recompile and flash.
</details>

<details>
<summary>arduino-cli fails because the path contains non-ASCII characters</summary>

Compile via an ASCII path, or open `AnimeDesktopClock.ino` directly in the Arduino IDE.
</details>

### Technical notes

- **Background storage**: RGB565 array in Flash (`PROGMEM`), ~550 KB
- **Firmware size**: ~250 KB (~49% of Flash)
- **Display library**: Seeed_GFX / TFT_eSPI
- **Time source**: NTP → local epoch ticking; full-screen redraw on minute change

### Links

- [CodeCraft — Hardware AI Coding Assistant](https://codecraft.seeed.cc/)
- [Wio Terminal getting started](https://wiki.seeedstudio.com/Wio-Terminal-Getting-Started/)
- [Wio Terminal online simulator](https://wio.seeed.cc/)

---

## 中文

### 功能概览

| 功能 | 说明 |
|------|------|
| 全屏背景图 | 320×240 壁纸，编译进固件 Flash |
| 时钟显示 | 右上角两行：`HH` / `MM`，浅灰色素描风格 |
| 联网校时 | 连接 Wi-Fi 后从 NTP 服务器获取北京时间 |
| 手动校时 | 按下 Wio Terminal **中间按钮**立即重新同步 |
| 自动校时 | 每 6 小时自动重新同步一次 |

### 环境要求

**硬件**

- [Seeed Wio Terminal](https://wiki.seeedstudio.com/Wio-Terminal-Getting-Started/)（320×240 屏幕）

**软件（编译二选一）**

- [Arduino IDE](https://www.arduino.cc/en/software) + Wio Terminal 板卡支持，或
- [arduino-cli](https://arduino.github.io/arduino-cli/)（命令行编译）

**Python 换壁纸脚本**

- Python 3.8+
- Pillow：`pip install pillow`

**Arduino 依赖库（IDE 会自动安装）**

- `Seeed_GFX`（TFT 显示）
- `rpcWiFi`（Wio Terminal 联网）

### 工程结构

```
AnimeDesktopClock/
├── AnimeDesktopClock.ino      # 主程序（时钟 + 联网 + 显示）
├── convert_clock_bg.py    # 壁纸转换脚本（图片 → clock_bg.h）
├── clock_bg.h             # 自动生成的 RGB565 背景数据（勿手改）
├── clock_bg_preview.png   # 转换后的预览图（320×240）
├── wallpapers/            # 放壁纸源图（png / jpg / bmp …）
├── build/                 # 编译输出（含 .bin 固件）
├── test_net_photo_clock.py
├── verify_digit_alignment.py
└── README.md              # 本文档
```

### 快速开始

#### 1. 配置 Wi-Fi

打开 `AnimeDesktopClock.ino`，修改第 16–17 行：

```cpp
const char* WIFI_SSID = "你的WiFi名称";
const char* WIFI_PASS = "你的WiFi密码";
```

时区默认东八区（`TZ_OFFSET = 8L * 3600L`），NTP 服务器默认 `ntp.aliyun.com`。

#### 2. 准备背景图

把图片放进 `wallpapers/` 文件夹。

- 推荐分辨率：**至少 320×240**，越大越清晰
- 支持格式：png、jpg、bmp、gif、webp 等

#### 3. 生成背景数据

在 `AnimeDesktopClock` 目录下执行：

```powershell
cd AnimeDesktopClock
py convert_clock_bg.py
```

脚本会生成 `clock_bg.h` 和 `clock_bg_preview.png`。打开预览图确认裁剪效果后再编译。

**图片选择规则：**

1. 若存在 `wallpapers/default.png` → 使用它
2. 否则 → 自动选用 `wallpapers/` 中**最近修改**的图片

**指定某张图片：**

```powershell
py convert_clock_bg.py wmremove-transformed.png
py convert_clock_bg.py wallpapers\art.png
```

**适配模式：**

| 模式 | 命令 | 效果 |
|------|------|------|
| `cover`（默认） | `py convert_clock_bg.py` | 铺满屏幕，超出部分裁切，无黑边 |
| `contain` | `py convert_clock_bg.py 图片.png --fit contain` | 整图显示，四周留白 |
| 自定义留白颜色 | `py convert_clock_bg.py 图片.png --fit contain --bg 250,250,248` | contain 模式下的填充色（R,G,B） |

#### 4. 编译并烧录

**方式 A：Arduino IDE**

1. 打开 `AnimeDesktopClock.ino`
2. 板卡选择：**Seeed Wio Terminal**
3. 点击「上传」

**方式 B：arduino-cli（命令行）**

```powershell
arduino-cli compile --fqbn Seeeduino:samd:seeed_wio_terminal `
  --build-path "AnimeDesktopClock\build" `
  "AnimeDesktopClock"
```

编译成功后，固件位于：

```
AnimeDesktopClock\build\AnimeDesktopClock.ino.bin
```

**方式 C：在线模拟器（无需硬件）**

1. 打开 [Wio Terminal 模拟器](https://wio.seeed.cc/)
2. 上传 `build\AnimeDesktopClock.ino.bin`
3. 查看全屏背景 + 时钟效果

### 换壁纸完整流程

每次更换背景图都需要 **转换 + 重新烧录**（图片编译进 Flash，无法在设备上直接换图）。

```powershell
# 1. 把新图放进 wallpapers/
# 2. 转换
py convert_clock_bg.py 你的图片.png

# 3. 查看预览
#    打开 clock_bg_preview.png 确认效果

# 4. 重新编译烧录（IDE 上传 或 arduino-cli）
```

### 设备使用说明

| 操作 | 说明 |
|------|------|
| 上电 | 先显示编译时间，联网成功后切换为 NTP 时间 |
| 中间按钮短按 | 立即重新同步 NTP 并刷新显示 |
| 时钟刷新 | 每分钟整点刷新一次画面 |
| 无 Wi-Fi | 使用编译时的本地时间继续走时（精度较低） |

**时钟布局：**

- 位置：屏幕右上角
- 上行：小时（如 `15`）
- 下行：分钟（如 `23`）
- 颜色：浅灰素描风格（`#D6D8D2` 主色 + 浅阴影）

### 自定义调整

在 `AnimeDesktopClock.ino` 中可修改以下常量：

| 常量 | 默认值 | 作用 |
|------|--------|------|
| `TIME_CENTER_X` | 276 | 时钟组水平中心 |
| `TIME_GROUP_CENTER_Y` | 64 | 时钟组垂直中心 |
| `TIME_ROW_GAP` | 52 | 小时与分钟行间距 |
| `TIME_FONT` | 6 | 字体编号（6 = FreeSansBold 48px） |
| `C_PENCIL` / `C_SOFT` | 浅灰色 | 主色 / 阴影色 |
| `TZ_OFFSET` | 28800（UTC+8） | 时区偏移（秒） |
| `NTP_SERVER` | ntp.aliyun.com | NTP 服务器 |
| `RESYNC_MS` | 6 小时 | 自动重新同步间隔 |

修改后需重新编译烧录。

### 本地验证

运行 Python 测试（检查壁纸转换、代码结构、数字对齐）：

```powershell
cd AnimeDesktopClock
py test_net_photo_clock.py
```

输出 `OK` 表示通过。

### 常见问题

<details>
<summary>编译报错 <code>clock_bg.h: No such file or directory</code></summary>

先运行转换脚本：`py convert_clock_bg.py`
</details>

<details>
<summary>设备上图片颜色发绿 / 发紫</summary>

代码中已设置 `tft.setSwapBytes(true)` 修正 PC 生成的 RGB565 字节序。若仍异常，确认 `clock_bg.h` 是由 `convert_clock_bg.py` 生成，而非手动编辑。
</details>

<details>
<summary>换图后设备没变化</summary>

背景图编译进固件，**仅替换 `wallpapers/` 里的文件不够**，必须运行 `py convert_clock_bg.py` 后重新编译并烧录。
</details>

<details>
<summary>路径含中文导致 arduino-cli 异常</summary>

请通过纯 ASCII 路径编译，或使用 Arduino IDE 直接打开 `AnimeDesktopClock.ino`。
</details>

### 技术说明

- **背景存储**：RGB565 数组，存放在 Flash（`PROGMEM`），约 550 KB
- **固件体积**：约 250 KB（约占 49% Flash）
- **显示库**：Seeed_GFX / TFT_eSPI
- **时间源**：NTP → 本地 epoch 递增，分钟变化时重绘整屏

### 相关链接

- [CodeCraft · 硬件 AI 编程助手](https://codecraft.seeed.cc/)
- [Wio Terminal 入门](https://wiki.seeedstudio.com/Wio-Terminal-Getting-Started/)
- [Wio Terminal 在线模拟器](https://wio.seeed.cc/)
