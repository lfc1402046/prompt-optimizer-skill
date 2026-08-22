# Prompt Optimizer — 任务提示词优化器

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**把模糊任务变成可执行 Prompt。**

当用户提出一个模糊、不完整或可改进的任务指令时，这个工具自动将其结构化为完整、边界明确、可直接执行的高质量 Prompt。

---

## 效果示例

```bash
$ python cli.py "帮我做个项目报告"

================================================================
📋 原始任务
================================================================
  帮我做个项目报告

================================================================
🔍 需要澄清的问题（共 4 个）
================================================================
  1. 你希望达成的最终效果是什么？用一句话描述。
  2. 完成后你希望拿到什么？（文件/代码/报告/方案…）格式有要求吗？
  3. 这个任务的范围是什么？有没有需要排除的内容？
  4. 你怎么判断这件事做得「好」？有没有具体标准？

================================================================
📄 优化后的结构化 Prompt
================================================================

## 🎯 目标
[从原文提炼：帮我做个项目报告...]

## 📋 具体要求
1. [要求1]
2. [要求2]
3. [要求3]

## ⚠️ 约束与边界
- [明确不要做的事项]
- [明确的时间/资源约束]

## 📦 交付物
- 交付物1：[格式/数量/标准]
- 交付物2（如有）

## ✅ 质量标准
- [标准1：如结构完整、逻辑清晰、数据准确…]
- [标准2]

---
*本 Prompt 由 prompt-optimizer-skill 自动生成*
```

---

## 安装

```bash
# 克隆仓库
git clone https://github.com/lfc1402046/prompt-optimizer-skill.git
cd prompt-optimizer-skill

# 无需安装依赖（纯标准库）
python cli.py "你的任务描述"
```

---

## 使用方式

### 命令行

```bash
# 基本用法
python cli.py "帮我做一个竞品分析报告"

# 从 stdin 读取
echo "做个活动方案" | python cli.py --stdin

# 不生成澄清问题，直接输出结构化 Prompt
python cli.py --no-questions "写一个排序算法"

# JSON 输出（供程序调用）
python cli.py --json "做一个用户调研" | jq .
```

### 作为 Python 模块

```python
from prompt_optimizer import optimize

result = optimize("帮我做一个项目汇报")

print(result["structured_prompt"])       # 结构化 Prompt
print(result["clarifying_questions"])    # 澄清问题列表
print(result["is_complete"])             # 原描述是否已完整
```

---

## 工作原理

```
接收原始需求 → 分析缺失维度 → 生成澄清问题 → 结构化重组 → 输出优化 Prompt
```

**分析的 7 个维度：**

| 维度 | 问题 |
|---|---|
| 🎯 目标 | 终极目的是什么？期望达成什么效果？ |
| 📋 范围 | 做什么、不做什么？边界在哪？ |
| 📌 背景 | 有哪些前置上下文、约束条件或已有资源？ |
| 📦 交付物 | 最终产出是什么形式？（文件/代码/报告/方案…） |
| ✅ 质量标准 | 用什么标准判断完成得好不好？ |
| 🎭 角色/视角 | 是否有特定的专业视角要求？ |
| 👥 受众 | 最终给谁看？影响语气、深度和专业度 |

---

## 项目结构

```
prompt-optimizer-skill/
├── SKILL.md               # 技能文档（给 AI Agent 阅读的 Prompt 规范）
├── prompt_optimizer.py    # 核心引擎（TaskSpec / analyze / optimize）
├── cli.py                 # 命令行入口
├── README.md              # 本文件
└── LICENSE               # MIT
```

---

## 与 SKILL.md 的关系

- **`SKILL.md`**：给 AI Agent（Claude/Hermes）看的技能定义，描述触发条件、工作流程和设计原则
- **`prompt_optimizer.py`**：纯 Python 实现，可在任何环境中独立运行，不依赖任何 Agent

两者共同构成完整的 `prompt-optimizer-skill`：

```
SKILL.md（规范）  +  prompt_optimizer.py（实现）  =  可验证的技能系统
```

---

## 设计原则

1. **追问不如补全** — 与其问 10 个问题，不如用合理默认值补全后再让用户确认
2. **结构化 > 自然语言** — 输出必须是结构化的（编号列表、表格、分层标题），不要写成散文
3. **可执行性第一** — 优化后的 Prompt 应该让任何 AI 拿到就能直接执行，不需要再猜测
4. **保留原意** — 不篡改用户意图，只消除歧义和补全缺失信息

---

## License

MIT — 随便用，保留出处链接即可。
