![Tela Studio 创作中台](./screenshots/hero-banner.png)

# Tela - MiniMax H3 - Studio

<a href="./README.en.md"><img src="https://img.shields.io/badge/Language-English%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-blue" alt="Language"></a> <a href="https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases/tag/v1.3.0"><img src="https://img.shields.io/badge/Release-v1.3.0-blue" alt="Release"></a> <a href="https://github.com/sfumato-ai/tela"><img src="https://img.shields.io/badge/Best%20Engine-tela%20v0.5.17-green" alt="Best Engine"></a>

[English](./README.en.md)

Tela - MiniMax H3 - Studio 是一个**纯本地运行**的 AI 视频 / 图片创作中台，把 [MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3) 模型的命令行工具 [sfumato-ai/tela](https://github.com/sfumato-ai/tela) 包装成一套开箱即用的图形界面。上传素材、填好描述、点按钮即可出图出片，所有计算都在你自己的电脑上完成，无需云端账号。

本项目提供两种使用形态：

- **免安装版（推荐，给使用者）**：从 [Releases](https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases) 下载 `tela-studio-x.x.x-x64.zip`，解压后双击根目录的 `tela studio.exe` 即用，不需要安装、不写注册表。包内已含 Tela 主程序与 CUDA 运行库，**不含模型**（模型需自己准备，通常几十 GB）与 Python（首次启动会自动下载绿色版）。作品库 `outputs/` 就在解压包根目录，与 exe 平级，作品全存这里。
- **源码版（给开发者）**：本仓库只有界面代码 `studio/` 与 `启动Tela创作中台.bat`，Tela 主程序、CUDA 运行库需到 <https://github.com/sfumato-ai/tela> 下载后自行组装；适合想改代码、从头开发环境的人。

> 这是非官方第三方项目，与 Sfumato AI、MiniMax 官方无关联。

---

## 界面预览

|                    🎨 图片生成                    |                    🎬 视频生成                    |
| :-------------------------------------------: | :-------------------------------------------: |
| ![图片生成页面](./screenshots/image-generation.png) | ![视频生成页面](./screenshots/video-generation.png) |

|                 📋 任务队列                 |               🗂️ 作品库               |
| :-------------------------------------: | :---------------------------------: |
| ![任务队列界面](./screenshots/task-queue.png) | ![作品库页面](./screenshots/library.png) |

|                  🔍 作品详情                 |                 🧭 首次配置向导                 |
| :--------------------------------------: | :---------------------------------------: |
| ![作品详情页面](./screenshots/work-detail.png) | ![首次配置向导](./screenshots/setup-wizard.png) |

|                 ☀️ 亮色主题                |                🌙 暗色主题                |
| :------------------------------------: | :-----------------------------------: |
| ![亮色主题](./screenshots/theme-light.png) | ![暗色主题](./screenshots/theme-dark.png) |

|                ⚙️ 设置与 MCP 配置               |             📖 用法与提示词宝典             |
| :----------------------------------------: | :---------------------------------: |
| ![MCP 配置项](./screenshots/settings-mcp.png) | ![用法与宝典页面](./screenshots/guide.png) |

|                     📊 性能监控                    |
| :--------------------------------------------: |
| ![监控状态](./screenshots/performance-monitor.png) |

---

## 核心能力

### 核心功能模块

<table data-sc-row-header="true"><thead><tr><th><p style="text-align:left">模块</p></th><th><p style="text-align:left">说明</p></th></tr></thead><tbody><tr><td><p>🎨 <strong>图片生成</strong></p></td><td><p>输入画面描述即可出图，支持 1~9 张参考图多参组合。
输出 4MP(2K) / 8MP(4K) / 16MP(5K) 超清，画幅 9:16 / 3:4 / 16:9 / 1:1 / 21:9 可选。
可挂 LoRA、指定随机种子，AI 看参考图自动写提示词；成片带完整参数记录。</p></td></tr><tr><td><p>🎬 <strong>视频生成</strong></p></td><td><p>三种 H3 原生模式：<strong>文生 / 单图</strong>、<strong>多参组合 (Ref2VA)</strong>（最多 12 路图片 / 视频 / 音频参考）、<strong>首尾帧 (FL2VA)</strong>（起止画面自动补运镜与音效）。
8 种画幅 + 360p～1080p 分辨率 + 3~20 秒时长，成片带同步立体声。
六段式提示词规范化（中文台词、默认无字幕），AI 按模式自动写提示词，支持 LoRA / 种子 / 步数微调。</p></td></tr><tr><td><p>🎭 <strong>视频换人</strong></p></td><td><p>上传参考角色与原视频，自动识别并替换人物，支持真人写实 / 3D 卡通 / 二次元三种风格。
可追加服装 / 道具 / 场景参考图、多视角三视图（只渲染 1 个角色）。
5 秒极速试片预览 + 短视频 / 60 秒以上长视频；音轨可选锁定原声或让 AI 重新生成立体声，AI 自动识别角色外观。</p></td></tr><tr><td><p>🧩 <strong>MCP 服务</strong></p></td><td><p>中台一键常驻：桥接自动拉起、登录自启、异常自恢复，提供 <strong>24 个工具</strong>供外部软件 / Agent 直接调用（生图、生视频、换人、方案、队列、状态等）。
Streamable HTTP 接入，设置里可一键复制接入地址、查看服务状态、启停与日志，支持开机自启。
工具返回值注入规划规则，约束外部 Agent 不拆段拼接、不弹确认、不翻旧产物；任务标注 MCP 来源，队列实时可见。</p></td></tr><tr><td><p>🤖 <strong>AI 辅助</strong></p></td><td><p>填任意 OpenAI 兼容接口（智谱 / DeepSeek / 通义 / OpenAI / Ollama 等）的地址、Key 和模型名，即可让大模型<strong>看图写提示词、自动识别素材</strong>（换掉谁 / 换成谁、角色外观）；不配置也能正常用全部生成功能。
生图 / 视频 / 换人面板均有「AI 写提示词」，按模式自动套用六段式与参考图标签。
H3 提示词自动规范化（六段正文、中文台词、静默约束）+ 提交前四道校验，避免画面烧字幕与音轨乱语。</p></td></tr></tbody></table>

### 📋 批量任务队列

- 当前队列与历史任务同页：左侧 1/3 显示当前队列，右侧 2/3 显示历史任务
- 单 GPU 串行执行，任务按提交顺序排队；支持查看参数、查看成片、**重新生成**、删除单任务
- 历史任务支持搜索、状态筛选、分页滚动加载，重启后从磁盘自动恢复
- 任务标注 MCP / 本地来源，进度条显示 0–99% 真实进度与当前阶段

### 🗂️ 作品库

- 汇总作品文件夹里的全部作品，**按日期分组**（今天 / 昨天 / 具体日期），滚动到底自动加载下一批，打开即有 loading
- 不用文字标签也能一眼区分类型：图片显示左上角图片图标，视频显示播放三角 + 时长胶囊
- 工作台「最近生成的作品」固定展示最近 4 个，新作品自动顶掉旧的
- 点任意作品打开详情，支持左右切换浏览

### 🔍 作品详情

- 两列展示完整生成参数：**主模型、seed 种子、采样步数、LoRA、提示词、尺寸、画幅、生成耗时、文件大小**
- 所有参数来自生成时写入的 sidecar，真实可追溯——不用固定模型名、不出现假 seed
- 媒体探测按需进行：只在打开详情、且 sidecar 缺尺寸时才启动一次探测，带缓存，列表浏览全程零探测

### 🧩 方案库与 MCP

- 方案按四类业务分组：生图 / 文生首帧图 / 多参 Ref2VA / 首尾帧 FL2VA
- 每个方案可配置主模型、LoRA 组合、画幅、分辨率、时长、步数、采样器、量化策略等
- 编辑详情直接在对应方案卡下方内嵌展开，保存走本地持久化，**自动实时保存**
- **MCP 服务随中台一键常驻**：桥接自动拉起、登录自启、异常自恢复，24 个工具可供外部软件 / Agent 直接调用
- 外部客户端可通过 Streamable HTTP 接入；设置中心提供接入地址一键复制、服务状态与启停 / 日志控制
- 规划规则注入工具返回值，约束外部 Agent 不拆段拼接、不弹方案确认、不翻旧产物

### ⚙️ 全局设置中心

左侧纵向目录 + 右侧内容，七个分区：**常用 / 方案库 / 模型路径 / AI 识别 / MCP 配置 / 版本更新 / 开发与建议**。

「MCP 配置」管理服务状态、开机自启与外部客户端接入；「版本更新」分客户端与主程序两卡展示当前版本，**只有点击「🔄 检查更新」才会联网检查，进入页面不会自动检查**。免安装版检查到客户端新版本后，点「⚡ 一键更新」即可：自动下载 → 解压 → 替换文件 → 自动重启，**全程无需手动操作，作品库与配置原样保留**；替换失败会自动回滚，程序仍可启动。源码版则显示直达发布页的按钮。

### 📊 顶栏性能条

实时显示 CPU / 显存 / 内存占用，顶栏同时展示显卡型号与环境就绪状态。支持一键清理生成缓存、卸载残留模型进程。性能数据后端缓存 + 前端 3 秒轮询，切换页面零卡顿。

### 🤖 AI 辅助

填写任意 OpenAI 兼容接口（智谱 / DeepSeek / 通义 / OpenAI / Ollama 等）的地址、Key 和模型名后，即可用大模型看图写提示词、自动识别素材；不配置也能正常使用全部生成功能。

H3 视频生成会自动规范化提示词（六段正文、中文台词、静默约束）并在提交前做四道校验，避免画面烧字幕与音轨乱语。

> 开启大模型辅助后，参考图与视频截图会发送给你填写的服务商；需要看图识别请选用支持视觉的模型。

### 🖥️ Electron 桌面端

无边框自绘窗口、标题栏双击最大化、明暗主题背景同步；双击启动即显示界面，后端在后台加载，不再有空档黑屏。任务栏 / 窗口图标使用金橙光纤品牌图标，明暗主题自适应。

---

## 快速开始

### 环境要求

- Windows 10 / 11，NVIDIA 显卡，**显存 6GB 起步**（预编译包面向 sm_86 / sm_89 / sm_120，即 RTX 30 / 40 / 50 系大部分型号，以 [tela 官方说明](https://github.com/sfumato-ai/tela) 为准）
- 显卡驱动支持 CUDA 12.8 或更高（NVIDIA 驱动 R570+；内置引擎为 cu128 版，开箱即用。使用「一键更新引擎」时会自动读取驱动版本：R580+ 升级到更快的 cu134 版，R570–579 保持 cu128，低于 R570 会提示先升级驱动）
- 硬盘预留 **45GB 以上**放模型；已有 ComfyUI 模型可直接复用
- 内存 ≤ 32GB 的电脑，请先把 Windows 虚拟内存设到 45～65GB（放在固态硬盘），避免加载模型时闪退
- Python 3.9+；没装也没关系，首次启动会自动下载免安装版 Python 3.12

### 安装

#### 方式一：免安装版（推荐）

1. 到 [Releases 页面](https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases) 下载最新的 `tela-studio-x.x.x-x64.zip`（约 1.3GB）。
2. 解压到任意目录，**第一层就能看到 `tela studio.exe` 和 `outputs\`**，双击 exe 即用。不需要安装、不写注册表、不产生开始菜单项。
   ```text
   D:\Tela Studio\
   ├── tela studio.exe         ← 双击启动
   ├── outputs\                ← 作品库，作品全存这里
   │   ├── images\  videos\  swaps\  uploads\  cache\  batches\
   ├── resources\              ← 后端、前端、tela.exe + CUDA
   └── locales\ ...            等 Electron 运行时文件
   ```
3. 首次启动：引导脚本会找系统 Python 3.9+（找不到就联网下载绿色版到用户目录），然后打开程序。
4. 首次打开自动进入配置向导，二选一：
   - **已有 ComfyUI**：填入 ComfyUI 目录，点「一键关联模型并检测环境」直接复用模型；
   - **纯新手**：选一个空间充足的目录，套餐保持默认（按显存自动匹配），点「🚀 一键全自动配齐（CUDA + FFmpeg + 模型）」。  
     以后想重新配置，点顶部的「🧭 向导」。

生成的文件在**解压包根目录的 `outputs\`**（与 exe 平级），点顶部「📂 作品夹」可直接打开。备份或迁移作品，直接复制整个 `outputs\` 即可。

> **一键更新**：设置 →「版本更新」→「🔄 检查更新」，发现客户端新版后点「⚡ 一键更新」，程序自动下载、解压、替换、重启，`outputs\` 和配置原样保留，使用者无需手动操作。同一时间只能运行一个实例（中台固定 17860 / MCP 桥接固定 17861）。

#### 方式二：源码版（开发用）

1. 在本仓库页面点 **Code → Download ZIP**，解压。
2. 把仓库里的 `studio/` 文件夹和 `启动Tela创作中台.bat` 放进 tela 的解压目录，与 `bin` 同级：
   ```text
   D:\Tela\
   ├── bin\tela.exe           官方包自带
   ├── assets\                官方包自带
   ├── presets\               官方包自带
   ├── studio\                本仓库
   └── 启动Tela创作中台.bat    本仓库
   ```
3. 双击 `启动Tela创作中台.bat`。脚本会寻找可用 Python（找不到就自动下载）、安装界面依赖，然后打开程序。后台的黑色命令行窗口不要关。
4. 首次打开同上的配置向导。生成的文件在 tela 目录下的 `outputs\`。

> 免安装版与源码版不能同时运行。想把旧作品带到免安装版，把源码版 `outputs\` 里的内容复制到解压包的 `outputs\` 即可。

---

## 贡献者

- [hb88888888](https://github.com/hb88888888) — 本分支维护者。
- [panxxpan](https://github.com/panxxpan) — 前端界面原始作者，本分支基于其 [Tela-H3-Studio](https://github.com/panxxpan/Tela-H3-Studio) 开发。

---

## 许可

本项目包含两部分，各自适用不同许可：

**1. 本界面项目（studio/）**：[Source-Available Community License v1.0](./LICENSE)。个人非商业使用免费；年营收或累计融资达到 100 万美元的组织需要商业授权；再分发请保留协议并注明改动。

**2. 内置 Tela 引擎（bin/）**：由 [Sfumato AI](https://github.com/sfumato-ai/tela) 提供，自 v0.5.2 起采用 [Business Source License 1.1](https://github.com/sfumato-ai/tela/blob/main/LICENSE)（BSL-1.1）。满足以下任一条件可免商业授权用于生产：个人非商业用途、学术或非营利研究机构用于非商业研究/教育、或主体年营收/累计融资/年度预算（含关联方合并计算）低于 100 万美元。若超过该门槛，需在 60 天内取得商业授权或停止使用；禁止以白标/托管方式为财务达标第三方提供生产服务，也禁止作为独立通用推理 API 与官方托管服务竞争（作为自有产品内部组件使用不受此限）。完整条款见 `bin/LICENSE` 及[上游仓库](https://github.com/sfumato-ai/tela)。

> 免安装版内置引擎随包分发，使用前请确认你的主体符合上述授权条件；超出门槛请联系 Sfumato AI（enterprise@scrapegraphai.com）取得商业授权。
