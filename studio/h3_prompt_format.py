# -*- coding: utf-8 -*-
"""MiniMax H3 Ref2VA 官方六段提示词格式化（从 comfy_mcp_http.py 移植适配）。

服务端兜底：任何入口（网页 / MCP 桥接 / 方案库 / LibTV）提交视频生成前都会走这里，
把自由格式提示词整理成 H3 官方六段结构：拆 [Shot N]、排时间戳、台词包 <d>、
无台词补静默约束、清画面文字诱因词。

注意：不做中译英。正文需英文（由 MCP instructions 约束 Agent），本模块只保留
<d> 里的中文台词原文。检测到中文正文只告警不阻断，避免网页端中文直提完全不可用。
"""
from __future__ import annotations

import re

_H3_SIX_SECTIONS = (
    "subject_definitions", "summary", "retention_analysis",
    "detailed_description", "overall_soundscape", "non_diegetic_music",
)

_CN_DIGIT = {"零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4,
             "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def _cn2int(s):
    s = str(s).strip()
    if s.isdigit():
        return int(s)
    if s in _CN_DIGIT:
        return _CN_DIGIT[s]
    if "十" in s:
        a, _, b = s.partition("十")
        return (_CN_DIGIT.get(a, 1) if a else 1) * 10 + (_CN_DIGIT.get(b, 0) if b else 0)
    return 1


# 镜头标记：第N个镜头 / 镜头N / 镜N / 第N段 / Shot N / 场景N
# 兼容 "[Shot 1/3] (00:00-00:06)"：把 /总数 和时间区间一起吃掉
_SHOT_RE = re.compile(
    r"\[?\s*"
    r"(?:第\s*([一二三四五六七八九十两0-9]+)\s*个?\s*镜头"
    r"|镜头\s*([一二三四五六七八九十两0-9]+)"
    r"|镜\s*([一二三四五六七八九十两0-9]+)"
    r"|第\s*([一二三四五六七八九十两0-9]+)\s*段"
    r"|Shot\s*(\d+)"
    r"|场景\s*([一二三四五六七八九十两0-9]+))"
    r"(?:\s*/\s*\d+)?"
    r"\s*\]?"
    r"(?:\s*[（(]?\s*\d{1,2}:\d{2}(?::\d{2})?\s*[-–—]\s*\d{1,2}:\d{2}(?::\d{2})?\s*[）)]?)?"
    # 兼容 "At 00:05.000," / "At 00:05," 这类绝对时间戳：吃掉以免与转换器生成的重复
    r"(?:\s*At\s*\d{1,2}:\d{2}(?::\d{2})?(?:\.\d{1,3})?\s*[,，]?)?"
    r"(?:\s*[-–—]\s*)?",
    re.I)

_D_TAG_RE = re.compile(r"<d>\s*\[[^\]]+\].*?</d>", re.I | re.S)

_TEXT_TRIGGER_RE = re.compile(
    r"(?:两个?角色|所有人?|角色|人物)?\s*不?互换?[^，。；;]*?(?:台词|对白)"
    r"|(?:中文\s*)?(?:人声\s*)?(?:台词|对白|旁白)\s*(?:与|和|、|，)?"
    r"|(?:画面|屏幕|视频)\s*(?:上)?\s*(?:出现|显示)?\s*(?:字幕|文字|标题|水印)"
    r"|(?:无|不要|不加)\s*(?:字幕|文字|水印|logo|Logo|LOGO)")

_PHYSICAL_FRAME_CLAUSE = (
    "The visible frame contains only the physical scene, the characters and their "
    "real actions; spoken lines belong to the audio track."
)

_QUOTE_RE = re.compile(
    r"[\u201c\u201d\u300c\u300d\u300e\u300f\u2018\u2019\"]([^\u201c\u201d\u300c\u300d"
    r"\u300e\u300f\u2018\u2019\"]{1,80})[\u201c\u201d\u300c\u300d\u300e\u300f\u2018\u2019\"]")

_NAME_LABEL_RE = re.compile(
    r"(?:character|named|called|alias|role|persona|角色|人物|名叫|名为|人称)\s*[\"“「『']\s*$", re.I)

_SPEAK_CUE_RE = re.compile(
    r"(?:说|道|讲|回答|答|喊|问|回应|念|读|复述|says?|speaks?|replies?|answered?|asks?|"
    r"utters?|murmurs?|whispers?|exclaims?)\s*[:：]?\s*$", re.I)

_PARAM_NOISE_RE = re.compile(
    r"\{\{\s*node:[^}]*\}\}"
    r"|(?:用|采用|使用)?\s*\d*\s*步(?:草稿|HD|高清|满血)?\s*工作流"
    r"|(?:时长|大约|约)?\s*\d+(?:\.\d+)?\s*秒(?:钟)?"
    r"|\b\d{3,4}\s*[pP]\b"
    r"|\b\d{1,2}\s*[:：]\s*\d{1,2}\b"
    r"|(?:画面|图像)?\s*比例\s*[:：]?")

_SILENT_CLAUSE = ("remains completely silent with lips naturally closed, no dialogue, "
                  "no narration, and no vocal sounds")

# 12-15 新增：无词发声（怒吼/喊叫/欢呼）是独立第三类，既不是 <d> 台词、也不是静默。
# 旧格式化器只认 <d>/引号，把"无词怒吼"判成无对话 → 强塞 completely silent + no vocal sounds。
# 于是正文让角色张嘴露齿怒吼、约束又让他闭嘴不出声，矛盾指令逼 H3 自己编词
# （实测 S4 爽点镜音轨冒出"若英志是啊！"）。这类镜头只允许无词发声，禁止可辨识话语。
_VOCAL_ACTION_RE = re.compile(
    r"\b(?:roar\w*|shout\w*|yell\w*|scream\w*|exclaim\w*|cheer\w*|howl\w*|bellow\w*|gasp\w*|"
    r"cry|cries|cried|crying|call(?:s|ed|ing)?\s+out|"
    r"let(?:s|ting)?\s+(?:out|loose)\s+(?:a\s+)?(?:roar|shout|cry|scream|yell)\w*|"
    r"wordless\s+(?:shout|roar|cry|vocal)\w*|non-?lexical\s+(?:vocal|sound)\w*|"
    r"non-?verbal\s+vocal(?:ization)?s?)"
    r"|怒吼|嘶吼|呐喊|欢呼|惊呼|喊叫|吼叫|叫喊|大喊|大叫|吼声|喊声"
)
# 只排除紧贴发声词的否定（no shout / without shouting / never roars），
# 不把 "no speech / no narration" 误当否定——它们否的是话语，不是无词喊叫。
_VOCAL_NEGATION_RE = re.compile(
    r"(?:no|without|not|never|does\s*n[o']?t|did\s*n[o']?t|stop(?:s|ped)?|cease(?:s|d)?)\s+"
    r"(?:\w+\s+){0,2}$",
    re.I,
)
_WORDLESS_VOCAL_CLAUSE = (
    "may utter only a wordless, non-lexical vocal sound exactly as described "
    "(no intelligible words, no dialogue and no narration); the mouth moves only "
    "for that sound and closes afterwards"
)


def has_wordless_vocal(text) -> bool:
    """正文（<d> 台词除外）是否明确安排了无词人声动作（怒吼/喊叫/欢呼）。

    这是独立于「<d> 台词」「静默」的第三类：角色张嘴发声但不出可辨识词语。
    命中后格式化器不能再注入 completely silent / no vocal sounds，否则指令自相矛盾、
    H3 会凭空编一句无意义台词（实测 S4 爽点镜冒出"若英志是啊！"）。
    """
    stripped = _D_TAG_RE.sub(" ", str(text or ""))
    for m in _VOCAL_ACTION_RE.finditer(stripped):
        pre = stripped[max(0, m.start() - 40):m.start()]
        if _VOCAL_NEGATION_RE.search(pre):
            continue
        return True
    return False


def has_cjk_outside_dialogue(text) -> bool:
    """六段正文里除 <d> 台词外是否还有中文（中文叙述会诱发 H3 烧字幕）。"""
    stripped = _D_TAG_RE.sub(" ", str(text or ""))
    return bool(re.search(r"[\u4e00-\u9fff]", stripped))


# 12-15 决策：原「中文正文 + 可辨识人声词」内部硬拦截（has_cjk_with_vocal_sfx）已撤销。
# 胡言乱语改由提示词源头规范解决：MCP instructions 引导 Agent 写英文正文 + 非语义化人声描述，
# validate_h3_prompt 只记风险警告、不阻断提交。避免词表误伤正常中文生成。

# 12-15 新增：末镜头"定格交接给下一镜"是分段拼接旧思路残留。中台一次成型、没有下一镜，
# 写它会让最后一镜定格、衔接生硬跳变。清理这类矛盾句，但不动 Hard cut（用户明确切镜时保留）。
# 两步替换：① 删掉"交接给下一镜"整句（兼容 hand-off / hand off、有无破折号）；
# ② 把"ending on a held freeze-frame:"前缀换成连续承接句，保留其后的画面描述。
_HANDOFF_TAIL_RE = re.compile(
    r"\s*[—–\-]{0,2}\s*this\s+final\s+held\s+frame\s+is\s+the\s+hand[\s\-]?off\s+to\s+the\s+next\s+shot\s*\.?",
    re.I,
)
_FREEZE_HEAD_RE = re.compile(
    r"\bending\s+on\s+a\s+held\s+freeze-frame\s*:\s*",
    re.I,
)
_FREEZE_BARE_RE = re.compile(
    r"\b(?:a\s+)?held\s+freeze-frame\b",
    re.I,
)


def strip_stale_handoff(text) -> tuple:
    """清理末镜定格交接矛盾句，返回 (清理后文本, 是否改动)。

    只处理 detailed_description 里最后一个 [Shot N] 段（末镜）；
    Hard cut 等切镜指令一律不动——用户明确要切镜时保留。
    """
    t = str(text or "")
    if not t or "freeze" not in t.lower() and "hand" not in t.lower():
        return t, False
    m = re.search(r"(?ms)^detailed_description\s*:\s*(.*?)(?=^[a-z_]+\s*:|\Z)", t)
    if not m:
        return t, False
    block = m.group(1)
    # 定位最后一个 [Shot N] 段，只在其中清理
    shots = list(re.finditer(r"\[Shot\s*\d+\]", block))
    if not shots:
        return t, False
    start = shots[-1].start()
    head, tail = block[:start], block[start:]
    orig = tail
    tail = _HANDOFF_TAIL_RE.sub("", tail)
    tail = _FREEZE_HEAD_RE.sub("the motion continues smoothly as ", tail)
    tail = _FREEZE_BARE_RE.sub("a smooth continuous motion", tail)
    tail = re.sub(r"\s{2,}", " ", tail)
    if tail == orig:
        return t, False
    new_block = head + tail
    return t[:m.start(1)] + new_block + t[m.end(1):], True


def ensure_visual_purity(text) -> str:
    """把'画面只有物理场景'的正面限定插进 detailed_description，不写禁止清单。"""
    t = str(text or "").strip()
    if not t or _PHYSICAL_FRAME_CLAUSE in t:
        return t
    if re.search(r"(?:read|reading|sign|label|title|saying|display)\w*\s+[\"“]", t, re.I):
        return t
    m = re.search(r"(?ms)^detailed_description\s*:\s*(.*?)(?=^[a-z_]+\s*:|\Z)", t)
    if not m:
        return t.rstrip() + "\n\n" + _PHYSICAL_FRAME_CLAUSE
    body = m.group(1).rstrip()
    return (t[:m.start(1)] + body + "\n" + _PHYSICAL_FRAME_CLAUSE + "\n\n"
            + t[m.end(1):].lstrip("\n"))


def _is_dialogue_quote(seg_no_d, match, has_d_tag) -> bool:
    q = match.group(1).strip()
    if not q:
        return False
    before = seg_no_d[:match.start()]
    if has_d_tag:
        return False
    if _NAME_LABEL_RE.search(before):
        return False
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", q))
    cue = bool(_SPEAK_CUE_RE.search(before))
    if match.group(0).startswith('"'):
        return cue and has_cjk
    if has_cjk:
        return cue or len(q) <= 30
    return cue


def _tc(sec):
    sec = max(0.0, float(sec))
    return "%02d:%06.3f" % (int(sec // 60), sec % 60)


def _split_shots(text):
    """按镜头标记切分；无标记时视为单镜头。"""
    marks = []
    for m in _SHOT_RE.finditer(text):
        pre = text[max(0, m.start() - 40):m.start()].rstrip()
        if re.search(r"(?i)\b(?:as|like|than|from|to)\s*$", pre):
            continue
        if re.match(r"(?i)shots?\b", text[m.start():]) and not re.match(r"(?i)shot\s*\d", text[m.start():]):
            continue
        marks.append(m)
    if not marks:
        return [text.strip()]
    pre = text[:marks[0].start()].strip(" ，,。;；：:")
    shots = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        seg = text[m.end():end].strip(" ，,。;；：:")
        if i == 0 and pre:
            seg = (pre + " " + seg).strip()
        if seg:
            shots.append(seg)
    return shots or [text.strip()]


def _dialect(q):
    return "Chinese" if re.search(r"[\u4e00-\u9fff]", q) else "English"


def format_h3_ref_prompt_auto(prompt, duration=None, n_images=1):
    """把结构化描述整理成 H3 官方 6 段：拆镜头、排时间戳、清掉文字诱因词。

    返回 (文本, 是否发生转换)。已是完整六段则原样返回 (文本, False)。
    """
    text = str(prompt or "").strip()
    if not text:
        return text, False
    if all(re.search(r"(?m)^\s*%s\s*:" % s, text) for s in _H3_SIX_SECTIONS):
        return text, False
    try:
        # 时间戳先占位保护：\d{1,2}:\d{1,2} 本来是清理"比例16:9"用的，
        # 会误伤 00:05 → 变成 .000，让 H3 读错镜头时序（实测诱发胡言乱语）
        _tc_tokens = []
        def _stash_tc(m):
            _tc_tokens.append(m.group(0))
            return "\x00TC%d\x00" % (len(_tc_tokens) - 1)
        text = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?(?:\.\d{1,3})?\b", _stash_tc, text)
        clean = _PARAM_NOISE_RE.sub(" ", text)
        clean = re.sub(r"\x00TC(\d+)\x00",
                       lambda m: _tc_tokens[int(m.group(1))], clean)
        clean = _TEXT_TRIGGER_RE.sub(" ", clean)
        clean = re.sub(r"\s{2,}", " ", clean).strip(" ，,。;；：:")
        shots = _split_shots(clean)
        n = len(shots)
        try:
            total = float(duration) if duration else 0.0
        except (TypeError, ValueError):
            total = 0.0

        detail, speaker, any_dialogue, any_wordless = [], 0, False, False
        # 全文级判断：无词发声常写在 [Audio]/动作段，未必落在含 <d> 的镜头里；
        # 用整段 clean 判断，保证只要有一处安排了怒吼，就不会给任何镜头误塞完全静默。
        wordless_global = has_wordless_vocal(clean)
        for i, seg in enumerate(shots):
            d_tags = _D_TAG_RE.findall(seg)
            seg_no_d = _D_TAG_RE.sub(" ", seg)
            quotes = []
            for qm in _QUOTE_RE.finditer(seg_no_d):
                if _is_dialogue_quote(seg_no_d, qm, bool(d_tags)):
                    quotes.append(qm.group(1).strip())
            body = re.sub(r"[\u201c\u201d\u300c\u300d\u300e\u300f\u2018\u2019\"]", "", seg_no_d)
            body = re.sub(r"(?:说|道|回答|答|讲|喊|问|回应|念|读)\s*[:：]?\s*$", "", body.strip())
            body = re.sub(r"\s{2,}", " ", body).strip(" ，,。;；：:.")
            body = re.sub(r"[\s，,。;；：:]+$", "", body)
            has_dialogue = bool(d_tags or quotes)
            any_dialogue = any_dialogue or has_dialogue
            # 无 <d> 台词但正文安排了无词怒吼 → 不能塞"完全静默/no vocal sounds"
            seg_wordless = (not has_dialogue) and wordless_global
            any_wordless = any_wordless or seg_wordless

            if i == 0:
                head = "[Shot 1]"
            else:
                at = total * i / n if total else 5.0 * i
                head = "[Shot %d] At %s," % (i + 1, _tc(at))
            parts = [head]
            if body:
                parts.append(body + ("" if body.endswith(("。", ".", "！", "!", "？", "?")) else "."))
            for d in d_tags:
                parts.append(d.strip())
            if quotes:
                for q in quotes:
                    speaker += 1
                    s = ((speaker - 1) % 4) + 1
                    parts.append("<Subject %d> (S%d) says, <d>[%s] %s</d>"
                                 % (s, s, _dialect(q), q))
            if has_dialogue:
                parts.append("After speaking, the character closes the mouth and remains "
                             "quiet until the next shot.")
            elif seg_wordless:
                # 无词发声：允许嘴动出声，但明确禁止可辨识话语，避免 H3 自己编词
                parts.append("<Subject 1> %s." % _WORDLESS_VOCAL_CLAUSE)
            else:
                parts.append("<Subject 1> %s." % _SILENT_CLAUSE)
            detail.append(" ".join(parts))

        detail.append(_PHYSICAL_FRAME_CLAUSE)

        n_subj = max(1, min(int(n_images or 1), 9))
        subj = "\n".join(
            "<Subject %d> is the visible subject in <Picture %d>; keep identity and "
            "defining visual features from the reference." % (j, j)
            for j in range(1, n_subj + 1))
        retention = "\n".join(
            "<Subject %d> (appears in [Shot 1]%s): fully_preserved - identity and "
            "defining visual features from <Picture %d> are retained."
            % (j, (", [Shot %d]" % n) if n > 1 else "", j)
            for j in range(1, n_subj + 1))

        dur_txt = ("about %g seconds" % total) if total else "the full clip"
        summary = "[reference generation] A %d-shot clip lasting %s" % (n, dur_txt)
        if any_dialogue:
            summary += ", with dialogue delivered by the on-screen subjects"
        elif any_wordless:
            summary += ", with wordless vocal sounds and no spoken dialogue"
        summary += "."
        if any_dialogue:
            overall = ("Ambient room tone, faint breaths and physical sounds are audible "
                       "throughout; the spoken lines belong to the audio track only.")
        elif any_wordless:
            # 无词怒吼场景：只说"没有可辨识话语/台词/旁白"，不再写 no character speaks
            overall = ("Ambient room tone, sound design and the described wordless vocal "
                       "sounds are audible; no intelligible speech, no dialogue and no "
                       "narration occur.")
        else:
            overall = ("Only ambient room tone and faint breaths are audible; no character speaks, "
                       "no dialogue and no narration occur.")

        out = "\n\n".join([
            "subject_definitions:\n" + subj,
            "summary:\n" + summary,
            "retention_analysis:\n" + retention,
            "detailed_description:\n" + "\n".join(detail),
            "overall_soundscape:\n" + overall,
            "non_diegetic_music:\nN/A",
        ])
        return out, True
    except Exception:
        return text, False


# ---- 提交前校验：对齐 8899 comfy_mcp_http.py 的胡言乱语/字幕防护 ----
_SILENT_MARK_RE = re.compile(
    r"silent|no dialogue|no vocal|lips\s+(?:remain|stay|naturally)\s+closed|静默|闭嘴|不说话|无台词"
    # 无词发声约束也算"已安排声音"：它明写了 no intelligible words / no dialogue，
    # 不该再被下面第 2 道警告误报成"既没台词也没静默"。
    r"|wordless|non-?lexical|no\s+intelligible|no\s+character\s+speaks",
    re.I,
)


def validate_h3_prompt(prompt) -> list:
    """返回 H3 提示词风险警告列表（对齐 8899 的三道校验）。

    H3 会自动填满没安排声音的空白时间段：无台词又没写静默约束 → 模型自己编台词
    （胡言乱语 + 乱码字幕）。英文 <d> 八成是角色名被误当台词，H3 会真的念出来。
    中文正文会被烧成画面字幕。
    """
    text = str(prompt or "")
    if not text:
        return []
    warns = []

    # 1. 中文正文（<d> 台词除外）会诱发画面字幕
    if has_cjk_outside_dialogue(text):
        warns.append(
            "提示词六段正文含中文（<d> 台词除外），H3 会把中文烧成画面字幕；"
            "请把正文全部改成英文，台词原文保留在 <d>[Chinese] ...</d>。"
        )

    # 2. 既无 <d> 台词也无静默约束 → 留空场让 H3 自由发挥
    if not _D_TAG_RE.search(text) and not _SILENT_MARK_RE.search(text):
        warns.append(
            "提示词既没有 <d> 台词、也没有静默约束；H3 会自动填满空白声音段，"
            "容易出现角色胡言乱语和乱码字幕。请在 detailed_description 加 "
            "'<Subject N> remains completely silent with lips naturally closed, no dialogue, no narration, no vocal sounds.'"
        )

    # 2b. 正文安排了无词怒吼/喊叫，却又写"完全静默/no vocal sounds" → 指令自相矛盾
    #     （格式化器已自动修正此冲突；这道警告兜住"用户/方案库直接提交完整六段"的路径）
    if has_wordless_vocal(text) and re.search(
        r"completely\s+silent|no\s+vocal\s+sounds|no\s+character\s+speaks", text, re.I
    ):
        warns.append(
            "提示词正文安排了无词发声（roar/shout/cheer），却同时写了『completely silent / "
            "no vocal sounds / no character speaks』。让角色张嘴怒吼又禁止出声，H3 会自己编出"
            "无意义台词（实测冒出『若英志是啊！』）。请只写「wordless, non-lexical vocal sound, "
            "no intelligible words, no dialogue, no narration」，不要写完全静默。"
        )

    # 3. 英文 <d> 台词多半是角色名被误当台词（H3 会真的念出来）
    for d in _D_TAG_RE.findall(text):
        if re.search(r"\[English\]", d, re.I):
            warns.append(
                "发现英文台词 <d>[English] ...</d>，请确认它不是角色名/别名标注；"
                "H3 会把 <d> 内容真的念出来（实测 3-4 秒冒出 'The scholar in stone blue'）。"
                "角色名只能写在 <Subject N> 描述里，绝不进 <d>，台词请用中文原文 <d>[Chinese] ...</d>。"
            )
            break

    # 5. 末镜"定格交接给下一镜"→ 中台一次成型没有下一镜，会让收尾定格、衔接生硬跳变
    if re.search(r"held\s+freeze-frame|hand-?off\s+to\s+the\s+next\s+shot", text, re.I):
        warns.append(
            "提示词含『定格交接/held freeze-frame / hand-off to the next shot』；中台一次成型、不存在下一镜可交接，"
            "写它会让最后一镜定格、衔接生硬跳变。请改成镜头间动作/运镜连续承接的自然过渡；若确实要定格结尾请明确说明。"
        )

    # 4. 台词集中在前段、后面长时间空场 → H3 会自己编台词填时间（实测中文胡言乱语）
    #    抽查 detailed_description 里最后一个 <d> 所在镜头 vs 最后一个镜头的起始时间。
    m = re.search(r"(?ms)^detailed_description\s*:\s*(.*?)(?=^[a-z_]+\s*:|\Z)", text)
    if m and _D_TAG_RE.search(m.group(1)):
        shot_lines = [ln for ln in m.group(1).splitlines() if re.search(r"\[Shot\s*\d+\]", ln)]
        last_d_line = max((i for i, ln in enumerate(shot_lines) if _D_TAG_RE.search(ln)), default=-1)
        if last_d_line >= 0 and last_d_line < len(shot_lines) - 1:
            warns.append(
                "台词只在前面的镜头出现，后面还有 %d 个镜头没有声音安排；"
                "H3 会自己编台词填满空白（实测冒出无意义中文）。"
                "请给后面的镜头补静默约束，或把台词分散到各镜头；"
                "台词说完到镜头结束之间用时间戳安排『说完闭嘴 + 新动作/切镜』。"
                % (len(shot_lines) - 1 - last_d_line)
            )

    return warns
