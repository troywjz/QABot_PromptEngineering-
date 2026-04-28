"""Prompt 评估器"""
import json
import re
from typing import Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from src.prompt.prompts.test_cases import TestCase
from src.models.qa_response import QAResponse


@dataclass
class EvaluationResult:
    """单次评估结果"""
    case: TestCase
    response: QAResponse
    raw_response: str
    format_correct: bool
    domain_correct: bool
    score: float  # 0-100
    error_type: Optional[str] = None
    evaluated_at: str = None

    def __post_init__(self):
        if self.evaluated_at is None:
            self.evaluated_at = datetime.now().isoformat()


class Evaluator:
    """Prompt 效果评估器"""

    def __init__(self):
        self.results: list[EvaluationResult] = []

    def evaluate(self, case: TestCase, response_text: str, qa_response: QAResponse) -> EvaluationResult:
        """评估一次 Prompt 效果"""
        format_correct = self._check_format(response_text)
        domain_correct = self._check_domain(case, qa_response)
        score = self._calculate_score(format_correct, domain_correct, qa_response)
        error_type = self._detect_error_type(qa_response, format_correct)

        result = EvaluationResult(
            case=case,
            response=qa_response,
            raw_response=response_text,
            format_correct=format_correct,
            domain_correct=domain_correct,
            score=score,
            error_type=error_type,
        )
        self.results.append(result)
        return result

    def _check_format(self, response_text: str) -> bool:
        """检查响应格式是否正确"""
        # 检查是否包含 Markdown 代码块
        if "```json" in response_text or "```" in response_text:
            return False
        # 检查是否是纯 JSON
        try:
            json.loads(response_text.strip())
            return True
        except:
            return False

    def _check_domain(self, case: TestCase, qa_response: QAResponse) -> bool:
        """检查领域是否匹配"""
        if case.expected_domain is None:
            return True
        # 简单匹配：检查 answer 或 analysis 中是否包含领域关键词
        text = (qa_response.answer + qa_response.analysis).lower()
        domain_keywords = {
            "math": ["数学", "方程", "函数", "几何", "代数", "计算", "数学"],
            "physics": ["物理", "力", "运动", "能量", "光", "电", "磁场"],
            "chemistry": ["化学", "反应", "分子", "原子", "化合", "分解"],
            "chinese": ["语文", "诗词", "文章", "修辞", "语法", "作文"],
            "english": ["英语", "单词", "时态", "语法", "词汇", "english"],
        }
        expected_keywords = domain_keywords.get(case.expected_domain, [])
        return any(kw in text for kw in expected_keywords)

    def _calculate_score(self, format_correct: bool, domain_correct: bool,
                         qa_response: QAResponse) -> float:
        """计算综合得分"""
        score = 0.0
        # 格式分 40%
        if format_correct:
            score += 40
        # 字段完整性 30%
        fields_complete = all([
            qa_response.answer and qa_response.answer != "未知",
            qa_response.analysis and qa_response.analysis != "未知",
            qa_response.chapter and qa_response.chapter != "未知",
            qa_response.knowledge_point and qa_response.knowledge_point != "未知",
        ])
        if fields_complete:
            score += 30
        # 领域准确度 30%
        if domain_correct:
            score += 30
        return score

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

        return {
            "total": total,
            "avg_score": round(avg_score, 2),
            "format_accuracy": round(format_rate, 2),
            "error_breakdown": {
                "format_error": format_errors,
                "parse_error": parse_errors,
                "missing_field": missing_fields,
            },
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
                    "score": r.score,
                    "format_correct": r.format_correct,
                    "domain_correct": r.domain_correct,
                    "error_type": r.error_type,
                    "raw_response": r.raw_response,
                    "evaluated_at": r.evaluated_at,
                }
                for r in self.results
            ],
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
