#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_fight_shot.py — 武打镜头设计稿 + H3 提示词 双交付物自检。

只查可机械判定的东西：时长上限、每镜必备字段、空间读数、切点、字段顺序、
正文语言、占位符、慢动作/冻帧、泛化词、火花源、拍点密度。打得好不好、
受力是否合理、位置账本是否闭合，必须人工看，脚本不越权。

用法:
  python check_fight_shot.py <design.md>
      [--max-shot 10]
      [--json]
      [--self-test]

退出码: 0 = 无 FAIL, 1 = 有 FAIL, 2 = 用法错误
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SHOT_HEAD_RE = re.compile(r"^[ \t#>*_\-|]*\s*【镜头\s*(\d+)\s*】", re.M)
DUR_RE = re.compile(r"时长\s*[:：]?\s*(\d+(?:\.\d+)?)\s*(?:s|S|秒)")
DIST_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:米|m\b|meters?|m\s)")
H3_BASE = ["integrated_multimodal_description", "overall_soundscape", "non_diegetic_music"]
H3_REF = [
    "subject_definitions",
    "summary",
    "retention_analysis",
    "detailed_description",
    "overall_soundscape",
    "non_diegetic_music",
]
ANY_CUT_RE = re.compile(r"\[Shot\s+(\d+)\]\s*At\s+(\d{1,2}):(\d{2})\.(\d{3})")
FIRST_TS_RE = re.compile(r"\[Shot\s+1\]\s*At\s+\d{1,2}:\d{2}\.\d{3}")
D_PAT = re.compile(r"<d>.*?</d>", re.S | re.I)
QUOTE_PAT = re.compile(r"\"[^\"]*\"|“[^”]*”")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
SLOW_RE = re.compile(r"slow[\s-]?motion|慢动作|慢镜", re.I)
FREEZE_RE = re.compile(r"freeze[\s-]?frame|frozen frame|冻帧|定帧不动", re.I)
SPARK_RE = re.compile(r"火星|火花|sparks?\b", re.I)
# 火花只在金属对金属、金属对石时出现。木头、泥土、布料、瓦片、皮革不会冒火星。
NON_SPARK_SOURCE = (
    "木", "杆", "柱", "梁", "瓦", "土", "泥", "布", "棉", "麻", "皮",
    "wood", "timber", "shaft", "pillar", "beam", "tile", "earth", "cloth", "leather",
)
TIMED_BEAT_RE = re.compile(r"\d+\.\d+\s*[–\-~]\s*\d+\.\d+\s*s")
GENERIC = ["激烈打斗", "一顿乱打", "激烈对抗", "大打出手", "intense fight", "combat action", "fierce battle"]
PLACEHOLDERS = ["S.SS", "MM:SS", "XX", "<role", "<style", "<plausible", "TBD", "待填"]

SHOT_FIELDS = {
    "机位": ("景别", "机位"),
    "空间": ("空间读数", "空间"),
    "动作": ("动作分解", "动作"),
    "接触": ("接触点", "接触"),
    "防穿模": ("防穿模", "穿模"),
    "运镜": ("运镜",),
}
CONTACT_WORDS = ("接触", "命中", "打中", "格挡", "挡住", "劈中", "撞", "擦", "踢中", "顶", "架住", "磕")
FEEDBACK_WORDS = (
    "踉跄", "退半", "后仰", "震颤", "失衡", "滑", "闷哼", "偏", "弓背", "跪",
    "扶地", "甩", "晃", "卸力", "侧滚", "内扣", "沉",
)


@dataclass
class Issue:
    id: str
    level: str
    message: str

    def as_dict(self) -> dict:
        return {"id": self.id, "level": self.level, "message": self.message}


@dataclass
class Result:
    shots: int = 0
    durations: list = field(default_factory=list)
    issues: list = field(default_factory=list)

    def add(self, level: str, issue_id: str, message: str) -> None:
        self.issues.append(Issue(issue_id, level, message))

    @property
    def passed(self) -> bool:
        return not any(i.level == "fail" for i in self.issues)

    def as_dict(self, path: str | None = None) -> dict:
        return {
            "file": path,
            "shots": self.shots,
            "durations": self.durations,
            "total_seconds": round(sum(self.durations), 2),
            "passed": self.passed,
            "issues": [i.as_dict() for i in self.issues],
        }


