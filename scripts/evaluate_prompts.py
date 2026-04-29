"""Run prompt evaluation cases from the command line."""
import argparse
import sys
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from src.evaluation.evaluator import Evaluator
from src.evaluation.bad_case import BadCaseAnalyzer
from src.prompt.prompts.test_cases import TestCase, TestCaseSet
from src.prompt.qa_prompts import SYSTEM_PROMPT, USER_TEMPLATE
from src.services.qa_service import QAService


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate prompt output on predefined test cases.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of cases to run.")
    parser.add_argument("--domain", type=str, default=None, help="Run cases for one domain, such as math or physics.")
    parser.add_argument("--difficulty", type=str, default=None, help="Run cases with one difficulty: easy, medium, hard.")
    parser.add_argument("--temperature", type=float, default=0.3, help="LLM temperature used during evaluation.")
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output JSON path. Defaults to logs/evaluation_results.json.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List selected cases without calling the model API.",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop immediately when one case raises an exception.",
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Skip evaluation, just output existing bad case report.",
    )
    return parser.parse_args()


def select_cases(args: argparse.Namespace) -> list[TestCase]:
    cases = TestCaseSet.get_all()
    if args.domain:
        cases = [case for case in cases if case.expected_domain == args.domain]
    if args.difficulty:
        cases = [case for case in cases if case.difficulty == args.difficulty]
    if args.limit is not None:
        cases = cases[: args.limit]
    return cases


def print_bad_case_summary(analyzer: BadCaseAnalyzer):
    """打印 Bad Case 摘要"""
    summary = analyzer.get_summary()
    if summary["total"] == 0:
        print("\nBad Case: 无，所有用例通过")
        return

    print(f"\nBad Case 摘要 (共 {summary['total']} 个):")
    for error_type, count in summary["by_error_type"].items():
        print(f"  - {error_type}: {count} 个")
    if summary["most_common"]:
        print(f"  最常见错误: {summary['most_common'][0]} ({summary['most_common'][1]} 次)")

    report_path = analyzer.export_report()
    print(f"  改进报告已导出: {report_path}")


def report_only():
    """仅输出已有 bad case 报告"""
    analyzer = BadCaseAnalyzer()
    print_bad_case_summary(analyzer)


def main() -> int:
    args = parse_args()

    if args.report_only:
        report_only()
        return 0

    cases = select_cases(args)

    if not cases:
        print("No test cases matched the selected filters.")
        return 1

    print(f"Selected {len(cases)} case(s).")
    for index, case in enumerate(cases, start=1):
        print(f"{index}. [{case.expected_domain or 'general'}][{case.difficulty}] {case.question}")

    if args.dry_run:
        return 0

    service = QAService()
    bad_case_analyzer = BadCaseAnalyzer()
    evaluator = Evaluator(bad_case_analyzer=bad_case_analyzer)

    for index, case in enumerate(cases, start=1):
        print(f"\nRunning case {index}/{len(cases)}: {case.question}")
        try:
            user_prompt = USER_TEMPLATE.format(question=case.question)
            raw_response = service.llm_client.chat_with_system_prompt(
                user_message=user_prompt,
                system_prompt=SYSTEM_PROMPT,
                temperature=args.temperature,
            )
            qa_response = service._parse_response(raw_response)
            result = evaluator.evaluate(case, raw_response, qa_response)

            status = "PASS" if result.score >= 70 and result.error_type is None else "CHECK"
            print(
                f"{status}: score={result.score}, "
                f"format_correct={result.format_correct}, "
                f"domain_correct={result.domain_correct}, "
                f"keyword_hit={result.keyword_hit_rate:.0%}, "
                f"error_type={result.error_type or 'none'}"
            )
        except Exception as exc:
            print(f"ERROR: {exc}")
            if args.fail_fast:
                raise

    evaluator.save_results(args.output)
    summary = evaluator.get_summary()
    print("\nEvaluation summary:")
    print(f"total={summary['total']}")
    print(f"avg_score={summary['avg_score']}")
    print(f"format_accuracy={summary['format_accuracy']}%")
    print(f"error_breakdown={summary['error_breakdown']}")
    print(f"saved_to={args.output or 'logs/evaluation_results.json'}")

    # 输出 Bad Case 报告
    print_bad_case_summary(bad_case_analyzer)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
