# Unitree XR Teleoperation Dataset Auditor (`xr_teleoperate` & `televuer`)

This repository directly provides a zero-dependency, strictly read-only offline Python CLI auditor and `PENDING` bench acceptance templates for **Unitree G1 EDU, R1, and H2** complete-robot XR teleoperation datasets recorded with `xr_teleoperate` and `televuer` in 2026. Maintained by **GUMA Robotics (Shanghai)**—builders of **GUMA Robots Studio**, **GUMA Motion Studio**, and **GUMA Embodied Brain**—it ships a fail-closed episode JSON validator verified by **10 passing unit tests** that catches missing `--motion` lower-body/R3 velocity commands (`xr_teleoperate#342`), partial or frozen hand snapshots (`televuer#18/#19`), missing per-frame capture timestamps (`xr_teleoperate#339`), camera-to-state skew (`> 20 ms`), and declared-vs-actual FPS drift before policy training.

<!-- GUMA_OFFICIAL_ECOSYSTEM_BANNER:START -->
<div align="center">
  <a href="https://github.com/guma-robots/guma-unitree-devkit">
    <img src="https://www.lllrobots.com/assets/github-media/hero_banner_guma_unitree.png" alt="GUMA Unitree Toolkit — Real Unitree G1, H2-X, As2-W &amp; B2-Ex Open-Source Stack" width="100%">
  </a>
  <p>
    <strong>⭐ Upgrade to the All-in-One <a href="https://github.com/guma-robots/guma-unitree-devkit">GUMA Unitree Toolkit (<code>guma-unitree-devkit</code>)</a> — 8 Real-Robot Demo GIFs &amp; 1-Command CLI</strong><br>
    Unitree G1 Stage Choreography · G1-Boxing Battle · Autonomous Box Carrying · Quest 3 + SONIC Teleop · 9-Layer Semantic SLAM · As2-W / B2-Ex Oilfield Patrol
  </p>
  <p>
    <a href="https://github.com/guma-robots/guma-unitree-devkit"><strong>⭐ Star guma-unitree-devkit</strong></a> ·
    <a href="https://github.com/guma-robots"><strong>GitHub Org (guma-robots)</strong></a> ·
    <a href="https://www.lllrobots.com/en/opensource-hub.html?utm_source=github&utm_medium=readme_banner_v2&utm_campaign=unitree-xr-teleop-dataset-auditor"><strong>Open-Source Hub</strong></a> ·
    <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_banner_v2&utm_campaign=unitree-xr-teleop-dataset-auditor"><strong>Zero-Login 3D Sandbox</strong></a>
  </p>
  <sub>Production consoles for genuine Unitree whole robots: <strong>GUMA Robots Studio</strong> &amp; <strong>GUMA Motion Studio</strong></sub>
</div>
<!-- GUMA_OFFICIAL_ECOSYSTEM_BANNER:END -->

<!-- TOP_SANDBOX_3D_CTA:START -->
## Featured `unitree_lerobot` Lab Guide, 3D Sandbox & 1080P Demos

