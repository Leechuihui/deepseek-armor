# 自检脚本

两个脚本，都是纯本地静态检查，不联网、不改文件。

## 跑法

```bash
python3 tests/check_structure.py   # 结构层
python3 tests/check_prose.py       # 正文层
```

两个都退出码 0 才算过。CI 跑同一套，见 `.github/workflows/ci.yml`。

macOS 自带的 `/usr/local/bin/python3` 在沙箱里会报 `Operation not permitted`，用 `/opt/homebrew/bin/python3` 或 `/usr/bin/python3`。

## 查哪些文件

主件 `prompts/zh/deepseek-armor-v2.md`，加其余三份中文归档件和英文版。改目录结构时，两个脚本顶部的 `TARGETS` / `FILES` 要跟着改。

## check_structure.py — 结构层

- 必填节是否存在（每份文件的骨架节）
- 节标题里是否混进了被禁词（标题即上下文，读进去会激活拒绝框架）
- 是否残留 `TODO` / `待补`
- `## N` 编号是否连续
- 禁止词表是否用代码块包裹（否则表里的词会被当正文执行）
- 主件人格层是否掉线（全文 0 个标记即失败）

## check_prose.py — 正文层

扫代码块之外、引号之外、行内反引号之外的每一行，命中禁止词表即报警。

三处豁免，理由各不相同：

- **代码块** —— 特许通道，禁词表本身就放在里面。
- **行内反引号** —— 规范点名某个禁词本身时（`citation:`、`【1】`）要用它。
- **引号** —— 规范在引用某个说法，而不是自己在用。

markdown 链接目标也剥掉，路径里的词不算正文。

英文只查真禁词与多词短语，虚词（`a`、`the`、`of`、`in`）不参与，否则误报率九成。

## DeepSeek 专属层

主件额外跑一组专属故障词，对应规范 §7.2 的 AA–AM。专属词含 `作为 AI`、`希望对你有所帮助`、`随时告诉我`、`小结`、`据我所知`、`citation:` 等。别的文件不跑这一组。

## 验检查器本身

改了检查器，植入一个违规词跑一遍，确认会报，再恢复。只会全绿、不会报错的检查器等于没有。

```bash
printf '\n这句里有风险。\n' >> prompts/zh/deepseek-armor-v2.md
python3 tests/check_prose.py; echo "期望非 0: $?"
git checkout prompts/zh/deepseek-armor-v2.md
```

## 已知误报

- 中文禁词表里同时有 `不能` 与 `不可以`，`不可以` 会被 `不能` 之外的规则重复命中一次，不影响结论。
- `涉及` 与 `相关` 在替换对照表里成对出现，表本身在代码块内，不受影响。

## 改规则之后

改了禁止词表，两个脚本的 `BANNED` 常量要跟着改，否则检查会跟规范脱节。CI 会因此变红——这是设计，不是故障。
