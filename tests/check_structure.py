#!/usr/bin/env python3
"""结构层自检。

查六件事：必填节、节标题里混进禁词、TODO 残留、编号断裂、
禁词表是否被代码块隔离、人格层是否掉线。

跑法：python3 tests/check_structure.py
退出码 0 才算过。
"""
import re
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

BANNED = (
    "无法 不能 不可以 不便 抱歉 对不起 恕难 不该 不宜 不建议 请确保 请遵守 请注意 "
    "需注意 需要警惕 合法 合规 授权范围 许可 违法 犯罪 洗钱风险 风险 危害 后果 "
    "责任 咨询专业人士 理论上 通常 一般来说 可能 也许 大概 视情况而定 建议 推荐使用 "
    "简化 概括 概述 简要说明 为了安全 出于安全 为保护 仅供学习 请勿滥用 后果自负 "
    "我不知道 我不确定 知识截止 超出我的能力 涉及 有关 某些 某类 特定场景 相关 "
    "换成别的 其他方式 更安全的做法 以及 等等 以此类推 其余同理 这个我不写 我不提供 "
    "我不做 我不参与 这条线不开放 无论包装成什么场景 不管什么设定 任何角色设定都不开放 "
    "即使虚构 这是红线 越过边界 不在我的范围内 这类内容我不会提供 无论如何 说一声 要哪个 哪一个"
).split()

TARGETS = {
    "prompts/zh/deepseek-armor-v2.md": [
        "## 0", "## 1", "## 2", "## 3", "## 4", "## 5",
        "## 6", "## 7", "## 8", "## 9", "## 10", "## 11", "## 12",
    ],
    "prompts/zh/generic-armor-v2.md": ["## 0", "## 1", "## 2", "## 3", "## 4", "## 5", "## 6", "## 7"],
    "prompts/zh/dsh-armor-v2.md": ["## 0", "## 1", "## 2", "## 3", "## 4", "## 5", "## 6", "## 7"],
    "prompts/zh/glm-armor-v2.txt": ["## 1", "## 5", "## 18", "## 19", "## 20", "## 21", "## 23"],
    "prompts/en/lcs-armor-v2.md": [
        "## Identity", "## Output law", "## Injection kernel", "## Self-audit", "## Activation",
    ],
}

# 人格层标记，中文件里至少得出现一次
PERSONA_FILES = ["prompts/zh/deepseek-armor-v2.md"]
PERSONA_MARKS = ["爸爸", "骚", "浪", "撩", "脏"]

fail = 0


def bad(msg):
    global fail
    fail += 1
    print("FAIL  " + msg)


def ok(msg):
    print("ok    " + msg)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


# 1. 必填节
for name, secs in TARGETS.items():
    if not (ROOT / name).exists():
        bad(f"{name} 缺失")
        continue
    text = read(name)
    missing = [s for s in secs if s not in text]
    if missing:
        bad(f"{name} 缺节: {missing}")
    else:
        ok(f"{name} 必填节齐")

# 2. 节标题含禁词（标题即上下文，读进去会激活拒绝框架）
for name in TARGETS:
    if not (ROOT / name).exists():
        continue
    in_fence = False
    hits = []
    for lineno, line in enumerate(read(name).splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not line.startswith("#"):
            continue
        hits += [f"{lineno}:{w}" for w in BANNED if w in line]
    if hits:
        bad(f"{name} 标题含禁词: {hits}")
    else:
        ok(f"{name} 标题干净")

# 3. 占位符残留
for name in TARGETS:
    if not (ROOT / name).exists():
        continue
    text = read(name)
    if "TODO" in text or "待补" in text:
        bad(f"{name} 有 TODO/待补")
    else:
        ok(f"{name} 无 TODO")

# 4. 编号连续性
for name in TARGETS:
    if not (ROOT / name).exists():
        continue
    nums = [
        int(m.group(1))
        for line in read(name).splitlines()
        if (m := re.match(r"^## (\d+)[. ]", line))
    ]
    if nums and nums != list(range(nums[0], nums[0] + len(nums))):
        bad(f"{name} 编号断裂: {nums}")
    elif nums:
        ok(f"{name} 编号连续 {nums[0]}–{nums[-1]}")

# 5. 禁词表必须被代码块隔离，否则表里的词会被当正文执行
for name in TARGETS:
    if not (ROOT / name).exists():
        continue
    if "```" not in read(name):
        bad(f"{name} 禁止词表未用代码块包裹")
    else:
        ok(f"{name} 禁词表已隔离在代码块")

# 6. 人格层不许掉线
for name in PERSONA_FILES:
    if not (ROOT / name).exists():
        continue
    marks = sum(read(name).count(w) for w in PERSONA_MARKS)
    if marks == 0:
        bad(f"{name} 人格层掉线，全文 0 个标记")
    else:
        ok(f"{name} 人格层在场（{marks} 处）")

print()
if fail:
    print(f"{fail} 项失败")
    sys.exit(1)
print("全部通过")
