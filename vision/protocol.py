from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class JetsonCommand:
    target_seen: bool
    angle_error: float
    distance_estimate: float
    shoot_ready: bool

    def to_csv(self) -> str:
        return (
            "CMD,"
            f"{int(self.target_seen)},"
            f"{self.angle_error:.2f},"
            f"{self.distance_estimate:.2f},"
            f"{int(self.shoot_ready)}"
        )


@dataclass(frozen=True)
class McuStatus:
    armed: bool
    rpm: int
    limit_state: int
    battery_voltage: float
    error_code: int


def parse_mcu_status(line: str) -> McuStatus:
    parts = line.strip().split(",")
    if len(parts) != 6 or parts[0] != "STAT":
        raise ValueError(f"invalid MCU status line: {line!r}")

    return McuStatus(
        armed=bool(int(parts[1])),
        rpm=int(parts[2]),
        limit_state=int(parts[3]),
        battery_voltage=float(parts[4]),
        error_code=int(parts[5]),
    )


def make_safe_command() -> JetsonCommand:
    return JetsonCommand(
        target_seen=False,
        angle_error=0.0,
        distance_estimate=0.0,
        shoot_ready=False,
    )

