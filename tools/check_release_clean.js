/**
 * 发布前净化校验
 *
 * 用途：打包前扫描「将真正进入发行包的文件」，发现个人配置残留就中止打包。
 * 扫描范围严格对齐 electron-builder 的 extraResources/files 配置，避免误报
 * CHANGELOG、备份文件、缓存、本地私有配置等非发布内容。
 *
 * 检测项：
 *   1. 发布文件里的个人 LoRA 名称（my_lora_mmh3i / neon_metropolis）
 *   2. workflows.json 里的 Pika 私有方案（pika_2step / pika_8step_hd）
 *   3. 前端 LoRA 输入框的 Pika 文件名占位符
 *
 * 不检测（产品功能/非发布内容）：model_registry.py 的 Pika 下载项、
 *   ComfyUI 引导路径、CHANGELOG、.log/.bak/.tmp、workflows.local.json 等。
 *
 * 用法：node tools/check_release_clean.js [打包工程根目录]
 */
const fs = require('fs');
const path = require('path');

const root = path.resolve(process.argv[2] || process.cwd());
console.log('[发布净化校验] 目标:', root);

// 与 electron-builder 打包清单一致：这些目录下的文件才会进发行包
const PACK_DIRS = ['studio', 'desktop', 'bin', 'assets', 'presets'];
const SKIP_DIR = new Set(['node_modules', 'dist', '__pycache__', 'logs', 'outputs', '.git']);
const SKIP_EXT = new Set(['.log', '.tmp', '.pyc', '.png', '.jpg', '.ico', '.zip', '.safetensors', '.mp4', '.webp']);

function collect(dir, rel = '', out = []) {
  let entries;
  try { entries = fs.readdirSync(dir, { withFileTypes: true }); } catch (e) { return out; }
  for (const e of entries) {
    const r = rel ? rel + '/' + e.name : e.name;
    if (e.isDirectory()) {
      if (!SKIP_DIR.has(e.name)) collect(path.join(dir, e.name), r, out);
    } else if (!SKIP_EXT.has(path.extname(e.name).toLowerCase())) {
      out.push(r);
    }
  }
  return out;
}

const files = [];
for (const d of PACK_DIRS) {
  const p = path.join(root, d);
  if (fs.existsSync(p)) collect(p, d, files);
}
// workflows.json 是唯一进包的根目录文件
if (fs.existsSync(path.join(root, 'workflows.json'))) files.push('workflows.json');

const findings = [];
function checkLine(rel, text, re, label) {
  text.split(/\r?\n/).forEach((line, i) => {
    if (re.test(line)) findings.push({ rel, line: i + 1, label, text: line.trim().slice(0, 160) });
  });
}

for (const rel of files) {
  const full = path.join(root, rel);
  let text;
  try { text = fs.readFileSync(full, 'utf-8'); } catch (e) { continue; }

  // 1) 个人 LoRA 名称
  checkLine(rel, text, /my_lora_mmh3i/i, '个人 LoRA: my_lora_mmh3i');
  checkLine(rel, text, /neon_metropolis/i, '个人 LoRA: neon_metropolis');

  // 2) workflows.json 的 Pika 私有方案
  if (rel === 'workflows.json') {
    checkLine(rel, text, /"pika_2step"\s*:/, 'Pika 2步私有方案');
    checkLine(rel, text, /"pika_8step_hd"\s*:/, 'Pika 8步私有方案');
  }

  // 3) 前端 LoRA 占位符
  if (/index\.html$/i.test(rel)) {
    const m = text.match(/<textarea[^>]*id="wf-edit-loras"[^>]*>/i);
    if (m && /pika_h3_flex_turbo/i.test(m[0])) {
      findings.push({ rel, line: text.slice(0, m.index).split('\n').length, label: 'LoRA 占位符含 Pika 文件名', text: m[0].slice(0, 160) });
    }
  }
}

if (findings.length) {
  console.error('\n[发布净化校验] 发现个人配置残留，已中止打包：\n');
  for (const h of findings) {
    console.error(`  - ${h.rel}:${h.line}  [${h.label}]`);
    if (h.text) console.error(`      ${h.text}`);
  }
  console.error('\n请先把个人配置移入开发机 workflows.local.json（不进 git/发行包），再打包。\n');
  process.exit(1);
}

console.log(`[发布净化校验] 通过：扫描 ${files.length} 个将入包文件，无个人配置残留。`);
process.exit(0);
