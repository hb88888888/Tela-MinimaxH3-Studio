# -*- coding: utf-8 -*-
"""常驻引擎管理器（tela serve）。

目的：把「每个任务起一个一次性 render 子进程」改为「维护一个常驻 serve 进程，
模型不变就复用、变了才卸载重载」，从而省掉连续任务反复冷加载的时间。

设计约束：
- 用户无感：不提供任何开关按钮，由调用方按任务参数自动决定走常驻还是回退 render。
- 模型身份 = serve 的启动参数签名（checkpoint / quant / lora / vram 等）。
  相同身份复用进程；不同身份先 POST /free 卸载，再用新参数重启进程。
- 只负责「标准生成」：图像生成走 /v1/images/generations（同步）。
  高级参数（首尾帧/重绘/配音等）由调用方判断并保持原有 render 路径。
- 任何异常都向上抛出 ServeError，调用方据此自动回退 render，绝不中断用户任务。
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable

import requests

STUDIO_DIR = Path(__file__).resolve().parent
ROOT_DIR = STUDIO_DIR.parent
BIN_DIR = ROOT_DIR / "bin"
TELA_EXE = BIN_DIR / ("tela.exe" if os.name == "nt" else "tela")

# 常驻服务端口（17860=中台自身, 17861=MCP 桥接, 17862=常驻引擎）
SERVE_PORT = int(os.environ.get("TELA_SERVE_PORT", "17862"))
BASE_URL = f"http://127.0.0.1:{SERVE_PORT}"


class ServeError(RuntimeError):
    """常驻链路任何失败都抛这个，供调用方回退 render。"""


class ServeManager:
    """进程内唯一的常驻引擎管理器（线程安全）。"""

    _instance: "ServeManager | None" = None
    _instance_lock = threading.Lock()

    def __init__(self) -> None:
        # _lock 只保护字段的瞬时读写，绝不在持锁期间做等待/HTTP 等慢操作，
        # 否则前端轮询 status() 会被阻塞，看不到「加载中」中间态。
        self._lock = threading.RLock()
        # _start_lock 串行化「启动临界区」，防止并发任务重复拉起 serve 进程。
        self._start_lock = threading.Lock()
        self._proc: subprocess.Popen | None = None
        self._signature: str = ""
        self._model: str = ""
        self._port: int = SERVE_PORT
        self._base: str = BASE_URL
        self._log_path: Path | None = None
        # serve.log 的 tail 偏移：常驻进程把进度写在文件里，中台负责转发到日志/HUD
        self._tail_offset: int = 0

    @classmethod
    def instance(cls) -> "ServeManager":
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    # ---------- 签名 / 状态 ----------
    @staticmethod
    def make_signature(launch_args: list[str]) -> str:
        """把 serve 启动参数规范化成签名（忽略顺序无关的重复项差异）。"""
        norm = sorted(a for a in launch_args if a not in ("--port",))
        return hashlib.sha1(" ".join(norm).encode("utf-8")).hexdigest()

    @staticmethod
    def _checkpoint_name(launch_args: list[str]) -> str:
        """从 --checkpoint 参数里取出模型文件名，供界面显示。"""
        for i, arg in enumerate(launch_args):
            if arg == "--checkpoint" and i + 1 < len(launch_args):
                return Path(launch_args[i + 1]).name
        return ""

    def _proc_alive(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def status(self) -> dict[str, Any]:
        """返回常驻引擎当前状态快照，供前端状态点轮询（只读，不触发任何加载）。

        快进快出：拿锁只取字段副本，随后在锁外做 /health 探测。
        这样即使 ensure() 正在等待权重加载（那十几秒），本接口也能立刻返回
        starting 状态，让前端显示「引擎加载中」而不是一直卡在旧的 idle。
        """
        with self._lock:
            proc = self._proc
            alive = proc is not None and proc.poll() is None
            pid = proc.pid if alive and proc is not None else None
            model = self._model
            sig = self._signature
            port = self._port
        if not alive:
            state = "idle"
        else:
            # /health 探测放锁外，避免网络超时把状态接口也堵住
            state = "running" if self._health() is not None else "starting"
        return {
            "state": state,
            "pid": pid,
            "port": port,
            "model": model,
            "signature": sig,
        }

    def _health(self, timeout: float = 2.0) -> dict | None:
        try:
            r = requests.get(f"{self._base}/health", timeout=timeout)
            if r.status_code == 200:
                j = r.json()
                return j if j.get("ready") is True and j.get("status") == "ok" else None
        except Exception:
            pass
        return None

    def pump_output(self, on_line: Callable[[str], None] | None) -> None:
        """把 serve.log 新增的行转发给回调（渲染日志与「生成中」HUD）。

        由调用方在等待加载 / 等待生图的轮询循环里反复调用。偏移单调递增，
        文件被截断/轮转时自动归零。on_line 为 None 时不做事。
        """
        if on_line is None or self._log_path is None:
            return
        try:
            size = self._log_path.stat().st_size
            if size < self._tail_offset:  # 日志被清空/轮转
                self._tail_offset = 0
            if size == self._tail_offset:
                return
            with open(self._log_path, "rb") as f:
                f.seek(self._tail_offset)
                chunk = f.read(size - self._tail_offset)
                self._tail_offset = size
            text = chunk.decode("utf-8", errors="replace")
            for raw in text.splitlines():
                line = raw.rstrip("\r").strip()
                if line:
                    on_line(line)
        except (OSError, ValueError):
            pass

    # ---------- 生命周期 ----------
    def ensure(self, launch_args: list[str], log: Callable[[str], None] | None = None,
               wait_timeout: float = 90.0,
               on_line: Callable[[str], None] | None = None) -> None:
        """确保常驻引擎以指定启动参数就绪。签名不变直接复用，否则卸载重启。

        关键：持 _lock 只做「判断 + 起进程 + 记字段」这类瞬时操作；漫长的权重
        加载等待放在锁外，且用 _start_lock 串行化，避免并发任务重复拉起进程。
        进程一旦拉起，status() 立刻能读到 pid/model → 前端显示「加载中」。
        """
        sig = self.make_signature(launch_args)

        # 快路径：已在跑、签名相同、且健康 → 直接复用（健康探测放锁外）
        with self._lock:
            proc = self._proc
            fast = (proc is not None and proc.poll() is None and sig == self._signature)
        if fast and self._health() is not None:
            return

        # 慢路径：串行化启动临界区，防止两个任务同时各起一个 serve
        with self._start_lock:
            # 拿锁后再复查一次（前一个并发任务可能已经把引擎起好了）
            with self._lock:
                proc = self._proc
                if proc is not None and proc.poll() is None and sig == self._signature:
                    already_ok = self._health() is not None
                else:
                    already_ok = False
            if already_ok:
                return

            # 身份变了或进程不在：先干净卸载旧进程
            self._shutdown_locked(log)
            if not TELA_EXE.is_file():
                raise ServeError("找不到 tela.exe，无法启用常驻引擎")

            log_path = ROOT_DIR / "logs" / "serve.log"
            try:
                log_path.parent.mkdir(parents=True, exist_ok=True)
                log_fd = open(log_path, "a", encoding="utf-8", errors="replace")
            except OSError:
                log_fd = subprocess.DEVNULL
            self._log_path = log_path
            # 从文件当前末尾开始 tail，避免把历史日志当成新进度转发
            try:
                self._tail_offset = log_path.stat().st_size
            except OSError:
                self._tail_offset = 0

            cmd = [str(TELA_EXE), "serve", *launch_args, "--port", str(self._port)]
            if log:
                log(f"[常驻] 启动引擎：{' '.join(launch_args)}")
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            try:
                new_proc = subprocess.Popen(
                    cmd, stdout=log_fd, stderr=subprocess.STDOUT,
                    creationflags=creationflags,
                    cwd=str(BIN_DIR),
                )
            except Exception as e:
                log_fd.close() if log_fd != subprocess.DEVNULL else None
                raise ServeError(f"启动常驻引擎失败：{e}")

            # 进程刚起就登记字段：此刻 status() 读到 pid/model 但 health 未通过
            # → 返回 starting，前端立刻显示「引擎加载中」。持锁时间极短。
            with self._lock:
                self._proc = new_proc
                self._signature = sig
                self._model = self._checkpoint_name(launch_args)

        # ===== 以下在 _start_lock 与 _lock 之外，漫长的权重加载不阻塞任何查询 =====
        deadline = time.monotonic() + wait_timeout
        while time.monotonic() < deadline:
            self.pump_output(on_line)  # 转发权重加载阶段的实时进度到日志/HUD
            with self._lock:
                cur = self._proc
                exited = cur is not None and cur.poll() is not None
                code = cur.returncode if exited else None
            if exited:
                raise ServeError(f"常驻引擎进程退出（code={code}）")
            if self._health() is not None:
                self.pump_output(on_line)  # 转发最后的 ready 横幅
                if log:
                    with self._lock:
                        pid = self._proc.pid if self._proc is not None else "?"
                        model = self._model
                    log(f"[常驻] 引擎已就绪，模型常驻显存（PID={pid}，模型={model or '默认'}）")
                return
            time.sleep(1.0)
        raise ServeError(f"常驻引擎 {wait_timeout}s 内未就绪")

    # ---------- 图像生成 ----------
    def generate_image(
        self,
        prompt: str,
        size: str,
        seed: int,
        steps: int,
        cfg: float | None,
        log: Callable[[str], None] | None = None,
        cancel_check: Callable[[], bool] | None = None,
        cancel_sleep: Callable[[float], None] | None = None,
        timeout: float = 240.0,
        on_line: Callable[[str], None] | None = None,
    ) -> bytes:
        """走常驻引擎生成图片，返回 PNG 字节。失败抛 ServeError 供回退。"""
        if not self._proc_alive() or not self._health():
            raise ServeError("常驻引擎不可用")

        payload: dict[str, Any] = {
            "prompt": prompt,
            "size": size,
            "seed": int(seed),
            "response_format": "b64_json",
        }
        if steps and steps > 0:
            payload["steps"] = int(steps)
        if cfg is not None:
            payload["cfg"] = float(cfg)

        if log:
            log(f"[常驻] 提交生图（{size}, seed={seed}, steps={steps}）...")
        try:
            # 同步请求，用 poll 循环支持取消检查
            resp = self._post_with_cancel(
                "/v1/images/generations", payload,
                timeout=timeout, cancel_check=cancel_check, cancel_sleep=cancel_sleep,
                on_line=on_line,
            )
        except ServeError:
            raise
        except Exception as e:
            raise ServeError(f"常驻生图请求失败：{e}")

        try:
            j = resp.json()
            b64 = (j.get("data") or [{}])[0].get("b64_json", "")
            if not b64:
                raise ServeError("常驻生图返回为空")
            raw = base64.b64decode(b64)
            if raw[:8] != b"\x89PNG\r\n\x1a\n":
                raise ServeError("常驻生图返回不是有效 PNG")
            return raw
        except ServeError:
            raise
        except Exception as e:
            raise ServeError(f"解析常驻生图结果失败：{e}")

    def _post_with_cancel(
        self, path: str, payload: dict[str, Any], timeout: float,
        cancel_check: Callable[[], bool] | None,
        cancel_sleep: Callable[[float], None] | None,
        on_line: Callable[[str], None] | None = None,
    ) -> requests.Response:
        """用后台线程发 POST，主线程轮询取消状态，兼顾取消响应与同步语义。"""
        result: dict[str, Any] = {}

        def worker() -> None:
            try:
                result["resp"] = requests.post(
                    f"{self._base}{path}", json=payload, timeout=timeout
                )
            except Exception as e:
                result["err"] = e

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        while t.is_alive():
            self.pump_output(on_line)  # 转发 DiT 推理/decode 阶段的实时进度
            if cancel_check and cancel_check():
                raise ServeError("任务已取消")
            if cancel_sleep:
                cancel_sleep(0.2)
            else:
                time.sleep(0.2)
        self.pump_output(on_line)  # 收尾：转发落盘前的最后几行
        if "err" in result:
            raise result["err"]
        resp = result.get("resp")
        if resp is None:
            raise ServeError("常驻请求无响应")
        if resp.status_code >= 400:
            raise ServeError(f"常驻请求 HTTP {resp.status_code}: {resp.text[:200]}")
        return resp

    # ---------- 卸载 / 关闭 ----------
    def free(self, log: Callable[[str], None] | None = None) -> bool:
        """卸载显存但保留进程（供换模型时快速重载）。"""
        with self._lock:
            if not self._proc_alive():
                return False
            try:
                r = requests.post(f"{self._base}/free", json={}, timeout=20)
                if log and r.status_code == 200:
                    log("[常驻] 已卸载旧模型显存")
                return r.status_code == 200
            except Exception:
                return False

    def shutdown(self, log: Callable[[str], None] | None = None) -> None:
        with self._lock:
            self._shutdown_locked(log)

    def _shutdown_locked(self, log: Callable[[str], None] | None = None) -> None:
        proc = self._proc
        if proc is not None:
            try:
                requests.post(f"{self._base}/free", json={}, timeout=3)
            except Exception:
                pass
            if proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=8)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
            if log:
                log("[常驻] 引擎已关闭，显存释放")
        self._proc = None
        self._signature = ""
        self._model = ""
