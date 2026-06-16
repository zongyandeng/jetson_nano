# Vision

Jetson Nano 端的視覺程式放在這裡。第一版使用 OpenCV HSV 顏色篩選與輪廓偵測，適合先做最小可用 demo：看到球或目標標記、估算畫面中心偏差、判斷是否可以發射，並把命令傳給 MCU。

## 安裝

在 Jetson Nano 上：

```bash
python3 -m pip install -r vision/requirements.txt
```

如果已經用 `apt install python3-opencv` 安裝 OpenCV，`requirements.txt` 的 OpenCV 套件可以先不裝，避免在 Nano 上編譯太久。

## 基本相機測試

```bash
python3 vision/ball_tracker.py --camera 0 --show
```

## 儲存偵測畫面

```bash
python3 vision/ball_tracker.py --camera 0 --show --save-dir logs/captures
```

按 `s` 可儲存目前畫面，按 `q` 離開。

## 傳送命令給 MCU

```bash
python3 vision/ball_tracker.py --camera 0 --serial /dev/ttyACM0 --baud 115200 --show
```

送出的格式請看 `docs/system_architecture.md`。

## 調整顏色

預設 HSV 設定偏向偵測白色/亮色球。比賽場地如果背景太亮，請複製 `config.example.json` 成 `config.local.json`，調整 HSV 範圍後執行：

```bash
python3 vision/ball_tracker.py --config vision/config.local.json --show
```

