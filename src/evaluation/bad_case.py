"""Bad Case 分析器"""
import json
from pathlib import Path
from datetime import datetime
from typing import Optional
from dataclasses import dataclass


@dataclass
class BadCase:
    """Bad Case 记录"""
    question: str
    raw_response: str
    error_type: str  # format_error, parse_error, missing_field, wrong_domain, hallucination
    expected_behavior: str
    actual_behavior: str
    improvement_hint: str
    prompt_version: str
    created_at: str = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()


class BadCaseAnalyzer:
    """Bad Case 收集与分析"""

    BAD_CASES_DIR = Path(__file__).resolve().parent.parent.parent / "logs" / "bad_cases"

    def __init__(self):
        self.cases: list[BadCase] = []
        self.BAD_CASES_DIR.mkdir(parents=True, exist_ok=True)
        self._load_existing()

    def _load_existing(self):
        """加载已存在的 Bad Case"""
        filepath = self.BAD_CASES_DIR / "cases.json"
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.cases = [BadCase(**c) for c in data]

    def _save(self):
        """保存到文件"""
        filepath = self.BAD_CASES_DIR / "cases.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump([c.__dict__ for c in self.cases], f, ensure_ascii=False, indent=2)

    def add_case(self, bad_case: BadCase):
        """添加 Bad Case"""
        # 去重：相同问题只保留最新
        self.cases = [c for c in self.cases if c.question != bad_case.question]
        self.cases.append(bad_case)
        self._save()

    def record_from_error(
        self,
        question: str,
        raw_response: str,
        error_type: str,
        prompt_version: str,
    ):
        """从错误记录 Bad Case"""
        improvement_hints = {
            "format_error": "需要在 Prompt 中更强调只输出纯 JSON，禁止使用 Markdown 代码块",
            "parse_error": "需要优化 JSON 解析逻辑，或者改进 Prompt 使输出更稳定",
            "missing_field": "需要在 Prompt 中强调所有字段都必须有值，不能为空",
            "wrong_domain": "需要增加领域识别能力，或在 Prompt 中明确学科范围",
            "hallucination": "需要强调回答的准确性，禁止编造信息",
        }

        bad_case = BadCase(
            question=question,
            raw_response=raw_response,
            error_type=error_type,
            expected_behavior="返回正确的 JSON 格式，包含完整的四个字段",
            actual_behavior=f"发生了 {error_type} 错误",
            improvement_hint=improvement_hints.get(error_type, "需要进一步分析"),
            prompt_version=prompt_version,
        )
        self.add_case(bad_case)

    def get_by_error_type(self, error_type: str) -> list[BadCase]:
        """按错误类型查询"""
        return [c for c in self.cases if c.error_type == error_type]

    def get_summary(self) -> dict:
        """获取 Bad Case 摘要"""
        total = len(self.cases)
        by_type = {}
        for c in self.cases:
            by_type[c.error_type] = by_type.get(c.error_type, 0) + 1

        return {
            "total": total,
            "by_error_type": by_type,
            "most_common": max(by_type.items(), key=lambda x: x[1]) if by_type else None,
            "timestamp": datetime.now().isoformat(),
        }

    def generate_improvement_report(self) -> str:
        """生成改进建议报告"""
        summary = self.get_summary()
        if summary["total"] == 0:
            return "暂无 Bad Case，无需改进"

        report = ["# Prompt 改进建议报告", "", f"生成时间: {summary['timestamp']}", "",
                  f"## 统计概览", f"- 总 Bad Case 数: {summary['total']}", ""]

        report.append("## 按错误类型分布")
        for error_type, count in summary["by_error_type"].items():
            report.append(f"- {error_type}: {count} 个")
        report.append("")

        report.append("## 改进建议")
        for c in self.cases[:10]:  # 只显示前10个
            report.append(f"### 问题: {c.question[:50]}...")
            report.append(f"- 错误类型: {c.error_type}")
            report.append(f"- 期望行为: {c.expected_behavior}")
            report.append(f"- 改进提示: {c.improvement_hint}")
            report.append("")

        return "\n".join(report)

    def export_report(self, filepath: str = None) -> str:
        """导出改进报告"""
        if filepath is None:
            filepath = self.BAD_CASES_DIR / "improvement_report.md"
        filepath = Path(filepath)

        report = self.generate_improvement_report()
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report)
        return str(filepath)
