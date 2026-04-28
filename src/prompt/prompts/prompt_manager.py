"""Prompt 版本管理器"""
import json
from pathlib import Path
from datetime import datetime
from typing import Optional


class PromptVersion:
    """单个 Prompt 版本"""

    def __init__(self, version: str, system_prompt: str, user_template: str,
                 description: str = "", metrics: Optional[dict] = None):
        self.version = version
        self.system_prompt = system_prompt
        self.user_template = user_template
        self.description = description
        self.metrics = metrics or {}
        self.created_at = datetime.now().isoformat()


class PromptManager:
    """Prompt 版本管理"""

    PROMPTS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "src" / "prompts_history"

    # 当前活跃版本
    ACTIVE_VERSION = "v1.0"

    # Prompt 版本库
    VERSIONS = {
        "v1.0": PromptVersion(
            version="v1.0",
            system_prompt="""你是专业的学习助手，专注于帮助学生解答问题。

当学生提问时，请按以下JSON格式回答，不要添加任何前缀或后缀文字描述，直接输出JSON：

{
    "answer": "直接给出答案，简明扼要",
    "analysis": "详细解析这个问题，帮助学生理解",
    "chapter": "涉及的教学章节，例如：第一章 函数",
    "knowledge_point": "具体知识点名称，例如：二次函数的图像与性质"
}

注意：
1. 只输出JSON，不要有多余文字
2. answer、analysis、chapter、knowledge_point四个字段都必须有值
3. 如果问题涉及多个章节或知识点，选择最主要的一个""",
            user_template="""学生问题：{question}

请按指定格式回答：""",
            description="初始版本，基础 JSON 输出",
        ),
        "v1.1": PromptVersion(
            version="v1.1",
            system_prompt="""你是专业的学习助手，专注于帮助学生解答各学科问题。

回答要求：
1. 只输出标准 JSON 格式，不要任何 Markdown 代码块标记
2. JSON 必须包含且仅包含：answer、analysis、chapter、knowledge_point 四个字段
3. 字段不能为空字符串，如果不确定则填"待定"

JSON 格式：
{
    "answer": "简洁准确的答案",
    "analysis": "2-3句话的详细解析",
    "chapter": "教材章节，如：高一物理第一章",
    "knowledge_point": "具体知识点名"
}""",
            user_template="""问题：{question}

请严格按照 JSON 格式回答，不要包含任何其他文字：""",
            description="优化版本，明确禁止 Markdown，强化字段校验",
        ),
    }

    @classmethod
    def get_active_prompt(cls) -> PromptVersion:
        """获取当前活跃的 Prompt"""
        return cls.VERSIONS[cls.ACTIVE_VERSION]

    @classmethod
    def get_version(cls, version: str) -> Optional[PromptVersion]:
        """获取指定版本的 Prompt"""
        return cls.VERSIONS.get(version)

    @classmethod
    def set_active_version(cls, version: str) -> bool:
        """设置活跃版本"""
        if version in cls.VERSIONS:
            cls.ACTIVE_VERSION = version
            return True
        return False

    @classmethod
    def add_version(cls, version: str, system_prompt: str, user_template: str,
                    description: str = "") -> PromptVersion:
        """添加新版本"""
        pv = PromptVersion(
            version=version,
            system_prompt=system_prompt,
            user_template=user_template,
            description=description,
        )
        cls.VERSIONS[version] = pv
        cls._save_to_file(pv)
        return pv

    @classmethod
    def update_metrics(cls, version: str, metrics: dict):
        """更新版本的评估指标"""
        if version in cls.VERSIONS:
            cls.VERSIONS[version].metrics.update(metrics)
            cls._save_to_file(cls.VERSIONS[version])

    @classmethod
    def _save_to_file(cls, pv: PromptVersion):
        """保存版本到文件"""
        cls.PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
        filepath = cls.PROMPTS_DIR / f"{pv.version}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({
                "version": pv.version,
                "system_prompt": pv.system_prompt,
                "user_template": pv.user_template,
                "description": pv.description,
                "metrics": pv.metrics,
                "created_at": pv.created_at,
            }, f, ensure_ascii=False, indent=2)

    @classmethod
    def get_all_versions(cls) -> list[dict]:
        """获取所有版本列表"""
        return [
            {
                "version": v.version,
                "description": v.description,
                "metrics": v.metrics,
                "created_at": v.created_at,
                "is_active": v.version == cls.ACTIVE_VERSION,
            }
            for v in cls.VERSIONS.values()
        ]
