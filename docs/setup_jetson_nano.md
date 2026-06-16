# Jetson Nano 環境建置

## 1. 確認板子

你目前確定是 Jetson Nano，但還不知道是 2GB 或 4GB。先用外觀判斷：

- 4GB Developer Kit 常見特徵：4 個 USB-A、HDMI/DisplayPort、barrel jack 電源孔。
- 2GB Developer Kit 常見特徵：USB 埠較少，通常使用 USB-C 供電。

如果不確定，先用保守設定：不要開太多桌面程式，模型選輕量版。

## 2. 需要準備的東西

- Jetson Nano。
- 64GB 或以上 UHS-1 microSD card。
- 穩定電源：4GB 版優先使用 5V 4A barrel jack；2GB 版依板子需求使用合格 USB-C 電源。
- HDMI 螢幕、USB 鍵盤、USB 滑鼠。
- 網路線或可用 Wi-Fi dongle。
- USB 攝影機或 CSI 攝影機。
- Arduino / STM32 / ESP32 其中一種控制板。

## 3. 燒錄系統

1. 到 NVIDIA Jetson Nano Getting Started 頁面下載 Jetson Nano Developer Kit SD Card Image。
2. 使用 SD Memory Card Formatter 格式化 microSD。
3. 使用 Balena Etcher 把映像檔燒到 microSD。
4. Windows 跳出無法讀取磁碟時，按取消，不要格式化。
5. 插入 Jetson Nano 開機，完成帳號、時區、網路設定。

## 4. 第一次開機檢查

在 Jetson Nano Terminal 執行：

```bash
cat /etc/nv_tegra_release
python3 --version
df -h
free -h
```

建議設定最大效能模式：

```bash
sudo nvpmodel -m 0
sudo jetson_clocks
```

如果使用 2GB 版，先不要長時間開最大負載，散熱和電源要先確認。

## 5. 安裝基本工具

```bash
sudo apt update
sudo apt install -y python3-pip python3-opencv git v4l-utils minicom
python3 -m pip install --upgrade pip
python3 -m pip install -r vision/requirements.txt
```

確認 OpenCV：

```bash
python3 - <<'PY'
import cv2
print(cv2.__version__)
PY
```

## 6. 相機測試

USB 相機：

```bash
v4l2-ctl --list-devices
python3 vision/ball_tracker.py --camera 0 --show
```

CSI 相機可先使用 GStreamer pipeline，之後再把 pipeline 加到 `vision/ball_tracker.py` 的 camera source。

## 7. SSH 與開發方式

查 Jetson IP：

```bash
hostname -I
```

從電腦連線：

```bash
ssh <jetson_user>@<jetson_ip>
```

建議用 VS Code Remote SSH 編輯 Jetson 上的專案，或先在 Windows 編輯後用 Git 同步。

