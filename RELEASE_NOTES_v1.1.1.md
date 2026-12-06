# Tela 创作中台 v1.1.1 更新日志

> 发布日期：2026-12-07　｜　对比版本：v1.1.0 → v1.1.1

## 🚀 核心更新：Tela 引擎 v0.4.7 → v0.4.37

本次将内置引擎从 **v0.4.7（abi v2）** 升级到官方最新 **v0.4.37（abi v3）**，跨 30 个版本、72 次提交。

**新增能力**：

- **Ref2VA 多参考视频**（v0.4.36）：支持 `<Video 1..K>` 多段参考视频
- **Canvas 局部重绘 / FaceFix / RefMod**（v0.4.24/25）：更精细的画面控制
- **`--shots` 分镜参数**：剧情分镜一步生成
- **`--gpu-limit` 显存节流**（v0.4.35）：可控显存占用，降低爆显存风险
- **OpenAI 兼容 HTTP API**（v0.4.23）：`/v1/*` 接口，便于第三方工具接入
- **多根目录模型路径 + Qwen3-VL 量化**（v0.4.30+）

**升级方式**：整套替换 `tela.exe` / `tela.dll` / `h3.dll` / 两个 CUDA DLL。abi v2 与 v3 不兼容，不可只换 exe。

## 📦 发布包变化

- 发布 zip 从 **1.29GB → 约 1.4GB**
- 新增 `resources/assets/`（act scales、tokenizer）与 `resources/presets/`（含 `viggle-remake.txt`）。v0.4.37 开始依赖这些外部文件，缺失时生成会提示 `act_scales=missing`
- 解压根目录结构不变：仍是 `tela studio.exe` + `outputs/`
- 一键更新照常保留 `outputs/` 作品库与 `studio_config.json` 等个人配置

## ✅ 兼容性验证

- 中台统一使用 `render` 子命令（生图也是 `render`），未调用已移除的 `image` 子命令
- 中台使用的 `--models`、`--checkpoint`、`--size`、`--frames`、`--ref`、`--audio`、`--window-frames`、`--window-overlap`、`--window-rope`、`--ref-tokens`、`--quant` 等参数在新版全部保留
- `--spark` 未在 help 中列出但实测仍可接受
- zip 内 `resources/bin/tela.exe` 已验证能正确定位 `resources/assets/` 与 `resources/presets/`

## 🔧 文档与体验

- README 中英文徽章改为 HTML 单行横排、可点击写法，修复 GitHub / Hugging Face 上竖排或显示源码的问题
- 引擎徽章由 `tela v0.4.7` 更新为 `tela v0.4.37`
- 撤销为兼容本地预览器临时引入的本地 SVG 表格方案，线上渲染以 GitHub / HF 实际效果为准

## ⚠️ 升级提示

本次引擎 ABI 变化较大。升级后如遇到异常，可用发布包内的旧版备份回滚，或到 GitHub Issues 反馈。

---

**下载**：[tela-studio-1.1.1-x64.zip](https://github.com/hb88888888/Tela-MinimaxH3-Studio/releases/download/v1.1.1/tela-studio-1.1.1-x64.zip)（解压即用，无需安装）
