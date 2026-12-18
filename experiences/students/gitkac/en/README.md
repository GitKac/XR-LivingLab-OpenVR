[Wersja polska](../pl/INSTRUKCJA.md)

# Unchanging Form, Changing Judgments

## Authorship and Citation
- Authors (full name, pseudonym, or anonymised identifier): GitKac
- Year: 2026
- Project title: Unchanging Form, Changing Judgments (*Nieruchoma forma, zmienne oceny*)
- Original repository URL: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Code license: GPL-3.0
- Preferred citation: GitKac (2026). *Unchanging Form, Changing Judgments* [VR Experience, v0.2]. XR Living Lab, IP PAN. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Own contribution and reused prior work: `main.py` is adapted from `template/main.py` in the XR Living Lab IP PAN repository (shared Desktop/OpenXR startup pattern, controller button helper, and BIOPAC marker footer). Original additions (2026-12-18): procedural bright art gallery scene, ambiguous geometric composition, world-space 3D text plaque with rotating evaluative captions and a caption-free phase, plus event markers (`10`–`15`).

Authors retain copyright over their own contributions. See the [collaboration and authorship guidelines](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## Psychological Goal and Mechanism
This experience pairs the **Bright art gallery** environment (realistic #2 in the [environment ideas catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/environment_ideas.md)) with the **“The artwork remains, judgments change”** exercise (#6 in the [CBT and MBCT psychological exercises catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/psychological_exercises_catalogue.md)).

- **Psychological goal:** supporting decentering — noticing thoughts and evaluative labels as transient mental events rather than objective properties of the observed object.
- **Mechanism:** a physically unchanging, ambiguous artwork is paired sequentially with three credible yet contrasting opinions (critical-distanced, analytical-technical, and warm-reflective). In the final stage, all captions disappear and the viewer observes the artwork alone without imposed commentary.

## Scientific Sources
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression*, 2nd ed.
- Internal XR Living Lab IP PAN *Catalogue of Short VR Experiences for Participatory Workshops* (3 September 2026), item 52 (listed as exercise #6 in the repository catalogue).

## Artistic Element and Its Function
Inside a calm, brightly lit gallery, the main wall displays a non-figurative geometric composition built procedurally (cool slate-blue plane, warm ochre plane, dark diagonal axis, and a neutral central disc). Art serves as the **core material of the exercise**, not mere background decoration: deliberate ambiguity ensures that none of the three opinions is strictly “true” or “false”, allowing viewers to explore shifting perspective without invoking sensitive personal content.

## Procedure and Duration
Default session length: **300 s (5 minutes)** (`SESSION_SECONDS = 300.0`). Prompts appear on a world-space 3D plaque (compatible with OpenXR stereo rendering):

| Stage | Time (s) | Marker (code) | Description |
|---|---:|---:|---|
| Idle (`IDLE`) | before start | — | Free gallery view and start prompt |
| Orientation (`INTRO_ART`) | 0–30 | `1` (`START`) + `10` | Observing the artwork alone without labels |
| Opinion 1 (`OPINION_1`) | 30–90 | `11` | Critical-distanced caption |
| Opinion 2 (`OPINION_2`) | 90–150 | `12` | Analytical-technical caption |
| Opinion 3 (`OPINION_3`) | 150–210 | `13` | Warm-reflective caption |
| Art only (`ART_ONLY`) | 210–270 | `14` | Brief notice (12 s), then plaque hidden completely |
| Closing (`CLOSING`) | 270–300 | `15` | Reflective prompt and session end (`2` `END`) |

Standard system markers per the BIOPAC protocol: `3` (`TEST`), `4` (`ABORT`), `5` (`RESET`). Default mode: `MARKER_MODE = 'OFF'`.

## Desktop and VR Controls
- `ENTER` / VR `A` button: start session (`START`).
- `SPACE` / right trigger: sends `TEST` marker while idle; cycles `OPINION_1` → `OPINION_2` → `OPINION_3` → `ART_ONLY` while running (manual inspection mode).
- `1`, `2`, `3`: jump directly to opinion 1, 2, or 3.
- `0`: hide captions (artwork only).
- `T`: explicit `TEST` marker (code `3`).
- `P`: pause / resume session timer.
- `H`: toggle text plaque and control hints.
- `E` / VR `B` button: end session (`END`).
- `R`: abort active session (`ABORT`) and reset (`RESET`).
- `Arrow keys`: look around in desktop mode (no forced camera movement).
- `HOME`: reset camera view (desktop).
- `ESC`: safe abort and exit.

## Installation, Vizard Version, and Dependencies
- Target environment: **WorldViz Vizard 8.3.1** (Windows). Run inside the Vizard editor via `F5` (`Desktop / Monitor` or `VR / Gogle (OpenXR)`).
- External dependencies: **none** (only Python standard library `time`, `collections` and built-in Vizard modules `viz`, `vizact`, `vizinput`, `vizshape`, plus optional `openxr`).
- License note: Vizard Free is intended for evaluation only and stops scripts after 5 minutes; full 300 s runs require an appropriate license or authorised workstation (for technical checks, `SESSION_SECONDS` may be temporarily shortened before restoring `300.0`).

## EDA and HRV Hypothesis
Exploratory didactic hypothesis (not clinical evidence; intended for optional testing under the BIOPAC protocol): evaluative caption shifts (`OPINION_1`–`OPINION_3`) may elicit larger transient skin conductance (SCL/EDA) changes associated with semantic processing, whereas the unlabelled artwork observation phase (`ART_ONLY`) can be examined for SCL stabilisation and maintained or elevated resting RMSSD (derived from ECG) compared to earlier stages.

## Testing and Hardware
- Desktop: TO BE CONFIRMED after running `main.py` in the Vizard editor (`F5`; Vizard/Python runs on the laptop; record test result and exact Vizard version before final submission)
- VR: NOT TESTED (no headset available during draft development)
- BIOPAC: NOT TESTED (`MARKER_MODE = 'OFF'`)

## Safety and Limitations
- No forced camera motion in desktop or VR; physical head tracking only in VR.
- Immediate pause (`P`), reset (`R`), and safe exit (`ESC`).
- No flashing or sudden stimuli; no participant data are collected or saved.
- Current limitations: no voice-over or ambient audio yet; minimalist procedural geometry; PC VR (OpenXR) and BIOPAC hardware tests remain pending.

## Assets and Authorship
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## License
GPL-3.0 for source code, subject to checking compatibility with the Vizard runtime license.

Research prototype, not a validated clinical intervention.