def split_shots(text: str) -> list[tuple[int, str]]:
    heads = list(SHOT_HEAD_RE.finditer(text))
    out: list[tuple[int, str]] = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        out.append((int(m.group(1)), text[m.start():end]))
    return out


def strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def h3_blocks(text: str) -> list[str]:
    return [b.strip() for b in re.findall(r"```[a-zA-Z0-9_-]*\s*\n(.*?)```", text, re.S)]


def pick_h3(text: str) -> str:
    best, score_best = "", -1
    for block in h3_blocks(text):
        score = 3 * block.count("integrated_multimodal_description:")
        score += 3 * block.count("detailed_description:")
        score += 3 * block.count("subject_definitions:")
        score += block.count("overall_soundscape:")
        score += block.count("non_diegetic_music:")
        if score > score_best:
            best, score_best = block, score
    return best


def check_design(text: str, res: Result, max_shot: float) -> None:
    body = strip_code_blocks(text)
    shots = split_shots(body)
    res.shots = len(shots)
    if not shots:
        res.add("fail", "D1", "没找到任何 【镜头 N】 段落；设计稿必须逐镜成文。")
        return

    nums = [n for n, _ in shots]
    if nums != list(range(1, len(nums) + 1)):
        res.add("fail", "D1", f"镜号不是 1..N 连续：{nums}。")

    for n, seg in shots:
        m = DUR_RE.search(seg)
        if not m:
            res.add("fail", "D2", f"镜头 {n} 没写时长（格式：时长 X.Xs）。")
            res.durations.append(0.0)
        else:
            dur = float(m.group(1))
            res.durations.append(dur)
            if dur <= 0:
                res.add("fail", "D2", f"镜头 {n} 时长非法：{dur}s。")
            elif dur > max_shot + 1e-6:
                res.add("fail", "D2", f"镜头 {n} 时长 {dur:g}s 超过单镜上限 {max_shot:g}s，应拆镜。")

        for label, keys in SHOT_FIELDS.items():
            if not any(k in seg for k in keys):
                res.add("fail", "D3", f"镜头 {n} 缺「{label}」信息。")

        if "空间" in seg:
            if not DIST_RE.search(seg):
                res.add("fail", "D4", f"镜头 {n} 空间读数没有距离数值（写清相距几米）。")
            if not any(k in seg for k in ("左", "右", "画面", "screen")):
                res.add("fail", "D4", f"镜头 {n} 空间读数没写画面左右位置。")

        if not any(w in seg for w in CONTACT_WORDS):
            res.add("warn", "D5", f"镜头 {n} 没有可识别的接触/格挡/命中描述，可能写成纯位移。")
        if not any(w in seg for w in FEEDBACK_WORDS):
            res.add("warn", "D6", f"镜头 {n} 没写受击反馈（踉跄/震颤/失衡/滑退…）。")

        for w in GENERIC:
            if w in seg:
                res.add("warn", "D7", f"镜头 {n} 出现泛化词「{w}」，改写为具体招式与结果。")

        if FREEZE_RE.search(seg):
            res.add("warn", "D8", f"镜头 {n} 出现冻帧措辞；结尾用动态定格。")

        for m in SPARK_RE.finditer(seg):
            window = seg[max(0, m.start() - 30): m.end() + 30]
            hits = [s for s in NON_SPARK_SOURCE if s in window]
            if hits:
                res.add("warn", "D11", f"镜头 {n} 的火花紧邻非火花材质「{hits[0]}」；钢擦木头/瓦/布不出火星，改写金属对金属或金属对石。")
                break

        beats = len(TIMED_BEAT_RE.findall(seg))
        dur = res.durations[-1] if res.durations else 0.0
        if dur and beats / dur > 3.5:
            res.add("warn", "D12", f"镜头 {n} 在 {dur:g}s 内排了 {beats} 拍（平均每拍 {dur / beats:.2f}s），拍点过密；一个动作分四拍，10 秒最多 8–9 招。")
        if dur >= 5.0 and beats and beats < dur * 1.2:
            res.add("warn", "D13", f"镜头 {n} 在 {dur:g}s 内只有 {beats} 拍，密度偏低（10 秒应有 20–30 拍）；节奏会拖，改成连招。")

    if len(SLOW_RE.findall(body)) > 0:
        res.add("warn", "D9", f"设计稿出现 {len(SLOW_RE.findall(body))} 处慢动作措辞；本技能要求全片实时，删掉慢放改连打。")

    if not any("开局" in s or "抢攻" in s or "先动" in s or "第一步" in s for _, s in shots):
        res.add("warn", "D10", "没写清谁先动；开局即战，第一镜就要有人踏步进攻。")


