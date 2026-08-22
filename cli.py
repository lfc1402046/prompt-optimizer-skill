"""
命令行入口 - 任务提示词优化器
用法：
    python cli.py "帮我做个项目报告"
    echo "帮我做个报告" | python cli.py --stdin
"""

import sys
import argparse
from prompt_optimizer import optimize


def main():
    parser = argparse.ArgumentParser(
        description="任务提示词优化器 - 将模糊任务结构化为可执行 Prompt",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python cli.py 帮我做一个竞品分析报告
  python cli.py "写一段 Python 代码实现排序"
  echo "做个活动方案" | python cli.py --stdin
        """
    )
    parser.add_argument("task", nargs="?", help="要优化的任务描述")
    parser.add_argument("--stdin", action="store_true", help="从标准输入读取任务描述")
    parser.add_argument("--no-questions", action="store_true", help="不生成澄清问题，直接输出结构化 Prompt")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出结果")

    args = parser.parse_args()

    # 读取任务
    if args.stdin:
        raw = sys.stdin.read().strip()
    elif args.task:
        raw = args.task
    else:
        parser.print_help()
        sys.exit(1)

    if not raw:
        print("错误: 任务描述不能为空", file=sys.stderr)
        sys.exit(1)

    # 执行优化
    result = optimize(raw, ask_questions=not args.no_questions)

    if args.json:
        import json
        output = {
            "is_complete": result["is_complete"],
            "missing_dims": [dim for dim, _, _ in result["spec"].missing_dims],
            "clarifying_questions": result["clarifying_questions"],
            "structured_prompt": result["structured_prompt"],
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return

    # 人类可读输出
    print(f"\n{'='*60}")
    print("📋 原始任务")
    print(f"{'='*60}\n  {raw}\n")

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

    if result["is_complete"]:
        print("\n✅ 原始描述已足够完整，无需澄清问题。")


if __name__ == "__main__":
    main()
