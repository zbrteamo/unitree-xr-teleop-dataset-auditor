#!/usr/bin/env python3
"""Zero-dependency unit test suite (10 tests) for audit_xr_teleop_episode.py."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict

from audit_xr_teleop_episode import audit_episode_data, main as auditor_main


def _make_valid_episode(n_frames: int = 6) -> Dict[str, Any]:
    frames = []
    for i in range(n_frames):
        ts = 1000.0 + i * (1000.0 / 30.0)
        frames.append(
            {
                "idx": i,
                "timestamp_ms": round(ts, 3),
                "camera_timestamp_ms": round(ts + 3.5, 3),
                "states": {
                    "upper_body": [0.1 * i, 0.2, -0.1, 0.0],
                    "lower_body": [0.0, 0.01 * i, -0.02, 0.05, 0.0, 0.0],
                    "left_hand": [0.1 + 0.01 * i, 0.2, 0.3],
                    "right_hand": [0.2 + 0.01 * i, 0.1, 0.4],
                },
                "actions": {
                    "upper_body_cmd": [0.1 * i, 0.2, -0.1, 0.0],
                    "r3_cmd": [0.2, 0.0, 0.05],
                },
            }
        )
    return {
        "synthetic_fixture": True,
        "status": "VERIFIED_SYNTHETIC",
        "info": {
            "robot_model": "Unitree G1 EDU (29-DOF)",
            "operation_mode": "HIGH_LEVEL_MOTION_TELEOP",
            "motion_mode": True,
            "fps": 30.0,
        },
        "data": frames,
    }


class TestAuditXrTeleopEpisode(unittest.TestCase):
    def test_valid_motion_mode_episode_passes(self) -> None:
        ep = _make_valid_episode()
        res = audit_episode_data(ep)
        self.assertTrue(res["passed"], res)
        self.assertEqual(res["frame_count"], 6)
        self.assertAlmostEqual(res["effective_fps"], 30.0, delta=0.5)

    def test_pending_bench_template_fails_closed(self) -> None:
        ep = _make_valid_episode()
        ep["status"] = "PENDING"
        ep["info"]["robot_model"] = "PENDING"
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("PENDING" in e for e in res["errors"]))

    def test_motion_mode_missing_lower_body_and_r3_cmd_rejected_issue342(self) -> None:
        ep = _make_valid_episode()
        del ep["data"][2]["states"]["lower_body"]
        del ep["data"][2]["actions"]["r3_cmd"]
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("lower-body" in e for e in res["errors"]))
        self.assertTrue(any("R3/base velocity" in e for e in res["errors"]))

    def test_missing_right_hand_snapshot_rejected_televuer18(self) -> None:
        ep = _make_valid_episode()
        del ep["data"][1]["states"]["right_hand"]
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("right_hand" in e for e in res["errors"]))

    def test_nan_in_hand_snapshot_rejected(self) -> None:
        ep = _make_valid_episode()
        ep["data"][3]["states"]["left_hand"][1] = float("nan")
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("left_hand" in e for e in res["errors"]))

    def test_frozen_identical_hand_snapshots_rejected(self) -> None:
        ep = _make_valid_episode(n_frames=6)
        for f in ep["data"]:
            f["states"]["left_hand"] = [0.5, 0.5, 0.5]
            f["states"]["right_hand"] = [0.2, 0.2, 0.2]
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("bit-identical" in e for e in res["errors"]))

    def test_missing_capture_timestamp_rejected_issue339(self) -> None:
        ep = _make_valid_episode()
        del ep["data"][0]["timestamp_ms"]
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("missing finite capture timestamp" in e for e in res["errors"]))

    def test_non_monotonic_timestamp_regression_rejected(self) -> None:
        ep = _make_valid_episode()
        ep["data"][4]["timestamp_ms"] = ep["data"][3]["timestamp_ms"] - 5.0
        res = audit_episode_data(ep)
        self.assertFalse(res["passed"])
        self.assertTrue(any("non-monotonic" in e for e in res["errors"]))

    def test_camera_to_state_skew_exceeding_20ms_rejected(self) -> None:
        ep = _make_valid_episode()
        ep["data"][2]["camera_timestamp_ms"] = ep["data"][2]["timestamp_ms"] + 45.0
        res = audit_episode_data(ep, max_skew_ms=20.0)
        self.assertFalse(res["passed"])
        self.assertTrue(any("camera-to-state skew" in e for e in res["errors"]))

    def test_cli_exit_codes_for_valid_and_fps_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ok_path = Path(td) / "ok.json"
            ok_path.write_text(json.dumps(_make_valid_episode()), encoding="utf-8")
            self.assertEqual(auditor_main(["--episode", str(ok_path)]), 0)

            drift_ep = copy.deepcopy(_make_valid_episode())
            drift_ep["info"]["fps"] = 60.0  # actual timestamps are 30 Hz -> 50% drift
            drift_path = Path(td) / "drift.json"
            drift_path.write_text(json.dumps(drift_ep), encoding="utf-8")
            self.assertEqual(auditor_main(["--episode", str(drift_path)]), 1)


if __name__ == "__main__":
    unittest.main()
