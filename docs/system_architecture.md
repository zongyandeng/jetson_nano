# 系統架構與通訊協定

## 分工原則

Jetson Nano：

- 相機讀取。
- OpenCV/AI 影像辨識。
- 目標角度與距離估測。
- 是否可以發射的高階判斷。
- 紀錄照片、影片、FPS、錯誤案例。

MCU：

- 馬達 PWM / PID。
- 發射輪或彈簧機構流程。
- 限位開關。
- 緊急停止。
- 電池電壓與錯誤狀態回報。

## Jetson 到 MCU

使用單行 CSV，結尾為換行：

```text
CMD,target_seen,angle_error,distance_estimate,shoot_ready
```

範例：

```text
CMD,1,-4.25,1.80,0
CMD,1,0.75,1.42,1
CMD,0,0.00,0.00,0
```

欄位：

- `target_seen`: `1` 表示看到目標，`0` 表示沒看到。
- `angle_error`: 目標相對畫面中心的角度誤差，單位 degree；負數代表偏左，正數代表偏右。
- `distance_estimate`: 粗略距離，單位 meter；未知時用 `0.0`。
- `shoot_ready`: `1` 表示視覺條件允許發射；MCU 仍必須自行檢查安全條件。

## MCU 到 Jetson

```text
STAT,armed,rpm,limit_state,battery_voltage,error_code
```

範例：

```text
STAT,1,3200,0,11.8,0
STAT,0,0,1,10.9,3
```

欄位：

- `armed`: 發射系統是否允許運作。
- `rpm`: 發射輪轉速或等效速度。
- `limit_state`: 限位狀態，`0` 正常，`1` 觸發。
- `battery_voltage`: 電池電壓。
- `error_code`: `0` 正常，其他數值由 MCU 定義。

## 安全規則

- MCU 必須把 Jetson 命令當作建議，不可無條件執行。
- 超過 300 ms 沒收到 Jetson 命令，MCU 應進入安全狀態。
- 緊急停止必須硬體可用，不依賴 Jetson。
- `shoot_ready=1` 不代表一定發射，MCU 必須再確認模式、限位、轉速、電池和操作員允許。

