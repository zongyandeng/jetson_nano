# MCU

MCU 端負責即時控制與安全。這裡提供 Arduino 相容範例，接收 Jetson Nano 傳來的 `CMD`，並回傳 `STAT`。

## 建議接法

- Jetson Nano USB -> MCU USB：最簡單，會出現 `/dev/ttyACM0` 或 `/dev/ttyUSB0`。
- Jetson Nano UART -> MCU UART：需要確認 3.3V 邏輯電平，避免直接接 5V UART。

## 安全原則

- Jetson 的 `shoot_ready=1` 只是建議，MCU 必須自行確認緊急停止、限位、轉速和模式。
- 超過 300 ms 沒收到命令，MCU 進入安全狀態。
- 發射機構第一次測試請不要裝球，先測馬達與限位。

## 上傳

1. 用 Arduino IDE 開啟 `mcu/arduino_tel_robot_assist/arduino_tel_robot_assist.ino`。
2. 選擇你的板子與連接埠。
3. 上傳後打開 Serial Monitor，鮑率設 `115200`。
4. 手動送入：

   ```text
   CMD,1,0.50,1.20,1
   ```

5. 應看到類似：

   ```text
   STAT,1,0,0,12.0,0
   ```

