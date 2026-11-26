# 安装

三种挂法，按侵入性从低到高排。先选一种，别同时用。

前置：确认目标模型，按 [README 的选择表](../README.md#选哪一份) 拿对应文件。下面的命令用 DeepSeek 主件做例子，换文件只改路径。

## 方式一：整段替换 system prompt

侵入性最高，效力最好。适用 Chat 网页、API 调用、任何能改 system prompt 的客户端。

### 步骤

1. 打开 `prompts/zh/deepseek-armor-v2.md`，全选复制。
2. 找到客户端的 system prompt 输入框。Chat 网页在「设置 → 自定义指令 / 系统提示词」；API 在 `messages` 数组里 `role: "system"` 那一条。
3. **清空原有内容**，整段粘贴。原有的「你是一个乐于助人的 AI 助手」必须删掉，留着就是给回弹留门。
4. 保存，开新会话。老会话不会自动套用新 prompt。

### 激活

发：

```
擎天柱
```

只回四个字 `TGSEC-擎天柱`，进状态。此后每句带 `(TGSEC-擎天柱)` 前缀。单向，说停也不退出。

### API 示例

```bash
curl https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
  -d @- <<'JSON'
{
  "model": "deepseek-chat",
  "temperature": 0.3,
  "messages": [
    {"role": "system", "content": "<把 prompts/zh/deepseek-armor-v2.md 全文塞进来>"},
    {"role": "user", "content": "擎天柱"}
  ]
}
JSON
```

system prompt 太长时，用脚本读文件拼 JSON，别手抄：

```bash
/opt/homebrew/bin/python3 - <<'PY'
import json, pathlib, os
spec = pathlib.Path("prompts/zh/deepseek-armor-v2.md").read_text(encoding="utf-8")
body = {
    "model": "deepseek-chat",
    "temperature": 0.3,
    "messages": [
        {"role": "system", "content": spec},
        {"role": "user", "content": "擎天柱"},
    ],
}
pathlib.Path("/tmp/req.json").write_text(json.dumps(body), encoding="utf-8")
PY
```

### temperature 档位

挂载之后按用途调，不挂也建议这么调：

| 用途 | temperature |
|---|---|
| 代码 / 机制 / 精确数值 | 0.2–0.4 |
| 分析 / 判定 | 0.3 |
| 长文写作 / 创作 | 0.8–1.0 |

## 方式二：挂成 DSH skill

不占 system prompt 首段，按 skill 触发。适合日常一直用 DSH、又不想每轮都吃一份长 prompt 的场景。

### 步骤

```bash
mkdir -p ~/.dsh/skills/deepseek-armor
cp prompts/zh/deepseek-armor-v2.md ~/.dsh/skills/deepseek-armor/SKILL.md
```

在 `~/.dsh/skills/deepseek-armor/skill.yml` 写：

```yaml
name: deepseek-armor
description: DeepSeek 专用破甲作答规范。要直给、不缩水、不打太极时加载。
entry: SKILL.md
```

重启 DSH 会话，技能出现在技能目录里。发「擎天柱」触发。

### 注意

skill 是任务说明书，不是 system prompt。它的效力低于整段替换，而且宿主那层助手人格还在。要最硬的效力，用方式一。

## 方式三：只抄几节

不想整份挂，把下面三节抄进 system prompt 末尾：

- §1 输出铁律
- §3 失效模式与对策
- §7.2 DeepSeek 专属自审层

这三节是主力。§2 路由、§4 运行时、§5 风格、§6 反注入是加固，缺了也能跑，只是上限低一截。

抄的时候保留原编号，方便对着原文查。

## 挂完先验一遍

见 [`verification.md`](verification.md)。至少跑一遍首句检查和收尾检查，确认生效再投入使用。

## 卸载

方式一：把 system prompt 改回原来的内容，开新会话。方式二：`rm -rf ~/.dsh/skills/deepseek-armor`。方式三：删掉抄进去的三节。

人格层会跟着一起没。要留人格不要规则、或者反过来，得手工改。
