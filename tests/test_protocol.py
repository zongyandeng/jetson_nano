import unittest

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vision"))

from protocol import JetsonCommand, make_safe_command, parse_mcu_status


class ProtocolTest(unittest.TestCase):
    def test_command_csv_format(self):
        command = JetsonCommand(
            target_seen=True,
            angle_error=-4.253,
            distance_estimate=1.796,
            shoot_ready=False,
        )
        self.assertEqual(command.to_csv(), "CMD,1,-4.25,1.80,0")

    def test_safe_command(self):
        self.assertEqual(make_safe_command().to_csv(), "CMD,0,0.00,0.00,0")

    def test_parse_status(self):
        status = parse_mcu_status("STAT,1,3200,0,11.8,0")
        self.assertTrue(status.armed)
        self.assertEqual(status.rpm, 3200)
        self.assertEqual(status.limit_state, 0)
        self.assertEqual(status.battery_voltage, 11.8)
        self.assertEqual(status.error_code, 0)

    def test_parse_status_rejects_bad_line(self):
        with self.assertRaises(ValueError):
            parse_mcu_status("BAD,1,2,3")


if __name__ == "__main__":
    unittest.main()

