from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np

try:
    import serial
except ImportError:  # pragma: no cover - serial is optional for camera-only tests
    serial = None

from protocol import JetsonCommand, make_safe_command, parse_mcu_status


DEFAULT_CONFIG: dict[str, Any] = {
    "hsv_lower": [0, 0, 145],
    "hsv_upper": [179, 80, 255],
    "min_area": 400,
    "focal_length_px": 700.0,
    "target_real_width_m": 0.073,
    "horizontal_fov_deg": 62.2,
    "shoot_angle_tolerance_deg": 2.0,
    "shoot_min_distance_m": 0.4,
    "shoot_max_distance_m": 3.0,
}


def load_config(path: str | None) -> dict[str, Any]:
    config = dict(DEFAULT_CONFIG)
    if path:
        with open(path, "r", encoding="utf-8") as f:
            config.update(json.load(f))
    return config


def open_camera(source: str | int) -> cv2.VideoCapture:
    capture = cv2.VideoCapture(source)
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    capture.set(cv2.CAP_PROP_FPS, 30)
    return capture


def estimate_distance(real_width_m: float, focal_length_px: float, observed_width_px: float) -> float:
    if observed_width_px <= 0:
        return 0.0
    return (real_width_m * focal_length_px) / observed_width_px


def find_target(frame: np.ndarray, config: dict[str, Any]) -> tuple[dict[str, float] | None, np.ndarray]:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower = np.array(config["hsv_lower"], dtype=np.uint8)
    upper = np.array(config["hsv_upper"], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.erode(mask, None, iterations=1)
    mask = cv2.dilate(mask, None, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None, mask

    contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(contour)
    if area < float(config["min_area"]):
        return None, mask

    (x, y), radius = cv2.minEnclosingCircle(contour)
    x_pos, y_pos, width, height = cv2.boundingRect(contour)
    observed_width = float(max(width, height, radius * 2.0))
    distance = estimate_distance(
        float(config["target_real_width_m"]),
        float(config["focal_length_px"]),
        observed_width,
    )

    return {
        "x": float(x),
        "y": float(y),
        "radius": float(radius),
        "area": float(area),
        "distance": float(distance),
        "x_pos": float(x_pos),
        "y_pos": float(y_pos),
        "width": float(width),
        "height": float(height),
    }, mask


def build_command(target: dict[str, float] | None, frame_width: int, config: dict[str, Any]) -> JetsonCommand:
    if target is None:
        return make_safe_command()

    center_error_px = target["x"] - (frame_width / 2.0)
    angle_per_px = float(config["horizontal_fov_deg"]) / float(frame_width)
    angle_error = center_error_px * angle_per_px
    distance = target["distance"]
    shoot_ready = (
        abs(angle_error) <= float(config["shoot_angle_tolerance_deg"])
        and float(config["shoot_min_distance_m"]) <= distance <= float(config["shoot_max_distance_m"])
    )
    return JetsonCommand(True, angle_error, distance, shoot_ready)


def draw_overlay(frame: np.ndarray, target: dict[str, float] | None, command: JetsonCommand, fps: float) -> None:
    height, width = frame.shape[:2]
    cv2.line(frame, (width // 2, 0), (width // 2, height), (255, 255, 0), 1)

    if target:
        center = (int(target["x"]), int(target["y"]))
        radius = int(target["radius"])
        cv2.circle(frame, center, radius, (0, 255, 0), 2)
        cv2.circle(frame, center, 3, (0, 0, 255), -1)

    lines = [
        f"FPS: {fps:.1f}",
        f"target_seen: {int(command.target_seen)}",
        f"angle_error: {command.angle_error:.2f} deg",
        f"distance: {command.distance_estimate:.2f} m",
        f"shoot_ready: {int(command.shoot_ready)}",
    ]
    for index, text in enumerate(lines):
        cv2.putText(
            frame,
            text,
            (12, 26 + index * 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.62,
            (20, 20, 20),
            3,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            text,
            (12, 26 + index * 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.62,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )


def parse_camera(value: str) -> str | int:
    if value.isdigit():
        return int(value)
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Jetson Nano OpenCV target tracker for TEL Robot Combat.")
    parser.add_argument("--camera", default="0", help="Camera index, video path, or stream URL.")
    parser.add_argument("--config", help="Path to JSON config.")
    parser.add_argument("--serial", help="MCU serial device, for example /dev/ttyACM0.")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--show", action="store_true", help="Show preview window.")
    parser.add_argument("--save-dir", help="Directory for frames saved by pressing s.")
    parser.add_argument("--send-interval", type=float, default=0.075, help="Seconds between MCU commands.")
    args = parser.parse_args()

    config = load_config(args.config)
    capture = open_camera(parse_camera(args.camera))
    if not capture.isOpened():
        raise RuntimeError(f"could not open camera source: {args.camera}")

    serial_port = None
    if args.serial:
        if serial is None:
            raise RuntimeError("pyserial is not installed. Run: python3 -m pip install pyserial")
        serial_port = serial.Serial(args.serial, args.baud, timeout=0.001)

    save_dir = Path(args.save_dir) if args.save_dir else None
    if save_dir:
        save_dir.mkdir(parents=True, exist_ok=True)

    frame_count = 0
    fps = 0.0
    last_fps_time = time.perf_counter()
    last_send_time = 0.0
    last_status = None

    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                print("camera frame read failed")
                return 1

            target, _mask = find_target(frame, config)
            command = build_command(target, frame.shape[1], config)

            frame_count += 1
            now = time.perf_counter()
            elapsed = now - last_fps_time
            if elapsed >= 1.0:
                fps = frame_count / elapsed
                frame_count = 0
                last_fps_time = now

            if serial_port and now - last_send_time >= args.send_interval:
                serial_port.write((command.to_csv() + "\n").encode("ascii"))
                last_send_time = now
                line = serial_port.readline().decode("ascii", errors="ignore").strip()
                if line:
                    try:
                        last_status = parse_mcu_status(line)
                    except ValueError:
                        print(f"ignored MCU line: {line}")

            draw_overlay(frame, target, command, fps)
            if last_status:
                status_text = (
                    f"MCU armed={int(last_status.armed)} rpm={last_status.rpm} "
                    f"bat={last_status.battery_voltage:.1f} err={last_status.error_code}"
                )
                cv2.putText(frame, status_text, (12, frame.shape[0] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

            if args.show:
                cv2.imshow("TEL Robot Combat Vision", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                if key == ord("s") and save_dir:
                    filename = save_dir / f"capture_{time.strftime('%Y%m%d_%H%M%S')}.jpg"
                    cv2.imwrite(str(filename), frame)
                    print(f"saved {filename}")
            else:
                print(command.to_csv())
                time.sleep(0.03)

    finally:
        capture.release()
        if serial_port:
            serial_port.close()
        if args.show:
            cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

