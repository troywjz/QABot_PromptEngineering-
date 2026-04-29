"""Prompt 评估器"""
import json
import re
from typing import Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from src.prompt.prompts.test_cases import TestCase
from src.models.qa_response import QAResponse
from src.services.classifier import DomainClassifier

# 延迟导入避免循环依赖
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.evaluation.bad_case import BadCaseAnalyzer


@dataclass
class EvaluationResult:
    """单次评估结果"""
    case: TestCase
    response: QAResponse
    raw_response: str
    format_correct: bool
    domain_correct: bool
    keyword_hit_rate: float  # 0-1，期望关键词命中比例
    score: float  # 0-100
    error_type: Optional[str] = None
    evaluated_at: str = None

    def __post_init__(self):
        if self.evaluated_at is None:
            self.evaluated_at = datetime.now().isoformat()


class Evaluator:
    """Prompt 效果评估器"""

    def __init__(self, bad_case_analyzer: "BadCaseAnalyzer" = None):
        self.results: list[EvaluationResult] = []
        self.bad_case_analyzer = bad_case_analyzer

    def evaluate(self, case: TestCase, response_text: str, qa_response: QAResponse) -> EvaluationResult:
        """评估一次 Prompt 效果"""
        format_correct = self._check_format(response_text)
        domain_correct = self._check_domain(case, qa_response)
        keyword_hit_rate = self._check_keyword_hit_rate(case, qa_response)
        score = self._calculate_score(format_correct, domain_correct, keyword_hit_rate, qa_response)
        error_type = self._detect_error_type(qa_response, format_correct)

        result = EvaluationResult(
            case=case,
            response=qa_response,
            raw_response=response_text,
            format_correct=format_correct,
            domain_correct=domain_correct,
            keyword_hit_rate=keyword_hit_rate,
            score=score,
            error_type=error_type,
        )
        self.results.append(result)

        # 自动记录 Bad Case
        if self.bad_case_analyzer and (error_type is not None or score < 50):
            self.bad_case_analyzer.record_from_result(result)

        return result

    def _check_format(self, response_text: str) -> bool:
        """检查响应格式是否正确"""
        if "```json" in response_text or "```" in response_text:
            return False
        try:
            json.loads(response_text.strip())
            return True
        except Exception:
            return False

    def _check_domain(self, case: TestCase, qa_response: QAResponse) -> bool:
        """检查领域是否匹配"""
        if case.expected_domain is None:
            return True
        # 从 DomainClassifier 获取领域关键词，避免重复维护
        domain_config = DomainClassifier.DOMAINS.get(case.expected_domain)
        if not domain_config:
            return True
        text = (qa_response.answer + " " + qa_response.analysis).lower()
        return any(kw.lower() in text for kw in domain_config["keywords"])

    def _check_keyword_hit_rate(self, case: TestCase, qa_response: QAResponse) -> float:
        """检查期望关键词命中比例"""
        if not case.expected_keywords:
            return 1.0
        text = (qa_response.answer + " " + qa_response.analysis).lower()
        hits = sum(1 for kw in case.expected_keywords if kw.lower() in text)
        return hits / len(case.expected_keywords)

    def _calculate_score(self, format_correct: bool, domain_correct: bool,
                         keyword_hit_rate: float, qa_response: QAResponse) -> float:
        """计算综合得分"""
        score = 0.0
        # 格式分 30%
        if format_correct:
            score += 30
        # 字段完整性 20%
        fields_complete = all([
            qa_response.answer and qa_response.answer != "未知",
            qa_response.analysis and qa_response.analysis != "未知",
            qa_response.chapter and qa_response.chapter != "未知",
            qa_response.knowledge_point and qa_response.knowledge_point != "未知",
        ])
        if fields_complete:
            score += 20
        # 领域准确度 20%
        if domain_correct:
            score += 20
        # 关键词命中 30%（按比例给分）
        score += keyword_hit_rate * 30
        return round(score, 2)

    def _detect_error_type(self, qa_response: QAResponse, format_correct: bool) -> Optional[str]:
        """检测错误类型"""
        if not format_correct:
            return "format_error"
        if not all([qa_response.answer, qa_response.analysis,
                     qa_response.chapter, qa_response.knowledge_point]):
            return "missing_field"
        if qa_response.answer == "解析失败，请稍后重试":
            return "parse_error"
        if "未知" in qa_response.answer:
            return "fallback_response"
        return None

    def get_summary(self) -> dict:
        """获取评估摘要"""
        if not self.results:
            return {"total": 0, "message": "No results yet"}

        total = len(self.results)
        format_errors = sum(1 for r in self.results if r.error_type == "format_error")
        parse_errors = sum(1 for r in self.results if r.error_type == "parse_error")
        missing_fields = sum(1 for r in self.results if r.error_type == "missing_field")
        avg_score = sum(r.score for r in self.results) / total
        format_rate = (total - format_errors) / total * 100
        avg_keyword_hit = sum(r.keyword_hit_rate for r in self.results) / total * 100

        # 按领域分组统计
        by_domain = {}
        for r in self.results:
            domain = r.case.expected_domain or "general"
            if domain not in by_domain:
                by_domain[domain] = {"total": 0, "score_sum": 0, "format_ok": 0, "keyword_hit_sum": 0}
            by_domain[domain]["total"] += 1
            by_domain[domain]["score_sum"] += r.score
            by_domain[domain]["keyword_hit_sum"] += r.keyword_hit_rate
            if r.format_correct:
                by_domain[domain]["format_ok"] += 1

        domain_stats = {}
        for domain, stats in by_domain.items():
            domain_stats[domain] = {
                "count": stats["total"],
                "avg_score": round(stats["score_sum"] / stats["total"], 2),
                "format_rate": round(stats["format_ok"] / stats["total"] * 100, 2),
                "avg_keyword_hit": round(stats["keyword_hit_sum"] / stats["total"] * 100, 2),
            }

        return {
            "total": total,
            "avg_score": round(avg_score, 2),
            "format_accuracy": round(format_rate, 2),
            "avg_keyword_hit_rate": round(avg_keyword_hit, 2),
            "error_breakdown": {
                "format_error": format_errors,
                "parse_error": parse_errors,
                "missing_field": missing_fields,
            },
            "by_domain": domain_stats,
            "timestamp": datetime.now().isoformat(),
        }

    def save_results(self, filepath: str = None):
        """保存评估结果"""
        if filepath is None:
            filepath = Path(__file__).resolve().parent.parent.parent / "logs" / "evaluation_results.json"
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "summary": self.get_summary(),
            "results": [
                {
                    "question": r.case.question,
                    "domain": r.case.expected_domain,
                    "score": r.score,
                    "format_correct": r.format_correct,
                    "domain_correct": r.domain_correct,
                    "keyword_hit_rate": r.keyword_hit_rate,
                    "error_type": r.error_type,
                    "raw_response": r.raw_response,
                    "evaluated_at": r.evaluated_at,
                }
                for r in self.results
            ],
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
