"""问答服务 - 核心业务逻辑"""
import json
import re
import time
from typing import Iterator, Optional
from src.llm.llm_client import LLMClient
from src.prompt.qa_prompts import SYSTEM_PROMPT, USER_TEMPLATE
from src.models.qa_response import QAResponse
from src.logs.logger import Logger, ChatLog
from src.prompt.prompts.prompt_manager import PromptManager
from src.services.classifier import DomainClassifier
from src.services.conversation import conversation_manager


class QAService:
    def __init__(self):
        self.llm_client = LLMClient()
        self.logger = Logger()
        self.prompt_manager = PromptManager()

        # 从 PromptManager 获取当前活跃版本
        active = self.prompt_manager.get_active_prompt()
        self.system_prompt = active.system_prompt
        self.user_template = active.user_template

    def _build_system_prompt(self, question: str) -> tuple[str, str]:
        """根据问题领域构建增强的 System Prompt，返回 (system_prompt, domain)"""
        domain, confidence = DomainClassifier.classify(question)
        base_prompt = self.system_prompt

        if confidence > 0.5:
            domain_hint = DomainClassifier.get_domain_prompt(domain)
            if domain_hint:
                base_prompt = domain_hint + "\n\n" + base_prompt

        return base_prompt, domain

    def _build_messages(
        self, question: str, session_id: Optional[str]
    ) -> tuple[list[dict], str]:
        """构建完整的 messages 列表（含多轮历史），返回 (messages, domain)"""
        system_prompt, domain = self._build_system_prompt(question)
        user_prompt = self.user_template.format(question=question)

        messages = [{"role": "system", "content": system_prompt}]

        # 如果有 session，追加历史上下文
        if session_id:
            session = conversation_manager.get_session(session_id)
            if session:
                history = session.get_history(max_turns=5)
                messages.extend(history)
                session.add_user_message(question)

        messages.append({"role": "user", "content": user_prompt})
        return messages, domain

    def ask(self, question: str, session_id: Optional[str] = None) -> QAResponse:
        start_time = time.time()

        messages, domain = self._build_messages(question, session_id)
        system_content = messages[0]["content"]
        user_content = messages[-1]["content"]

        try:
            response_text = self.llm_client.chat_with_system_prompt(
                user_message=user_content,
                system_prompt=system_content,
                temperature=0.3,
            )

            qa_response = self._parse_response(response_text)
            latency_ms = (time.time() - start_time) * 1000

            # 如果有 session，保存助手回复
            if session_id:
                session = conversation_manager.get_session(session_id)
                if session:
                    session.add_assistant_message(response_text)

            self._log_success(
                session_id=session_id or "default",
                question=question,
                qa_response=qa_response,
                raw_response=response_text,
                latency_ms=latency_ms,
                domain=domain,
            )

            return qa_response

        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            self._log_error(
                session_id=session_id or "default",
                question=question,
                error=str(e),
                latency_ms=latency_ms,
                domain=domain,
            )
            raise

    def _log_success(
        self,
        session_id: str,
        question: str,
        qa_response: QAResponse,
        raw_response: str,
        latency_ms: float,
        domain: str = "general",
    ):
        try:
            chat_log = ChatLog(
                session_id=session_id,
                question=question,
                answer=qa_response.answer,
                analysis=qa_response.analysis,
                chapter=qa_response.chapter,
                knowledge_point=qa_response.knowledge_point,
                prompt_version=self.prompt_manager.ACTIVE_VERSION,
                latency_ms=latency_ms,
                raw_response=raw_response,
                domain=domain,
            )
            self.logger.log(chat_log)
        except Exception:
            pass

    def _log_error(
        self,
        session_id: str,
        question: str,
        error: str,
        latency_ms: float,
        domain: str = "general",
    ):
        try:
            chat_log = ChatLog(
                session_id=session_id,
                question=question,
                answer="",
                analysis="",
                chapter="",
                knowledge_point="",
                prompt_version=self.prompt_manager.ACTIVE_VERSION,
                latency_ms=latency_ms,
                raw_response="",
                error=error,
                domain=domain,
            )
            self.logger.log(chat_log)
        except Exception:
            pass

    def _parse_response(self, response_text: str) -> QAResponse:
        json_text = self._extract_json(response_text)

        try:
            data = json.loads(json_text)
            # 规范化所有文本字段中的多余空行
            for key in ['answer', 'analysis', 'chapter', 'knowledge_point']:
                if key in data and data[key]:
                    data[key] = self._normalize_text(data[key])
            return QAResponse(**data)
        except json.JSONDecodeError:
            return QAResponse(
                answer="解析失败，请稍后重试",
                analysis=f"原始响应：{response_text[:200]}",
                chapter="未知",
                knowledge_point="未知",
            )

    def _normalize_text(self, text: str) -> str:
        """规范化文本：压缩连续空行为最多一个换行"""
        if not text:
            return text
        text = re.sub(r'\n{2,}', '\n', text)
        return text.strip()

    def _extract_json(self, text: str) -> str:
        match = re.search(r"```json\s*([\s\S]*?)\s*```", text)
        if match:
            return match.group(1).strip()

        match = re.search(r"```\s*([\s\S]*?)\s*```", text)
        if match:
            return match.group(1).strip()

        return text.strip()

    def stream_ask(
        self, question: str, session_id: Optional[str] = None
    ) -> Iterator[str]:
        """流式问答，边生成边返回 token"""
        start_time = time.time()

        messages, domain = self._build_messages(question, session_id)

        try:
            full_response = ""
            for token in self.llm_client.chat_stream(
                messages=messages,
                temperature=0.3,
            ):
                full_response += token
                yield token

            latency_ms = (time.time() - start_time) * 1000
            qa_response = self._parse_response(full_response)

            # 如果有 session，保存助手回复
            if session_id:
                session = conversation_manager.get_session(session_id)
                if session:
                    session.add_assistant_message(full_response)

            self._log_success(
                session_id=session_id or "default",
                question=question,
                qa_response=qa_response,
                raw_response=full_response,
                latency_ms=latency_ms,
                domain=domain,
            )

        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            self._log_error(
                session_id=session_id or "default",
                question=question,
                error=str(e),
                latency_ms=latency_ms,
                domain=domain,
            )
            raise
