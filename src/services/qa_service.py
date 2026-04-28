"""问答服务 - 核心业务逻辑"""
import json
import re
import time
from typing import Iterator
from src.llm.minimax_client import MinimaxClient
from src.prompt.qa_prompts import SYSTEM_PROMPT, USER_TEMPLATE
from src.models.qa_response import QAResponse
from src.logs.logger import Logger, ChatLog
from src.prompt.prompts.prompt_manager import PromptManager


class QAService:
    def __init__(self):
        self.llm_client = MinimaxClient()
        self.logger = Logger()
        self.prompt_manager = PromptManager()

    def ask(self, question: str, session_id: str = "default") -> QAResponse:
        start_time = time.time()

        user_prompt = USER_TEMPLATE.format(question=question)

        try:
            response_text = self.llm_client.chat_with_system_prompt(
                user_message=user_prompt,
                system_prompt=SYSTEM_PROMPT,
                temperature=0.3,
            )

            qa_response = self._parse_response(response_text)

            latency_ms = (time.time() - start_time) * 1000

            self._log_success(
                session_id=session_id,
                question=question,
                qa_response=qa_response,
                raw_response=response_text,
                latency_ms=latency_ms,
            )

            return qa_response

        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            self._log_error(
                session_id=session_id,
                question=question,
                error=str(e),
                latency_ms=latency_ms,
            )
            raise

    def _log_success(
        self,
        session_id: str,
        question: str,
        qa_response: QAResponse,
        raw_response: str,
        latency_ms: float,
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
        # 将2个及以上的连续换行压缩为1个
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

    def stream_ask(self, question: str, session_id: str = "default") -> Iterator[str]:
        """流式问答，边生成边返回 token"""
        start_time = time.time()
        user_prompt = USER_TEMPLATE.format(question=question)

        try:
            full_response = ""
            for token in self.llm_client.chat_stream(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,
            ):
                full_response += token
                yield token

            latency_ms = (time.time() - start_time) * 1000
            qa_response = self._parse_response(full_response)

            self._log_success(
                session_id=session_id,
                question=question,
                qa_response=qa_response,
                raw_response=full_response,
                latency_ms=latency_ms,
            )

        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            self._log_error(
                session_id=session_id,
                question=question,
                error=str(e),
                latency_ms=latency_ms,
            )
            raise