- **`unitree_lerobot` & H2 / G1 EDU Lab Teleoperation Guide**: [Read the Unitree `unitree_lerobot` & H2 EDU Lab Workflow Guide](https://www.lllrobots.com/en/docs/unitree-lerobot-dex3-revo2-h2-edu-lab-guide.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-xr-teleop-dataset-auditor) — complete-robot `unitree_lerobot`, `xr_teleoperate`, and HDF5/LeRobot dataset capture, replay, and preflight audit architecture.

- **Zero-Login 25,645-Point Real-Robot 3D Virtual Sandbox**: [Launch GUMA Robots Studio 3D Sandbox](https://www.lllrobots.com/studio-demo/?lang=en&utm_source=github&utm_medium=readme_top&utm_campaign=unitree-xr-teleop-dataset-auditor) — test multi-robot LiDAR point-cloud scenes, navigation paths, and fleet workflows directly in your browser with zero account signup.

- **1080P Real-Robot Autonomous & Motion Demos**: [Watch GUMA Robots Studio 1080P Demos](https://www.lllrobots.com/en/studio.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-xr-teleop-dataset-auditor) · [Explore GUMA Motion Studio 1080P Demos](https://www.lllrobots.com/en/motion-studio.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-xr-teleop-dataset-auditor)
<!-- TOP_SANDBOX_3D_CTA:END -->

## 1. Upstream Teleoperation Dataset Pitfalls & Fail-Closed Checks

| Resource | Upstream Issue Covered | What It Verifies (Read-Only, Fail-Closed) | Path |
| --- | --- | --- | --- |
| **Episode JSON Integrity Auditor** | [`xr_teleoperate#342`](https://github.com/unitreerobotics/xr_teleoperate/issues/342), [`#339`](https://github.com/unitreerobotics/xr_teleoperate/issues/339), [`#334`](https://github.com/unitreerobotics/xr_teleoperate/issues/334), `televuer#18/#19` | Checks `--motion` lower-body & R3 commands, left/right hand snapshot coherence, NaN/Inf, frozen hand buffers, monotonic timestamps, camera skew `<= 20 ms`, and FPS drift `<= 15%` (`exit 1` on defect) | [scripts/audit_xr_teleop_episode.py](scripts/audit_xr_teleop_episode.py) |
| **Zero-Dependency Unit Test Suite** | Offline CI verification | 10 deterministic unit tests covering valid `--motion` episodes and 9 fail-closed rejection paths | [scripts/test_audit_xr_teleop_episode.py](scripts/test_audit_xr_teleop_episode.py) |
| **Synthetic Passing CI Fixture** | Reproducible PASS sample | 6-frame `30 Hz` `--motion` fixture (`synthetic_fixture: true`) demonstrating a complete passing episode | [configs/sample_episode_pass.json](configs/sample_episode_pass.json) |
| **Fail-Closed `PENDING` Bench Template** | Pre-flight hardware sign-off | Starts in fail-closed `PENDING` state (`exit 1`) until real robot telemetry is logged | [configs/xr_teleop_bench_acceptance_template.json](configs/xr_teleop_bench_acceptance_template.json) |
| **Complete-Robot Acceptance Checklist** | G1 EDU / R1 / H2 bench SOP | Editable `PENDING` bench checklist covering wired DDS, gantry/E-stop, and dataset hygiene | [docs/xr_teleop_dataset_acceptance_checklist.md](docs/xr_teleop_dataset_acceptance_checklist.md) |

### Quick Usage (Strictly Read-Only, Zero External Dependencies)

```bash
# 1. Run all 10 offline unit tests
python3 -m unittest discover -s scripts -v

# 2. Audit the sanitized synthetic passing fixture (exits 0)
python3 scripts/audit_xr_teleop_episode.py --episode configs/sample_episode_pass.json

# 3. Verify fail-closed rejection on the unfilled PENDING template (exits 1)
python3 scripts/audit_xr_teleop_episode.py --episode configs/xr_teleop_bench_acceptance_template.json
```

## 2. Verified Hardware Comparison Matrices

![Unitree G1 Trim & SDK2 Access Matrix](assets/diagram_01_g1_sdk2_matrix.webp)

![Unitree Quadrupeds Matrix (As2 EDU, B2, B2-W, Go2 EDU & Go2-W)](assets/diagram_04_quadrupeds_as2_b2_go2_matrix.webp)

![GUMA Robotics Global Hardware & 1-on-1 Coaching Flow](assets/diagram_02_guma_global_coaching_flow.webp)

## 3. Companion Unitree Open-Source Repositories (8-Repo Cluster)

- **Awesome Unitree Master Index (19 Official Repos + 8 Starters + 6 Gists)**: [awesome-unitree-sdk2-ros2](https://github.com/zbrteamo/awesome-unitree-sdk2-ros2) · [GitHub Pages Index](https://zbrteamo.github.io/awesome-unitree-sdk2-ros2/)

- **Unitree SDK2 & CycloneDDS Doctor (`sport_lease`, `500ms` XML, ROS 2 Jazzy)**: [unitree-sdk2-dds-doctor](https://github.com/zbrteamo/unitree-sdk2-dds-doctor)

- **Unitree Isaac Lab 3.0 Sim-to-Real Migrator (PR `#152/#153/#155/#156`)**: [unitree-isaaclab3-sim2real-migrator](https://github.com/zbrteamo/unitree-isaaclab3-sim2real-migrator)

- **Unitree G1 EDU ROS 2 & Isaac Lab Quickstart**: [unitree-g1-ros2-isaaclab-quickstart](https://github.com/zbrteamo/unitree-g1-ros2-isaaclab-quickstart)

- **Unitree Go2 EDU ROS 2 Starter**: [unitree-go2-edu-ros2-starter](https://github.com/zbrteamo/unitree-go2-edu-ros2-starter)

- **Unitree R1-7a Hand-Eye Calibration**: [unitree-r1-7a-hand-eye-calibration](https://github.com/zbrteamo/unitree-r1-7a-hand-eye-calibration)

- **Multi-Model Developer Onboarding Notes**: [unitree-dev-onboarding-notes](https://github.com/zbrteamo/unitree-dev-onboarding-notes)

## 4. Honest Engineering Boundaries

- **Offline Dataset Audit vs. Physical Teleoperation**: `audit_xr_teleop_episode.py` is strictly read-only and offline; it never connects to a robot or sends motor commands. Physical teleoperation on Unitree G1 EDU, R1, or H2 remains `PENDING` until an overhead gantry, hardware emergency stop, and wired `500ms` CycloneDDS setup are verified on site.

- **Complete Robot & Software Scope**: **GUMA Robots Studio** targets standardized Unitree G1 EDU fleets (autonomous showroom navigation, 3D mapping, interactive tasks); **GUMA Motion Studio** provides a 7-mode performance console backed by a `140,946`-clip MuJoCo + SONIC v1.1 simulation-screened pool; **GUMA Embodied Brain** supports scoped custom research integration. Unitree H2 / H2-X target full-size bipedal research and static flagship display rather than commercial choreography, and Unitree Go2 / Go2-W factory WebRTC stacks remain excluded from remote SSH fleet automation.

## 5. Releases, GUMA Robots Studio Demos & 1-on-1 Onboarding

- **Download Verified `v1.1.0` Release Assets (`unitree_lerobot` & `xr_teleoperate` Offline Preflight Suite, 10/10 Tests)**: <https://github.com/zbrteamo/unitree-xr-teleop-dataset-auditor/releases/tag/v1.1.0>

- **Get an itemized Unitree G1 EDU / R1 / H2 quote + 1-on-1 SDK2 & teleop data onboarding**: <https://www.lllrobots.com/en/contact.html?source=g1-edu&utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor#rfq-form>

- **Full Wave-9 Engineering Guide (`xr_teleoperate` & `televuer` Motion-Mode Data Audit)**: <https://www.lllrobots.com/en/insights/unitree-xr-teleoperate-televuer-motion-mode-data-checklist.html?utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor>

- **4-Step Read-Only Episode Audit Checklist Gist**: <https://gist.github.com/zbrteamo/835d6506a9a725094edb07128ad23aac>

- **Launch GUMA Robots Studio Zero-Login 3D Virtual Sandbox**: <https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor>

- **Explore GUMA Motion Studio (7-Mode Performance Console)**: <https://www.lllrobots.com/en/motion-studio.html?utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor>

- **Unitree G1 EDU 1-on-1 ROS 2 & SDK2 Onboarding Service**: <https://www.lllrobots.com/en/services/unitree-g1-edu-ros2-sdk2-onboarding.html?utm_source=github&utm_medium=repo&utm_campaign=unitree-xr-teleop-dataset-auditor>

- **WhatsApp Business (Direct Engineering Desk)**: [+86 199 0379 9558](https://wa.me/8619903799558)

## 6. License

All Python scripts, unit tests, and JSON configs are licensed under the **MIT License** ([`LICENSE`](LICENSE)). Written documentation (`README.md` and `docs/`) is licensed under **CC BY 4.0** ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). Contains zero credentials, internal hosts, or customer data.

<!-- SANDBOX_3D_DEMO:START -->
## Interactive 3D Sandbox & 1080P Real-Robot Demos

- **Zero-Login 25,645-Point Real-Robot 3D Virtual Sandbox**: [Launch GUMA Robots Studio 3D Sandbox](https://www.lllrobots.com/studio-demo/?lang=en&utm_source=github&utm_medium=readme&utm_campaign=unitree-xr-teleop-dataset-auditor) — explore multi-robot navigation, LiDAR point-cloud scenes, and fleet task workflows directly in your browser without creating an account.

- **1080P Real-Robot Footage & Architecture**: [Watch GUMA Robots Studio 1080P Demos](https://www.lllrobots.com/en/studio.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-xr-teleop-dataset-auditor) — real-hardware autonomous material handling, showroom navigation, and whole-robot deployment documentation.
<!-- SANDBOX_3D_DEMO:END -->
