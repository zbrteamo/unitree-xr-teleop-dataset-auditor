#!/usr/bin/env python3
"""Read-only, zero-dependency offline auditor for Unitree xr_teleoperate / televuer episodes.

Catches five high-frequency dataset integrity failures before imitation-learning training:
  1. Missing `--motion` lower-body states or R3 locomotion velocity commands (xr_teleoperate#342).
  2. Partial/missing left-or-right hand tracking snapshots, non-finite values, or frozen
     identical hand buffers across frames (televuer#18/#19).
  3. Missing per-frame capture timestamps (`timestamp_ms` / `timestamp_s`) or non-monotonic
     timestamp drift making declared FPS unverifiable (xr_teleoperate#339).
  4. Camera-to-state timestamp skew or actual-vs-declared FPS drift exceeding thresholds.
  5. Unfilled `PENDING` bench templates or missing initial robot operation mode (xr_teleoperate#334).

Strictly read-only: never writes files, never connects to a robot, never issues motion commands.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


def _all_finite_numbers(values: Any) -> bool:
    if not isinstance(values, list) or len(values) == 0:
        return False
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
        if not math.isfinite(float(v)):
            return False
    return True


def _extract_timestamp_ms(frame: Dict[str, Any]) -> Optional[float]:
    if "timestamp_ms" in frame and frame["timestamp_ms"] is not None:
        v = frame["timestamp_ms"]
        if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)):
            return float(v)
        return None
    if "timestamp_s" in frame and frame["timestamp_s"] is not None:
        v = frame["timestamp_s"]
        if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)):
            return float(v) * 1000.0
        return None
    return None


def audit_episode_data(
    payload: Dict[str, Any],
    require_motion_mode: bool = False,
    max_dt_ms: float = 80.0,
    max_skew_ms: float = 20.0,
    fps_tol_pct: float = 15.0,
    allow_static_hands: bool = False,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    if not isinstance(payload, dict):
        return {"passed": False, "errors": ["Episode JSON root must be an object"], "warnings": []}

    status = str(payload.get("status") or "").strip().upper()
    if status == "PENDING":
        errors.append("Episode record status is PENDING; populate observed teleoperation telemetry before acceptance")

    info = payload.get("info")
    if not isinstance(info, dict):
        errors.append("Missing required `info` metadata object")
        info = {}

    robot_model = str(info.get("robot_model") or "").strip()
    if not robot_model or robot_model.upper() == "PENDING":
        errors.append("Missing or PENDING `info.robot_model` (specify e.g. Unitree G1 EDU, R1, or H2)")

    op_mode = str(info.get("operation_mode") or "").strip()
    if not op_mode or op_mode.upper() == "PENDING":
        errors.append(
            "Missing or PENDING `info.operation_mode` (verify physical robot startup mode per xr_teleoperate#334)"
        )

    motion_mode = bool(info.get("motion_mode", False)) or require_motion_mode
    declared_fps = info.get("fps")
    if declared_fps is not None:
        if isinstance(declared_fps, bool) or not isinstance(declared_fps, (int, float)) or float(declared_fps) <= 0:
            errors.append(f"Invalid `info.fps`={declared_fps!r}; expected positive number")
            declared_fps = None
        else:
            declared_fps = float(declared_fps)

    frames = payload.get("data")
    if not isinstance(frames, list) or len(frames) < 2:
        errors.append("Episode `data` must contain at least 2 recorded frames")
        return {
            "robot_model": robot_model or None,
            "motion_mode_checked": motion_mode,
            "frame_count": len(frames) if isinstance(frames, list) else 0,
            "passed": False,
            "errors": errors,
            "warnings": warnings,
        }

    timestamps_ms: List[float] = []
    max_observed_dt_ms = 0.0
    max_observed_skew_ms = 0.0
    left_hand_dim: Optional[int] = None
    right_hand_dim: Optional[int] = None
    hand_signatures: List[str] = []

    for idx, frame in enumerate(frames):
        if not isinstance(frame, dict):
            errors.append(f"Frame[{idx}] is not a JSON object")
            continue

        # 1. Per-frame capture timestamp check (xr_teleoperate#339)
        ts_ms = _extract_timestamp_ms(frame)
        if ts_ms is None:
            errors.append(
                f"Frame[{idx}] missing finite capture timestamp (`timestamp_ms` or `timestamp_s`; see xr_teleoperate#339)"
            )
        else:
            if timestamps_ms:
                dt = ts_ms - timestamps_ms[-1]
                if dt <= 0:
                    errors.append(
                        f"Frame[{idx}] non-monotonic timestamp regression/duplicate (dt={dt:.3f} ms)"
                    )
                else:
                    max_observed_dt_ms = max(max_observed_dt_ms, dt)
                    if dt > max_dt_ms:
                        errors.append(
                            f"Frame[{idx}] inter-frame gap dt={dt:.2f} ms exceeds max_dt_ms={max_dt_ms} ms"
                        )
            timestamps_ms.append(ts_ms)

        # 2. Camera-to-state timestamp skew check
        cam_ts = frame.get("camera_timestamp_ms")
        if cam_ts is not None and ts_ms is not None:
            if isinstance(cam_ts, bool) or not isinstance(cam_ts, (int, float)) or not math.isfinite(float(cam_ts)):
                errors.append(f"Frame[{idx}] has non-finite camera_timestamp_ms")
            else:
                skew = abs(float(cam_ts) - ts_ms)
                max_observed_skew_ms = max(max_observed_skew_ms, skew)
                if skew > max_skew_ms:
                    errors.append(
                        f"Frame[{idx}] camera-to-state skew={skew:.2f} ms exceeds max_skew_ms={max_skew_ms} ms"
                    )

        states = frame.get("states") if isinstance(frame.get("states"), dict) else {}
        actions = frame.get("actions") if isinstance(frame.get("actions"), dict) else {}

        # 3. `--motion` lower-body & R3 locomotion completeness check (xr_teleoperate#342)
        if motion_mode:
            lower_body = states.get("lower_body") or states.get("leg_q")
            r3_cmd = actions.get("r3_cmd") or actions.get("base_vel_cmd")
            if not _all_finite_numbers(lower_body):
                errors.append(
                    f"Frame[{idx}] --motion mode missing valid finite lower-body states (`states.lower_body` / `states.leg_q`; see xr_teleoperate#342)"
                )
            if not _all_finite_numbers(r3_cmd):
                errors.append(
                    f"Frame[{idx}] --motion mode missing valid finite R3/base velocity command (`actions.r3_cmd` / `actions.base_vel_cmd`; see xr_teleoperate#342)"
                )

        # 4. Left & right hand snapshot completeness & finite check (televuer#18/#19)
        lh = states.get("left_hand")
        rh = states.get("right_hand")
        if not _all_finite_numbers(lh):
            errors.append(
                f"Frame[{idx}] missing or non-finite `states.left_hand` snapshot (see televuer#18/#19)"
            )
        else:
            if left_hand_dim is None:
                left_hand_dim = len(lh)
            elif len(lh) != left_hand_dim:
                errors.append(f"Frame[{idx}] `states.left_hand` dim={len(lh)} != expected {left_hand_dim}")

        if not _all_finite_numbers(rh):
            errors.append(
                f"Frame[{idx}] missing or non-finite `states.right_hand` snapshot (see televuer#18/#19)"
            )
        else:
            if right_hand_dim is None:
                right_hand_dim = len(rh)
            elif len(rh) != right_hand_dim:
                errors.append(f"Frame[{idx}] `states.right_hand` dim={len(rh)} != expected {right_hand_dim}")

        if _all_finite_numbers(lh) and _all_finite_numbers(rh):
            hand_signatures.append(json.dumps([lh, rh]))

    # 5. Stale/frozen hand snapshot detector across entire episode
    if not allow_static_hands and len(hand_signatures) >= 5 and len(set(hand_signatures)) == 1:
        errors.append(
            f"All {len(hand_signatures)} hand snapshots are bit-identical (possible frozen televuer hand buffer; pass --allow-static-hands only if intentional)"
        )

    # 6. Effective FPS vs declared FPS verification
    effective_fps: Optional[float] = None
    if len(timestamps_ms) >= 2:
        span_ms = timestamps_ms[-1] - timestamps_ms[0]
        if span_ms > 0:
            effective_fps = (len(timestamps_ms) - 1) / (span_ms / 1000.0)
            if declared_fps is not None:
                drift_pct = abs(effective_fps - declared_fps) / declared_fps * 100.0
                if drift_pct > fps_tol_pct:
                    errors.append(
                        f"Effective FPS ({effective_fps:.2f}) drifts {drift_pct:.1f}% from declared info.fps ({declared_fps:.2f}) > {fps_tol_pct}%"
                    )

    return {
        "robot_model": robot_model or None,
        "operation_mode": op_mode or None,
        "motion_mode_checked": motion_mode,
        "frame_count": len(frames),
        "declared_fps": declared_fps,
        "effective_fps": round(effective_fps, 2) if effective_fps is not None else None,
        "max_observed_dt_ms": round(max_observed_dt_ms, 3),
        "max_observed_skew_ms": round(max_observed_skew_ms, 3),
        "left_hand_dim": left_hand_dim,
        "right_hand_dim": right_hand_dim,
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only, fail-closed Unitree xr_teleoperate / televuer episode JSON auditor."
    )
    parser.add_argument("--episode", required=True, help="Path to recorded episode data.json")
    parser.add_argument(
        "--require-motion-mode",
        action="store_true",
        help="Enforce --motion lower-body state & R3 velocity command checks even if info.motion_mode is false",
    )
    parser.add_argument("--max-dt-ms", type=float, default=80.0, help="Max allowed inter-frame dt in ms (default: 80)")
    parser.add_argument("--max-skew-ms", type=float, default=20.0, help="Max camera-to-state skew in ms (default: 20)")
    parser.add_argument("--fps-tol-pct", type=float, default=15.0, help="Max declared vs effective FPS drift % (default: 15)")
    parser.add_argument("--allow-static-hands", action="store_true", help="Allow bit-identical hand snapshots across frames")
    args = parser.parse_args(list(argv) if argv is not None else None)

    p = Path(args.episode)
    if not p.exists() or not p.is_file():
        print(json.dumps({"file": str(p), "passed": False, "errors": [f"Episode file not found: {p}"]}, indent=2))
        return 1

    try:
        payload = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        print(json.dumps({"file": str(p), "passed": False, "errors": [f"Invalid JSON: {exc}"]}, indent=2))
        return 1

    result = audit_episode_data(
        payload,
        require_motion_mode=args.require_motion_mode,
        max_dt_ms=args.max_dt_ms,
        max_skew_ms=args.max_skew_ms,
        fps_tol_pct=args.fps_tol_pct,
        allow_static_hands=args.allow_static_hands,
    )
    result["file"] = str(p)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
