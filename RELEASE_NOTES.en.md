# Tela-MinimaxH3-Studio v1.0 — Release Notes

> This repository is a **custom fork** of [panxxpan/Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio), maintained by [hb88888888](https://github.com/hb88888888).
> The original project is a third-party GUI for [sfumato-ai/tela](https://github.com/sfumato-ai/tela). On top of it, this fork focuses on **interaction, runtime performance and parameter traceability**.
> Thanks to the original author, panxxpan (Shawll), for the open-source contribution.

---

## 1. Main differences from the original fork

### 🆕 New features

**🗂️ Library (brand-new page)**
- A "Library" entry in the left navigation collects every work in the output directory
- Grouped by date (Today / Yesterday / exact date), each group with a count badge
- Scroll to the bottom to load the next batch (12 per batch), with a loading state; no one-shot rendering
- Types are distinguishable without text labels: image = picture icon at top-left, video = central play triangle + duration pill at bottom-right
- The workbench "Recent works" shows exactly the latest 4; new works push old ones out

**🔍 Work detail dialog (rebuilt)**
- Two columns of complete generation parameters: main model, seed, sampling steps, LoRA, prompt, dimensions, aspect ratio, generation time, file size
- All parameters come from the `.meta.json` written at generation time — traceable; the main model shows the actual checkpoint and the seed is no longer a fixed -1
- Left / right browsing; fast switching keeps parameters in sync

**🧩 Workflow library (named workflows + MCP)**
- Workflows grouped into four business categories: image generation / text-to-first-frame / multi-reference Ref2VA / first-last-frame FL2VA
- Four pill buttons at the top switch categories; only the active category is shown
- Editing expands inline under the matching workflow card; local persistence with **automatic real-time saving**
- Workflows are exposed to MCP: external software can call a single workflow by name or combine multiple workflows in one batch

**⚙️ Global settings center (rebuilt)**
- Vertical directory on the left, content on the right, with five sections: General / Workflows / Model Paths / AI Recognition / Development & Feedback
- "Development & Feedback": one-click repository update check (with network-error fallback), developer and repository info, direct Issues link
- Global full-screen loading; settings are saved automatically in real time, with the manual save button removed

**📊 Top-bar live performance meter**
- CPU / VRAM / RAM usage in one row with progress bars; hover for details
- One-click cleanup of generation cache (only `outputs/cache` and temp files, works untouched)
- One-click model unload / end leftover tela processes
- Fixed width to prevent jitter, ComfyUI-style linear icons

**Size options completed**
- Video: 8 aspect ratios + 360p–1080p resolutions, with 2:3 / 3:2 added
- Image: 9:16 / 3:4 / 16:9 / 1:1 square buttons, with a 1:1 left-right layout

---

### ⚡ Performance optimizations

- **ffprobe is now on demand**: zero probes during list rendering (gallery 0.017s, library 0.002s); a probe runs only once when detail is opened and the sidecar lacks dimensions, cached by "work name + mtime", repeat open hits cache at 0.002s
- **Static video thumbnails**: ffmpeg extracts the first frame into a 360px JPEG, pre-warmed in the background at startup and cached in `outputs/.thumbs/`; the gallery no longer decodes multiple videos at once
- **No full-screen blur repaint**: removed `backdrop-filter: blur()` from the top bar, dialogs and preview overlays, so layout switches do not repaint the whole screen
- **Performance bars use `transform: scaleX()` instead of changing `width`**, so the 3-second refresh only composites without reflow
- **Gallery list has a signature cache**: the DOM is not rebuilt when the list is unchanged; cards use `contain: layout paint style` to limit reflow scope
- **Performance API switched from PowerShell `Get-Counter` (~1.4s per call) to ctypes `GetSystemTimes` + a 1.5s backend cache**, cache hits at 0.002s

---

### 🐛 Bug fixes

- Work detail hardcoded model MiniMax H3 → shows the real checkpoint; seed -1 → a real seed is generated before submission
- Prompt contamination / image generation incorrectly showing resolution and duration → removed wrong fallbacks, displayed by task type
- Generation exit code 5 (VRAM preflight / OOM) → logs no longer swallow errors; a VRAM snapshot is printed on failure
- Material tab thumbnails not showing on first load → fixed `restoreUiState()` restore order
- Image generation duration stuck at "读取中" → real generation time read from the sidecar
- HUD scrollbar and dark background box → removed scrollbar and nested dark box, keeping the tech-style background
- Sampling steps showing 0 → parse the real `done N/N` from logs
- Inline workflow editor broken → fixed inconsistent `data-wf` attribute name
- Top-bar meter text overflow, dark icon white blocks, width jitter from changing numbers → all fixed

---

### ⚠️ Feature differences from the original v0.3.3 (stated honestly)

The original v0.3.3 follows a **professional inference workflow** route; this fork follows a **lightweight interaction and performance** route. The positioning differs:

| In original v0.3.3, not ported here | Notes |
| --- | --- |
| Beginner / Pro dual workspaces | This fork has a single clean workbench |
| Model manager (ComfyUI hard-link reuse) | This fork keeps the original model-path configuration |
| 6 inference流派 switches with L0–L6 guardrails | This fork uses the workflow library + MCP named workflows |
| VRAM safety tiers and block-wise streaming injection | This fork keeps the basic VRAM strategy settings |
| `--knots` Sigma curve editing / ComfyUI parameter import | Not ported |
| Targets tela v0.4.7+ | This fork was developed against tela v0.3.2 |

If you need those professional features, use the original repository directly; this fork is for users who want a clean interface, smooth interaction and traceable parameters.

---

## 2. Installation and usage

Same as the original: download this repository, put `studio/` and `启动Tela创作中台.bat` into the extracted tela directory (next to `bin`), double-click the bat to launch, and follow the wizard on first run. See [README.md](./README.md).

## 3. Contributors, credits and license

- [panxxpan](https://github.com/panxxpan) — original author of the frontend interface; this fork is based on their [Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio).
- [hb88888888](https://github.com/hb88888888) — maintainer of this fork.
- Frontend based on [panxxpan/Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio)
- Engine from [sfumato-ai/tela](https://github.com/sfumato-ai/tela), model based on MiniMax-H3
- License: [Source-Available Community License v1.0](./LICENSE)
