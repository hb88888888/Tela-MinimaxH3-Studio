![Tela Studio Creation Studio](./screenshots/hero-banner.png)

# Tela - MiniMax H3 - Studio

<a href="./README.md"><img src="https://img.shields.io/badge/Language-English%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-blue" alt="Language"></a> <a href="https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases/tag/v1.2.5"><img src="https://img.shields.io/badge/Release-v1.2.5-blue" alt="Release"></a> <a href="https://github.com/sfumato-ai/tela"><img src="https://img.shields.io/badge/Best%20Engine-tela%20v0.5.17-green" alt="Best Engine"></a>

[中文](./README.md)

Tela - MiniMax H3 - Studio is a **fully local** AI video / image creation studio. It wraps the command-line tool [sfumato-ai/tela](https://github.com/sfumato-ai/tela) for the [MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3) model in a ready-to-use graphical interface. Upload your materials, describe what you want, click a button, and get images or videos — all computation happens on your own machine, with no cloud account required.

There are two ways to use this project:

- **Portable build (recommended for end users)**: download `tela-studio-x.x.x-x64.zip` from [Releases](https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases), extract it and double-click `tela studio.exe` in the root folder. No installation, no registry changes. The bundle already includes the Tela main program and CUDA runtime, but **not the models** (prepare those yourself, usually tens of GB) and not Python (a portable copy is downloaded on first launch). The `outputs/` library sits in the extraction root, next to the exe.
- **Source build (for developers)**: this repository contains only the interface code `studio/` and `启动Tela创作中台.bat`. Download the Tela main program and CUDA runtime from <https://github.com/sfumato-ai/tela> and assemble them yourself.

> This is an unofficial third-party project and is not affiliated with Sfumato AI or MiniMax.

---

## Interface Preview

|                 🎨 Image Generation                 |                 🎬 Video Generation                 |
| :-------------------------------------------------: | :-------------------------------------------------: |
| ![Image generation](./screenshots/image-generation.png) | ![Video generation](./screenshots/video-generation.png) |

|                  📋 Task Queue                  |                 🗂️ Library                 |
| :-------------------------------------------: | :--------------------------------------: |
| ![Task queue](./screenshots/task-queue.png) | ![Library](./screenshots/library.png) |

|                  🔍 Work Detail                  |                🧭 Setup Wizard                |
| :-------------------------------------------: | :---------------------------------------: |
| ![Work detail](./screenshots/work-detail.png) | ![Setup wizard](./screenshots/setup-wizard.png) |

|                  ☀️ Light Theme                  |                  🌙 Dark Theme                  |
| :-------------------------------------------: | :-------------------------------------------: |
| ![Light theme](./screenshots/theme-light.png) | ![Dark theme](./screenshots/theme-dark.png) |

|              ⚙️ Settings & MCP Config              |             📖 Guide & Prompt Book             |
| :-------------------------------------------: | :---------------------------------: |
| ![MCP settings](./screenshots/settings-mcp.png) | ![Guide](./screenshots/guide.png) |

|                  📊 Performance Monitor                  |
| :-------------------------------------------: |
| ![Performance monitor](./screenshots/performance-monitor.png) |

---

## Key Features

### Core Modules

<table>
<thead>
<tr>
<th style="white-space:nowrap;text-align:left;">Module</th>
<th style="text-align:left;">Description</th>
</tr>
</thead>
<tbody>
<tr>
<td style="white-space:nowrap;">🎨 <strong>Image generation</strong></td>
<td>Describe the picture to generate it; supports multi-reference composition with 1~9 reference images.<br>Outputs at 4 MP (2K) / 8 MP (4K) / 16 MP (5K), aspect ratios 9:16 / 3:4 / 16:9 / 1:1 / 21:9.<br>LoRA and custom seeds supported; AI writes prompts from your reference images; every work keeps full generation parameters.</td>
</tr>
<tr>
<td style="white-space:nowrap;">🎬 <strong>Video generation</strong></td>
<td>Three native H3 modes: <strong>Text / single image</strong>, <strong>Multi-reference (Ref2VA)</strong> (up to 12 image / video / audio references), <strong>First & last frame (FL2VA)</strong> (auto-fills camera motion and sound between two frames).<br>8 aspect ratios + 360p–1080p + 3–20 s duration, with synchronized stereo sound.<br>Six-section prompt normalization (Chinese dialogue, no subtitles by default); AI writes prompts per mode, with LoRA / seed / steps tuning.</td>
</tr>
<tr>
<td style="white-space:nowrap;">🎭 <strong>Character swap</strong></td>
<td>Upload a reference character and the source video; the person is detected and replaced automatically, with realistic / 3D cartoon / anime styles.<br>Add outfit / prop / scene references or a multi-view turnaround sheet (renders a single character).<br>5-second quick preview + short or 60s+ long videos; audio can be locked to the original or regenerated in stereo by AI, which also recognizes the character's appearance.</td>
</tr>
<tr>
<td style="white-space:nowrap;">🧩 <strong>MCP service</strong></td>
<td>Runs as a resident service with the studio: the bridge auto-starts, launches on login and self-recovers, exposing <strong>24 tools</strong> to external software / agents (image, video, swap, workflows, queue, status, etc.).<br>Streamable HTTP access; the settings center offers one-click endpoint copy, service status, start / stop, logs and login autostart.<br>Planning rules are injected into tool return values to keep agents from splitting segments, popping confirmations, or digging through old outputs; MCP tasks are labeled and visible in real time in the queue.</td>
</tr>
<tr>
<td style="white-space:nowrap;">🤖 <strong>AI assist</strong></td>
<td>Enter any OpenAI-compatible endpoint (Zhipu / DeepSeek / Qwen / OpenAI / Ollama, etc.), API key and model name to let the model <strong>write prompts from images and recognize materials</strong> (whom to replace / with whom, character appearance); all generation features work without it.<br>Image / video / swap panels each have an "AI write prompt" button that applies the six-section structure and reference-image tags per mode.<br>H3 prompts are auto-normalized (six-section body, Chinese dialogue, silence constraints) with four pre-submit checks, avoiding burned-in subtitles and garbled audio.</td>
</tr>
</tbody>
</table>

### 📋 Batch Task Queue

- Current queue and history on one page: left 1/3 shows the current queue, right 2/3 shows history
- Single-GPU serial execution; tasks run in submission order. View parameters, view output, **regenerate**, and delete individual tasks
- History supports search, status filters, paginated scrolling, and automatic restore from disk after restart
- Tasks are labeled MCP / local source, with a 0–99% real progress bar and current stage

### 🗂️ Library

- Collects every work in the output folder, **grouped by date** (Today / Yesterday / exact date); scroll to the bottom to load the next batch, with a loading state on open
- Type is obvious without text labels: images show a picture icon at the top-left, videos show a play triangle + duration pill
- The workbench "Recent works" shows exactly the latest 4; new works push old ones out
- Click any work to open its detail view and browse left / right

### 🔍 Work Detail

- Two columns of complete generation parameters: **main model, seed, sampling steps, LoRA, prompt, dimensions, aspect ratio, generation time, file size**
- Every parameter comes from the sidecar written at generation time — traceable and real, no hardcoded model name or fake seed
- Media probing is on demand: it runs only once when detail is opened and the sidecar lacks dimensions, with caching; browsing the list triggers zero probes

### 🧩 Workflow Library & MCP

- Workflows are grouped into four business categories: image generation / text-to-first-frame / multi-reference Ref2VA / first-last-frame FL2VA
- Each workflow can configure the main model, LoRA combination, aspect ratio, resolution, duration, steps, sampler, quantization strategy, etc.
- Editing expands inline under the matching workflow card; local persistence with **automatic real-time saving**
- **MCP service runs with the studio**: bridge auto-starts on login, self-recovers on failure, and exposes 24 tools to external software / agents
- External clients connect over Streamable HTTP; the settings center offers one-click endpoint copy, service status, start / stop and log controls
- Planning rules are injected into tool return values to keep external agents from splitting segments, popping confirmation dialogs, or digging through old outputs

### ⚙️ Global Settings Center

Vertical directory on the left, content on the right, with seven sections: **General / Workflows / Model Paths / AI Recognition / MCP Config / Version Update / Development & Feedback**.

"MCP Config" manages service status, login autostart and external client access. "Version Update" shows the current client and main-program versions in two cards; **it only checks online when you click "🔄 Check Update"** — opening the page never triggers an automatic check. In the portable build, finding a newer client version gives you a "⚡ One-Click Update" button: it downloads, extracts, replaces files and restarts automatically, **with `outputs/` and your config left untouched**; a failed replacement rolls back and the app still starts. The source build shows a direct link to the release page instead.

### 📊 Top Bar Performance Meter

Shows CPU / VRAM / RAM usage in real time, along with the GPU model and environment-ready status. One-click cache cleanup and model process unloading. Backend caching + 3-second frontend polling keep page switching smooth.

### 🤖 AI Assist

Enter an OpenAI-compatible endpoint (Zhipu / DeepSeek / Qwen / OpenAI / Ollama, etc.), API key and model name to let the model write prompts from images and recognize materials. All generation features work without it.

H3 video generation automatically normalizes prompts (six-section body, Chinese dialogue, silence constraints) with four pre-submit checks, avoiding burned-in subtitles and garbled audio.

> When AI assist is enabled, reference images and video screenshots are sent to the provider you configured. Use a vision-capable model for image recognition.

### 🖥️ Electron Desktop App

Borderless self-drawn window, double-click title bar to maximize, light / dark theme backgrounds. The interface appears instantly on launch while the backend loads in the background — no blank-screen gap. Taskbar / window icons use the gold-orange fiber brand mark and adapt to the active theme.

---

## Quick Start

### Requirements

- Windows 10 / 11 with an NVIDIA GPU, **at least 6 GB VRAM** (prebuilt packages target sm_86 / sm_89 / sm_120, i.e. most RTX 30 / 40 / 50 series cards; see the [tela documentation](https://github.com/sfumato-ai/tela))
- NVIDIA driver with CUDA 12.8 or newer support (driver R570+). The bundled engine is the cu128 build and works out of the box. "Update engine" auto-detects your driver: R580+ upgrades to the faster cu134 build, R570–579 stays on cu128, and below R570 prompts you to update the driver first
- **45 GB+** free disk space for models; existing ComfyUI models can be reused
- On systems with ≤ 32 GB RAM, set the Windows page file to 45–65 GB on an SSD first to avoid crashes when loading models
- Python 3.9+; if not installed, the first launch automatically downloads a portable Python 3.12

### Installation

#### Option 1: Portable build (recommended)

1. Download the latest `tela-studio-x.x.x-x64.zip` (~1.3 GB) from the [Releases page](https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases).
2. Extract it anywhere. **The first level already contains `tela studio.exe` and `outputs\`** — double-click the exe. No installation, no registry changes, no Start-menu entries.
   ```text
   D:\Tela Studio\
   ├── tela studio.exe         ← double-click to launch
   ├── outputs\                ← library, all works stored here
   │   ├── images\  videos\  swaps\  uploads\  cache\  batches\
   ├── resources\              ← backend, frontend, tela.exe + CUDA
   └── locales\ ...            and other Electron runtime files
   ```
3. First launch: the bootstrap finds a system Python 3.9+ (or downloads a portable copy into the user directory) and opens the app.
4. The setup wizard opens on first launch. Pick one:
   - **Existing ComfyUI**: enter the ComfyUI directory and click "一键关联模型并检测环境" to reuse your models.
   - **New setup**: choose a directory with enough free space, keep the default bundle (matched to your VRAM) and click "🚀 一键全自动配齐（CUDA + FFmpeg + 模型）".  
     To reconfigure later, click "🧭 向导" at the top.

Generated files go into **`outputs\` in the extraction root** (next to the exe); click "📂 作品夹" at the top to open it. To back up or move your works, just copy the whole `outputs\`.

> **One-click update**: Settings → "Version Update" → "🔄 Check Update", then "⚡ One-Click Update" when a new client version is found. The app downloads, extracts, replaces files and restarts automatically; `outputs\` and config are preserved, no manual steps. Only one instance can run at a time (studio on 17860 / MCP bridge on 17861).

#### Option 2: Source build (for developers)

1. On this repository page, click **Code → Download ZIP** and extract.
2. Put the `studio/` folder and `启动Tela创作中台.bat` into the extracted tela directory, next to `bin`:
   ```text
   D:\Tela\
   ├── bin\tela.exe           from the tela package
   ├── assets\                from the tela package
   ├── presets\               from the tela package
   ├── studio\                from this repository
   └── 启动Tela创作中台.bat    from this repository
   ```
3. Double-click `启动Tela创作中台.bat`. It finds a usable Python (or downloads one), installs the interface dependencies and opens the app. Do not close the black console window.
4. The setup wizard opens on first launch, same as above. Generated files are in `outputs\` under the tela directory.

> The portable and source builds cannot run at the same time. To move old works into the portable build, copy the contents of the source build's `outputs\` into the portable build's `outputs\`.

---

## Contributors

- [hb88888888](https://github.com/hb88888888) — maintainer of this fork.
- [panxxpan](https://github.com/panxxpan) — original author of the frontend interface; this fork is based on their [Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio).

---

## License

This project bundles two components under separate licenses:

**1. UI project (`studio/`)**: [Source-Available Community License v1.0](./LICENSE). Free for personal, non-commercial use. Organizations with annual revenue or cumulative funding of USD 1 million or more need a commercial license. Redistribution must keep the license and mark changes.

**2. Bundled Tela engine (`bin/`)**: provided by [Sfumato AI](https://github.com/sfumato-ai/tela), licensed under the [Business Source License 1.1](https://github.com/sfumato-ai/tela/blob/main/LICENSE) (BSL-1.1) since v0.5.2. Production use without a commercial license is granted if you are (a) an individual using it for personal or non-commercial purposes, (b) an accredited academic or non-profit research institution using it strictly for non-commercial research or education, or (c) an entity whose annual revenue, cumulative funding, or annual operating budget (combined across affiliates) is strictly below USD 1,000,000. Above that threshold you have 60 days to obtain a commercial license or cease production use. White-label/managed hosting for a qualifying third party and offering a standalone general-purpose inference API in competition with the licensor's hosted services are excluded (use as an internal component of your own product is permitted). Full terms are in `bin/LICENSE` and the [upstream repository](https://github.com/sfumato-ai/tela).

> The portable build ships the engine in the package. Please confirm your entity qualifies for the grant before use; above the threshold, contact Sfumato AI (enterprise@scrapegraphai.com) for a commercial license.
