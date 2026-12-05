# Tela - MiniMax H3 - Studio

[中文](./README.md)

Tela - MiniMax H3 - Studio is a **fully local** AI video / image creation studio. It wraps the command-line tool [sfumato-ai/tela](https://github.com/sfumato-ai/tela) for the [MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3) model in a ready-to-use graphical interface. Upload your materials, describe what you want, click a button, and get images or videos — all computation happens on your own machine, with no cloud account required.

> 🙏 **Credits**: The frontend interface is based on the project by [panxxpan/Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio). Thanks to the original author.

This repository contains only the interface code: the `studio/` folder and `启动Tela创作中台.bat`. The tela main program, CUDA runtime and models are not included.

Download the tela main program from <https://github.com/sfumato-ai/tela>.

> This is an unofficial third-party project and is not affiliated with Sfumato AI or MiniMax.

---

## Interface Preview

|                 🎨 Image Generation                 |                 🎬 Video Generation                 |
| :-------------------------------------------------: | :-------------------------------------------------: |
| ![Image generation](./screenshots/image-generation.png) | ![Video generation](./screenshots/video-generation.png) |

|                 🗂️ Library                 |                  🔍 Work Detail                  |
| :--------------------------------------: | :---------------------------------------------: |
| ![Library](./screenshots/library.png) | ![Work detail](./screenshots/work-detail.png) |

|                 🧭 Setup Wizard                 |             📖 Guide & Prompt Book             |
| :-------------------------------------------: | :-------------------------------------------: |
| ![Setup wizard](./screenshots/setup-wizard.png) | ![Guide](./screenshots/guide.png) |

---

## Key Features

### Three Creation Modules

| Module | Description |
| --- | --- |
| 🎨 **Image generation** | Describe the picture, attach up to 9 reference images and LoRAs, output at 4 MP / 8 MP / 16 MP, aspect ratios 9:16 / 3:4 / 16:9 / 1:1 |
| 🎬 **Video generation** | Three modes: **Text / single image**, **Multi-reference (Ref2VA)** (up to 12 image / video / audio references), **First & last frame (FL2VA)**; 8 aspect ratios + 360p–1080p, with sound |
| 🎭 **Character swap** | Upload a reference character and the source video; the person is detected and replaced automatically, with realistic / 3D cartoon / anime styles |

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
- Workflows are also exposed to MCP: external software can call a single workflow by name or combine multiple workflows in one batch

### ⚙️ Global Settings Center

Vertical directory on the left, content on the right, with five sections: **General / Workflows / Model Paths / AI Recognition / Development & Feedback**.  
"Development & Feedback" offers one-click repository update check, developer and repository info, and a direct link to Issues.

### 📊 Top Bar Performance Meter

Shows CPU / VRAM / RAM usage in real time, with one-click cache cleanup and model process unloading. Backend caching + 3-second frontend polling keep page switching smooth.

### 🤖 AI Assist

Enter an OpenAI-compatible endpoint (Zhipu / DeepSeek / Qwen / OpenAI / Ollama, etc.), API key and model name to let the model write prompts from images and recognize materials. All generation features work without it.

> When AI assist is enabled, reference images and video screenshots are sent to the provider you configured. Use a vision-capable model for image recognition.

---

## Quick Start

### Requirements

- Windows 10 / 11 with an NVIDIA GPU, **at least 6 GB VRAM** (prebuilt packages target sm_86 / sm_89 / sm_120, i.e. most RTX 30 / 40 / 50 series cards; see the [tela documentation](https://github.com/sfumato-ai/tela))
- NVIDIA driver with CUDA 12.8 or newer support
- **45 GB+** free disk space for models; existing ComfyUI models can be reused
- On systems with ≤ 32 GB RAM, set the Windows page file to 45–65 GB on an SSD first to avoid crashes when loading models
- Python 3.9+; if not installed, the first launch automatically downloads a portable Python 3.12

### Installation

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
4. The setup wizard opens on first launch. Pick one:
   - **Existing ComfyUI**: enter the ComfyUI directory and click "一键关联模型并检测环境" to reuse your models.
   - **New setup**: choose a directory with enough free space, keep the default bundle (matched to your VRAM) and click "🚀 一键全自动配齐（CUDA + FFmpeg + 模型）".  
     To reconfigure later, click "🧭 向导" at the top.

Generated files are in `outputs\` under the tela directory; click "📂 作品夹" at the top to open it.

---

## Contributors

- [panxxpan](https://github.com/panxxpan) — original author of the frontend interface; this fork is based on their [Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio).
- [hb88888888](https://github.com/hb88888888) — maintainer of this fork.

---

## License

[Source-Available Community License v1.0](./LICENSE). Free for personal, non-commercial use. Organizations with annual revenue or cumulative funding of USD 1 million or more need a commercial license. Redistribution must keep the license and mark changes.