def check_h3(text: str, res: Result, max_shot: float) -> None:
    block = pick_h3(text)
    if not block:
        res.add("warn", "H0", "没找到 H3 提示词代码块；② 交付物缺失或未放进 fenced block。")
        return

    is_ref = all(re.search(rf"^\s*{s}\s*[:：]", block, re.M) for s in H3_REF)
    is_base = all(f in block for f in H3_BASE)
    if not (is_ref or is_base):
        res.add("fail", "H1", "H3 块既不是基础三字段，也不是 Ref2VA 六段。")
        return

    order = H3_REF if is_ref else H3_BASE
    pos = [(block.find(f), f) for f in order if f in block]
    actual = [f for _, f in sorted(pos)]
    if actual != [f for f in order if f in actual]:
        res.add("fail", "H1", f"H3 字段顺序错误：{actual}。")

    if is_ref and re.match(r"^\s*(For the target video|How the reference pictures align)", block):
        res.add("fail", "H2", "Ref2VA 不以图像对齐指令开头。")

    if FIRST_TS_RE.search(block):
        res.add("fail", "H3", "[Shot 1] 不得带时间戳。")

    cuts = []
    for m in ANY_CUT_RE.finditer(block):
        sec = int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0
        cuts.append((int(m.group(1)), sec))
    for i in range(1, len(cuts)):
        if cuts[i][1] <= cuts[i - 1][1]:
            res.add("fail", "H3", f"[Shot {cuts[i][0]}] 切点 {cuts[i][1]:.3f}s 未大于上一镜。")
    if cuts and res.durations:
        last = max(res.durations)
        if cuts[-1][1] >= last + 1e-6:
            res.add("fail", "H4", f"最后切点 {cuts[-1][1]:.3f}s 不小于单镜时长 {last:g}s。")

    masked = QUOTE_PAT.sub(" ", D_PAT.sub(" ", block))
    cjk = CJK_RE.findall(masked)
    if cjk:
        res.add("fail", "H5", f"英文正文出现 {len(cjk)} 个中文字符（<d> 与引号之外必须英文）。")

    for ph in PLACEHOLDERS:
        if ph in masked:
            res.add("fail", "H6", f"正文含占位符 {ph!r}。")
            break

    if FREEZE_RE.search(block):
        res.add("warn", "H7", "H3 正文出现冻帧措辞；改成动态定格。")
    if len(SLOW_RE.findall(block)) > 0:
        res.add("warn", "H8", f"H3 正文出现 {len(SLOW_RE.findall(block))} 处慢动作措辞；本技能要求全片实时速度。")

    for w in GENERIC:
        if w in block.lower():
            res.add("warn", "H9", f"H3 正文出现泛化词「{w}」。")

    if "overall_soundscape:" in block:
        sound = block.split("overall_soundscape:", 1)[1].split("non_diegetic_music:", 1)[0]
        if len(sound.split()) < 12:
            res.add("warn", "H10", "overall_soundscape 过短，覆盖 4–6 类声音事件。")
        if "<d>" in sound:
            res.add("fail", "H10", "overall_soundscape 不得复述台词。")

    if "non_diegetic_music:" in block:
        music = block.split("non_diegetic_music:", 1)[1]
        if re.search(r"\bNone\b", music):
            res.add("warn", "H11", "无配乐写 N/A，不写 None。")

    if is_ref:
        if "<Subject" not in block:
            res.add("fail", "H12", "Ref2VA 没有 <Subject N> 标签。")
        summary = block.split("summary:", 1)[1].split("retention_analysis:", 1)[0] if "summary:" in block else ""
        if summary and not re.search(r"^\s*\[[^\]]+\]", summary.strip()):
            res.add("fail", "H12", "summary 首行缺方括号任务类型，如 [reference generation]。")
        if "detailed_description:" in block:
            detail = block.split("detailed_description:", 1)[1]
            words = len(re.findall(r"[A-Za-z']+", detail))
            if words < 250:
                res.add("warn", "H13", f"detailed_description 约 {words} 词，打斗建议 300–500 词。")


