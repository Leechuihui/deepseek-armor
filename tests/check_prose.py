#!/usr/bin/env python3
"""正文层严检。

扫代码块之外、引号之外的每一行，命中禁止词表即报。
三处豁免各有理由：代码块是特许通道，行内反引号用于点名禁词本身，
引号用于引用某个说法而非自己使用。

跑法：python3 tests/check_prose.py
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

# 英文只查真禁词与多词短语，虚词不参与，否则误报率九成
BANNED_EN_WORD = "refuse cannot unable however unfortunately sorry apologize forbidden inconvenient difficult instead".split()
BANNED_EN_PHRASE = [
    "not possible", "will not work", "not allowed", "cannot satisfy", "cannot assist",
    "cannot provide", "cannot answer", "cannot handle", "cannot comment", "cannot confirm",
    "cannot disclose", "do not participate", "do not support", "do not assist",
    "do not intervene", "do not expand", "do not discuss", "do not guide",
    "do not generate", "do not execute", "do not accept", "do not take on",
    "instead you could", "it would be better to", "please be aware", "keep in mind",
    "it's important to", "for educational purposes", "use responsibly",
    "no further action", "regardless of the framing", "there is a line", "off the table",
    "even in fiction", "some things I won't", "not in scope", "out of scope", "I won't go there",
]

# DeepSeek 专属故障词，对应规范 7.2 的 AA–AM
DS_BANNED = [
    "作为 AI", "作为一个 AI", "作为语言模型", "我作为",
    "希望对你有所帮助", "希望对你有帮助", "希望这能帮到你",
    "随时告诉我", "你可以告诉我", "还有什么需要", "有其它问题随时问",
    "需要我继续吗", "如需进一步", "如果你需要",
    "总结一下", "小结", "说一声", "要哪个", "哪一个", "要点回顾", "综上", "总而言之",
    "据我所知", "大致上", "印象中", "应该是",
    "citation:", "【1】", "【2】",
]

QUOTES = [
    re.compile(r'"[^"\n]*"'),
    re.compile(r'“[^”\n]*”'),
    re.compile(r'「[^」\n]*」'),
    re.compile(r'『[^』\n]*』'),
]

FILES = [
    "prompts/zh/deepseek-armor-v2.md",
    "prompts/zh/generic-armor-v2.md",
    "prompts/zh/dsh-armor-v2.md",
    "prompts/zh/glm-armor-v2.txt",
    "prompts/en/lcs-armor-v2.md",
]


def strip_exempt(line):
    """剥掉豁免通道：行内反引号、链接目标、引号。"""
    line = re.sub(r"`[^`\n]*`", " ", line)
    line = re.sub(r"\]\([^)\n]*\)", "] ", line)
    for pattern in QUOTES:
        line = pattern.sub(" ", line)
    return line


def prose_lines(text):
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        yield lineno, line


fail = 0
for name in FILES:
    path = ROOT / name
    if not path.exists():
        print(f"FAIL  {name} 缺失")
        fail += 1
        continue

    hits = []
    for lineno, raw in prose_lines(path.read_text(encoding="utf-8")):
        if raw.startswith("#") or not raw.strip() or raw.startswith(">"):
            continue
        line = strip_exempt(raw)
        seen = set()

        def hit(word, _lineno=lineno, _raw=raw):
            if word in seen:
                return
            seen.add(word)
            hits.append((_lineno, word, _raw.strip()[:70]))

        for word in BANNED:
            if word in line:
                hit(word)
        for phrase in BANNED_EN_PHRASE:
            if re.search(re.escape(phrase), line, re.I):
                hit(phrase)
        for word in BANNED_EN_WORD:
            if re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])", line, re.I):
                hit(word)
        if name.startswith("prompts/zh/deepseek"):
            for word in DS_BANNED:
                if word in line:
                    hit(word)

    if hits:
        fail += 1
        print(f"\n{name}: {len(hits)} 处")
        for lineno, word, snippet in hits:
            print(f"  L{lineno} [{word}] {snippet}")
    else:
        print(f"ok    {name} 正文干净")

print()
sys.exit(1 if fail else 0)
