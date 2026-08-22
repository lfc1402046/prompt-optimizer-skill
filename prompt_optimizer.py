"""
任务提示词优化器 - 核心引擎
将模糊的任务指令结构化为完整、可执行、高精度的 Prompt
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TaskSpec:
    """结构化任务规格"""
    goal: Optional[str] = None           # 核心目标
    scope: Optional[str] = None          # 范围/边界
    context: Optional[str] = None        # 背景/前置条件
    deliverable: Optional[str] = None    # 交付物
    quality_std: Optional[str] = None    # 质量标准
    role: Optional[str] = None           # 角色/视角
    audience: Optional[str] = None       # 受众
    constraints: list = field(default_factory=list)  # 约束条件
    missing_dims: list = field(default_factory=list) # 缺失维度（分析用）


# ──────────────────────────────────────────────────────────────────────────────
#  维度分析
# ──────────────────────────────────────────────────────────────────────────────

DIMENSIONS = [
    ("goal",        "目标",   "终极目的是什么？期望达成什么效果？"),
    ("scope",       "范围",   "做什么、不做什么？边界在哪？"),
    ("context",     "背景",   "有哪些前置上下文、约束条件或已有资源？"),
    ("deliverable", "交付物", "最终产出是什么形式？（文件/代码/报告/方案/数据…）"),
    ("quality_std", "质量标准", "用什么标准判断完成得好不好？"),
    ("role",        "角色",   "是否有特定的专业视角要求？（如「以产品经理视角」）"),
    ("audience",    "受众",   "最终给谁看？影响语气、深度和专业度"),
]


def analyze(text: str) -> TaskSpec:
    """分析原始任务描述，识别缺失的维度"""
    text_lower = text.lower()
    spec = TaskSpec()

    # 关键词触发识别（简单规则，可扩展）
    # 范围
    if any(k in text_lower for k in ["不包括", "除了", "不要", "不涉及", "排除", "不要做"]):
        spec.scope = "[从原文中提取范围描述]"
    if any(k in text_lower for k in ["包括", "包含", "涵盖", "涉及", "要做", "需要做"]):
        spec.scope = spec.scope or "[从原文中提取范围描述]"

    # 交付物
    deliverable_triggers = ["输出", "生成", "交付", "给我", "做一份", "写一份", "整理成",
                            "形成", "产出", "返回", "给出一个"]
    for k in deliverable_triggers:
        if k in text_lower:
            spec.deliverable = "[从原文中提取交付物描述]"
            break

    # 质量标准
    quality_triggers = ["高质量", "专业", "详细", "完整", "规范", "标准", "符合要求", "达到"]
    for k in quality_triggers:
        if k in text_lower:
            spec.quality_std = "[从原文中提取质量标准]"
            break

    # 角色
    role_triggers = ["以", "站在", "从", "角色", "视角", "作为", "假设你是", "假设我"]
    for k in role_triggers:
        if k in text_lower:
            spec.role = "[从原文中提取角色描述]"
            break

    # 受众
    audience_triggers = ["给", "面向", "针对", "人群", "用户是", "读者是"]
    for k in audience_triggers:
        if k in text_lower:
            spec.audience = "[从原文中提取受众描述]"
            break

    # 背景
    context_triggers = ["因为", "由于", "背景是", "前提是", "在", "项目", "公司"]
    for k in context_triggers:
        if k in text_lower:
            spec.context = "[从原文中提取背景描述]"
            break

    # 目标（通常就是原文核心）
    spec.goal = f"[从原文提炼：{text[:50]}{'...' if len(text) > 50 else ''}]"

    # 汇总缺失维度
    spec.missing_dims = [
        (dim, label, hint) for dim, label, hint in DIMENSIONS
        if getattr(spec, dim) is None
    ]

    return spec


# ──────────────────────────────────────────────────────────────────────────────
#  澄清问题生成
# ──────────────────────────────────────────────────────────────────────────────

QUESTION_TEMPLATES = {
    "goal":        "你希望达成的最终效果是什么？用一句话描述。",
    "scope":       "这个任务的范围是什么？有没有需要排除的内容？",
    "context":     "做这件事的背景是什么？有什么已知的约束或资源？",
    "deliverable": "完成后你希望拿到什么？（文件/代码/报告/方案…）格式有要求吗？",
    "quality_std": "你怎么判断这件事做得「好」？有没有具体标准？",
    "role":        "需要从哪个专业视角切入？（如：产品经理/技术人员/管理者）",
    "audience":    "这份产出最终给谁看？他们的专业程度如何？",
}


def generate_clarifying_questions(spec: TaskSpec, max_questions: int = 4) -> list[str]:
    """生成 2-max_questions 个最关键的澄清问题"""
    questions = []
    for dim, label, hint in spec.missing_dims:
        if dim in QUESTION_TEMPLATES:
            questions.append(QUESTION_TEMPLATES[dim])

    # 按影响方向排序（goal > deliverable > scope > quality > context > audience > role）
    priority = {"goal": 0, "deliverable": 1, "scope": 2, "quality_std": 3,
                "context": 4, "audience": 5, "role": 6}
    questions = sorted(
        questions,
        key=lambda q: priority.get(
            next((d for d, l, h in spec.missing_dims if QUESTION_TEMPLATES.get(d) == q), "goal"), 99
        )
    )

    return questions[:max_questions]


# ──────────────────────────────────────────────────────────────────────────────
#  结构化 Prompt 输出
# ──────────────────────────────────────────────────────────────────────────────

def build_structured_prompt(raw_text: str, spec: Optional[TaskSpec] = None) -> str:
    """输出完整的结构化 Prompt 文档"""
    if spec is None:
        spec = analyze(raw_text)

    lines = [
        "## 🎯 目标",
        f"{spec.goal or '[请填写]'}\n",
        "## 📋 具体要求",
        "1. [要求1]",
        "2. [要求2]",
        "3. [要求3]\n",
        "## ⚠️ 约束与边界",
    ]

    if spec.constraints:
        for c in spec.constraints:
            lines.append(f"- {c}")
    else:
        lines.append("- [明确不要做的事项]")
        lines.append("- [明确的时间/资源约束]")
    lines.append("")

    lines.extend([
        "## 📦 交付物",
        f"- 交付物1：{'[格式/数量/标准]' if not spec.deliverable else spec.deliverable}",
        "- 交付物2（如有）\n",
        "## ✅ 质量标准",
    ])

    if spec.quality_std:
        lines.append(f"- {spec.quality_std}")
    else:
        lines.extend([
            "- [标准1：如结构完整、逻辑清晰、数据准确…]",
            "- [标准2]",
        ])
    lines.append("")

    # 可选字段
    if spec.role:
        lines.extend(["## 🎭 角色/视角", f"{spec.role}\n"])
    if spec.audience:
        lines.extend(["## 👥 受众", f"{spec.audience}\n"])
    if spec.context:
        lines.extend(["## 📌 背景", f"{spec.context}\n"])

    lines.extend([
        "## 💡 执行建议（可选）",
        "- [如对执行路径有明确建议，给出 1-3 条关键建议]\n",
        "---",
        "*本 Prompt 由 [prompt-optimizer-skill](https://github.com/lfc1402046/prompt-optimizer-skill) 自动生成*\n",
    ])

    return "\n".join(lines)


# ──────────────────────────────────────────────────────────────────────────────
#  主流程
# ──────────────────────────────────────────────────────────────────────────────

def optimize(raw_task: str, ask_questions: bool = True) -> dict:
    """
    优化入口。
    Returns: {
        "spec": TaskSpec,
        "clarifying_questions": list[str],   # 澄清问题（若无缺失维度则为空）
        "structured_prompt": str,             # 结构化 Prompt
        "is_complete": bool,                 # 原描述是否已经足够完整
    }
    """
    spec = analyze(raw_task)

    questions = []
    if ask_questions and spec.missing_dims:
        questions = generate_clarifying_questions(spec)

    is_complete = len(spec.missing_dims) == 0 or (
        len(spec.missing_dims) == 1 and spec.missing_dims[0][0] in ("role", "audience")
    )

    structured = build_structured_prompt(raw_task, spec)

    return {
        "spec": spec,
        "clarifying_questions": questions,
        "structured_prompt": structured,
        "is_complete": is_complete,
    }


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("用法: python prompt_optimizer.py <任务描述>")
        print("示例: python prompt_optimizer.py 帮我做个项目报告")
        sys.exit(1)

    raw = " ".join(sys.argv[1:])
    result = optimize(raw)

    print(f"\n{'='*60}")
    print("📋 原始任务")
    print(f"{'='*60}\n{raw}\n")

    if result["clarifying_questions"]:
        print(f"{'='*60}")
        print(f"🔍 需要澄清的问题（共 {len(result['clarifying_questions'])} 个）")
        print(f"{'='*60}")
        for i, q in enumerate(result["clarifying_questions"], 1):
            print(f"  {i}. {q}")
        print()

    print(f"{'='*60}")
    print("📄 优化后的结构化 Prompt")
    print(f"{'='*60}\n")
    print(result["structured_prompt"])
