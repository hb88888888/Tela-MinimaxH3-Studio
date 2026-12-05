# Tela Studio v2.3

[中文](./README.md)

Tela Studio is an unofficial web interface for [sfumato-ai/tela](https://github.com/sfumato-ai/tela). tela is a command-line tool that runs the MiniMax-H3 model on your own machine to generate videos and images. Tela Studio wraps it in a window, so you upload files and click buttons instead of typing commands.

This repository contains only the interface: the `studio/` folder and `启动Tela创作中台.bat`. The tela engine, the CUDA runtime and the models are not included. The steps below set them up. The project is not affiliated with Sfumato AI.

The interface is in Chinese. The labels quoted below are the ones you will see on screen.

## Requirements

- Windows 10 or 11, and an NVIDIA GPU with at least 6 GB of VRAM. tela's prebuilt binaries target the sm_86, sm_89 and sm_120 architectures (most RTX 30, 40 and 50 series cards). Whether your GPU works is decided by the [tela documentation](https://github.com/sfumato-ai/tela).
- An NVIDIA driver with CUDA 12.8 or newer support.
- At least 45 GB of free disk space for the models. If ComfyUI models are already on the machine, they can be reused.
- On a computer with 32 GB of RAM or less, first set the Windows page file to 45 to 65 GB on an SSD. Without it, loading the model can crash.
- Python 3.9 or newer. If Python is missing, the first launch downloads a portable Python 3.12.
- The Windows package `tela-windows-x86_64.zip` from [tela Releases](https://github.com/sfumato-ai/tela/releases), extracted. This project was built against tela v0.3.2.

## Install

1. Download this repository: on GitHub, click Code, then Download ZIP, and extract it.
2. Copy the `studio/` folder and `启动Tela创作中台.bat` into the folder where you extracted tela, next to `bin`:

   ```text
   D:\Tela\
   ├── bin\tela.exe           from the tela package
   ├── assets\                from the tela package
   ├── presets\               from the tela package
   ├── studio\                from this repository
   └── 启动Tela创作中台.bat    from this repository
   ```

3. Double-click `启动Tela创作中台.bat` (the launcher). It finds a working Python on the machine (or downloads one), installs the interface dependencies and opens the app window. Leave the black console window open while you work.
4. The setup wizard opens on the first launch. Pick one of the two options:
   - ComfyUI is installed: enter its folder and click 一键关联模型并检测环境 ("link models and check environment"). Your existing models are reused.
   - Nothing is installed yet: choose a folder with enough free space, keep the bundle on its default (it is picked from your VRAM) and click 🚀 一键全自动配齐（CUDA + FFmpeg + 模型） ("set everything up"). The CUDA runtime, FFmpeg and the models are downloaded for you.

   To run the wizard again later, click 🧭 向导 at the top.

## How to use

Switch between the three panels at the top, upload your files, describe what you want and click generate.

- **视频换人 (character swap)**: upload a reference image of the character and the source video. Fill in 原视频里要换掉谁 (who to replace; leave it empty for a single-person video) and 换成什么样的角色 (the new character), pick the character type (真人写实 realistic, 3D卡通/Q版 3D cartoon, 二次元动漫 anime) and click 🎭 开始人物替换. The prompt is written for you. To edit it, open ✍️ 高级.
- **超清生图 (image)**: describe the picture, optionally add up to 9 reference images and click 🎨 生成超清大图. Output is 4 MP, 8 MP or 16 MP.
- **视频与多参 (video)**: three modes. 文生 / 单图 generates a video from text or one image. 多参组合 (Ref2VA) takes up to 12 images, videos and audio files as references. 首尾帧 (FL2VA) takes a start frame and an end frame, and the AI generates the motion in between. The videos have sound.

If you do not know how to write a prompt, there are two ways around it:

- Open 📖 用法与提示词宝典 at the top. It has ready-made templates and examples, and one click fills them in.
- Click ⚙ in the top right corner and enter an OpenAI-compatible endpoint, an API key and a model name (Zhipu, DeepSeek, Qwen, OpenAI and Ollama all work). After you save, 🤖 AI 写提示词 appears in the image and video panels and 🤖 AI识别 in the swap panel, and the model writes the prompt from your images. Every generation feature also works without this.

When the AI assist is on, your reference images and video screenshots are sent to the provider you configured. Recognizing images requires a vision model.

Results are saved to `outputs\` inside the tela folder. 📂 作品夹 at the top opens it.

## License

[Source-Available Community License v1.0](./LICENSE). Free for personal, non-commercial use. Organizations at or above USD 1 million in annual revenue or cumulative funding need a commercial license. Redistribution must keep the license and mark any changes.
