# Jetson Nano TEL Robot Combat 2026 Workspace

這個專案是為 2026 TEL Robot Combat 東京威力科創機器人大賽準備的 Jetson Nano 工作區。目標不是讓 Jetson Nano 直接控制所有馬達，而是讓它負責 AI 影像辨識、瞄準輔助、資料紀錄與高階決策，再把簡單命令傳給 Arduino / STM32 / ESP32 等控制板。

## 專案目標

- 建立 Jetson Nano 開發環境。
- 完成相機讀取、FPS 顯示、拍照紀錄與 OpenCV 目標偵測。
- 定義 Jetson 與 MCU 的簡單通訊格式。
- 製作棒球投射機器人的 AI 視覺輔助原型。
- 累積報名計畫書、工作日誌、成果報告和影片素材。

## 建議架構

```text
USB/CSI Camera
     |
     v
Jetson Nano: OpenCV / AI vision / aiming decision / logging
     |
     | USB Serial or UART
     v
MCU: safety interlock / motor PID / launcher sequence / emergency stop
     |
     v
Motor driver / launcher / sensors
```

Jetson Nano 適合做視覺與判斷；馬達即時控制、安全停止、限位開關和發射流程，請放在 MCU 端，這樣比賽時比較穩。

## 資料夾

- `docs/`: 環境建置、比賽時程、架構、測試計畫、報告模板。
- `vision/`: Jetson Nano 上執行的 Python/OpenCV 範例。
- `mcu/`: Arduino 相容的 MCU 範例程式。
- `tests/`: 不依賴 Jetson 硬體的基本測試。
- `logs/`: 測試紀錄、照片、影片與失敗案例。

## 立即開始

1. 先看 [Jetson Nano 環境建置](docs/setup_jetson_nano.md)。
2. 再看 [比賽準備路線圖](docs/competition_roadmap.md)。
3. 在 Jetson Nano 上安裝 Python 套件：

   ```bash
   cd vision
   python3 -m pip install -r requirements.txt
   ```

4. 測試相機與視覺 demo：

   ```bash
   python3 vision/ball_tracker.py --camera 0 --show
   ```

5. 若接上 MCU，可加上序列埠：

   ```bash
   python3 vision/ball_tracker.py --camera 0 --serial /dev/ttyACM0 --baud 115200 --show
   ```

## GitHub 工作習慣

目前這個資料夾還沒有 `.git`。等你要正式 git 化時，建議：

```bash
git init
git add .
git commit -m "Initialize Jetson Nano TEL Robot Combat workspace"
git branch -M main
git remote add origin <你的 GitHub repo URL>
git push -u origin main
```

之後每次完成可用變更：

```bash
git status
git add .
git commit -m "Describe the change"
git push
```

