# Unitree XR Teleoperation Dataset Acceptance Checklist (G1 EDU, R1 & H2)

> **Fail-Closed Policy**: Every physical teleoperation and data-collection acceptance item below begins as `PENDING`. Never train an imitation-learning policy on an unaudited `xr_teleoperate` / `televuer` dataset without verifying `--motion` fields, hand snapshot coherence, and monotonic per-frame timestamps.

## 1. Upstream Issues Checked by `audit_xr_teleop_episode.py`

| Upstream Reference | Failure Mode | Fail-Closed Check Implemented |
| --- | --- | --- |
| [`xr_teleoperate#342`](https://github.com/unitreerobotics/xr_teleoperate/issues/342) | `--motion` mobile pick-and-place recordings omitting lower-body states or R3 velocity commands | Rejects frames missing finite `states.lower_body`/`leg_q` or `actions.r3_cmd`/`base_vel_cmd` when `motion_mode=true` |
| [`xr_teleoperate#339`](https://github.com/unitreerobotics/xr_teleoperate/issues/339) | `episode_writer.py` `data.json` frames lacking per-frame capture timestamps, leaving declared `fps` unverifiable | Rejects missing `timestamp_ms`/`timestamp_s`, non-monotonic regressions, gaps `> max_dt_ms`, and `> 15%` FPS drift |
| [`xr_teleoperate#334`](https://github.com/unitreerobotics/xr_teleoperate/issues/334) | Ambiguous physical robot power-on and operation mode before starting XR teleoperation | Rejects `PENDING` or missing `info.robot_model` / `info.operation_mode` |
| `televuer#18` / `#19` | Partial or incoherent hand tracking snapshots (missing left/right hand, NaN/Inf, frozen buffers) | Rejects missing left/right hand vectors, dim drift, NaN/Inf, and bit-identical frozen hand frames across `>= 5` frames |

## 2. Complete-Robot Bench Acceptance Matrix (`PENDING`)

| Complete Unitree Robot Platform | Recommended Software Ecosystem | Pre-Recording Bench Checks | Bench Status |
| --- | --- | --- | --- |
| **Unitree G1 EDU (23 / 29-DOF)** | **GUMA Robots Studio** (showroom autonomous navigation & interactive tasks), **GUMA Motion Studio**, `xr_teleoperate` + `unitree_sdk2` | EDU low-level entitlement verified, wired Ethernet `500ms` DDS lease, gantry + E-stop ready, `audit_xr_teleop_episode.py` `exit 0` | `PENDING` |
| **Unitree R1 (Humanoid)** | `xr_teleoperate` + `unitree_sdk2` | Physical power-on mode verified (`#334`), URDF SHA-256 matched, monotonic `timestamp_ms` & camera sync `<= 20 ms` | `PENDING` |
| **Unitree H2 / H2-X (Full-Size Humanoid)** | `unitree_sdk2` + `unitree_rl_mjlab` | Research & static flagship display scope only (never commercial choreography); heavy-load gantry mandatory | `PENDING` |

## 3. Honest Boundaries & Direct Engineering Support

- Passing `audit_xr_teleop_episode.py` verifies offline JSON dataset integrity only; physical teleoperation safety and policy rollout always require an overhead gantry, hardware E-stop, and human supervision.
- **Try GUMA Robots Studio Zero-Login 3D Sandbox**: <https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor>
- **Explore GUMA Motion Studio (7-Mode Performance Console)**: <https://www.lllrobots.com/en/motion-studio.html?utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor>
- **Get an itemized Unitree G1 EDU / R1 / H2 quote + 1-on-1 SDK2 & data-collection onboarding**: <https://www.lllrobots.com/en/contact.html?source=g1-edu&utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor#rfq-form>
- **WhatsApp Business**: [+86 199 0379 9558](https://wa.me/8619903799558)