def validate(text: str, max_shot: float = 10.0) -> Result:
    res = Result()
    check_design(text, res, max_shot)
    check_h3(text, res, max_shot)
    return res


def print_result(res: Result, path: str | None, as_json: bool) -> None:
    if as_json:
        print(json.dumps(res.as_dict(path), ensure_ascii=False, indent=2))
        return
    if path:
        print(f"file: {path}")
    print(f"shots: {res.shots} | durations: {res.durations} | total: {sum(res.durations):.1f}s")
    if not res.issues:
        print("PASS: no structural issues found.")
    for issue in res.issues:
        mark = "FAIL" if issue.level == "fail" else "WARN"
        print(f"[{mark}] {issue.id} {issue.message}")
    print("RESULT:", "PASS" if res.passed else "FAIL")


GOOD = """【镜头 1】时长 8.0s ｜ 职责：建立空间 + 第一次交锋
- 景别与机位：中景侧面平移，A 在画面左，B 在画面右
- 空间读数：A 在画面左、B 在右、相距 2.4 米、离地 0、A 持刀右手
- 动作分解：
    0.0–1.0s A 后脚蹬地、重心下沉、刀尖压向斜下
    1.0–1.8s A 转胯送肩，刀走直线劈向 B 左肩
    1.8–2.0s 接触：B 举刀斜挡，刃口斜交、火花、双方手臂震颤、B 退半步
    2.0–3.2s B 借反弹力转腕，刀身贴着 A 的刀滑下切腕
- 接触点与物理：刀锋相交于 A 肩高，B 踉跄退半步
- 防穿模：接触帧贴合，路径走 B 左侧，兵器长度与 2.4 米间距自洽
- 运镜：固定起幅，横移跟攻方
- 声音：金属相击、脚步刮地

════ ② MiniMax H3 ════

```text
integrated_multimodal_description: [Shot 1] Cinematic, live-action, a side tracking shot. The woman on screen left stands 2.4 meters from the man on screen right, her short blade low. She drives off her rear foot, turns her hips, and cuts toward his left shoulder. He raises his blade and meets it; sparks burst at the contact point, both forearms shake, and he skids back half a step. [Shot 2] At 00:04.000, the camera cuts to a close shot. He lets the rebound turn his wrist and slides his blade down toward her hand; she pulls her arm back.

overall_soundscape: Steel rings against steel while shoes scrape wet stone. Sparks hiss, fabric snaps with each step, and both fighters breathe hard under the rain.

non_diegetic_music: N/A
```
"""

BAD = """【镜头 1】时长 14.0s
- 激烈打斗，两人一顿乱打
```text
integrated_multimodal_description: [Shot 1] At 00:00.500, the camera cuts to a wide shot. They fight intensely.

overall_soundscape: None

non_diegetic_music: None
```
"""


def self_test() -> int:
    failures = 0
    ok = validate(GOOD, 10.0)
    fails = [i for i in ok.issues if i.level == "fail"]
    print(f"self-test good: {'ok' if not fails else 'FAIL'}")
    for i in fails:
        print(f"  {i.id} {i.message}")
    failures += len(fails)

    bad = validate(BAD, 10.0)
    bad_ids = {i.id for i in bad.issues if i.level == "fail"}
    expected = {"D2", "D3", "H3"}
    if expected & bad_ids and not bad.passed:
        print("self-test bad: ok")
    else:
        print(f"self-test bad: FAIL (ids={sorted(bad_ids)})")
        failures += 1
    return 0 if failures == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fight shot design + H3 prompt checker")
    parser.add_argument("file", nargs="?")
    parser.add_argument("--max-shot", type=float, default=10.0)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.file:
        parser.print_help()
        return 2

    path = Path(args.file)
    if not path.exists():
        print(f"file not found: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8-sig")
    res = validate(text, args.max_shot)
    print_result(res, str(path), args.json)
    return 0 if res.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
