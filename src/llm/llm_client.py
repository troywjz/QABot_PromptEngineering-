"""Generic LLM API client for Anthropic-compatible message APIs."""
import httpx
import json
import os
from typing import Dict, Any, Iterator
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


class LLMClient:
    def __init__(self):
        project_root = Path(__file__).resolve().parent.parent.parent
        env_path = project_root / ".env"
        if load_dotenv is not None:
            load_dotenv(env_path)

        self.api_url = os.getenv(
            "LLM_API_URL",
            "",
        )
        self.api_key = os.getenv("LLM_API_KEY", "").strip()
        self.model = os.getenv("LLM_MODEL", "").strip()

        missing = [
            name
            for name, value in {
                "LLM_API_URL": self.api_url,
                "LLM_API_KEY": self.api_key,
                "LLM_MODEL": self.model,
            }.items()
            if not value
        ]
        if missing:
            raise ValueError(
                f"{', '.join(missing)} is not set. Copy .env.example to .env and fill in your model API settings."
            )

    def _build_headers(self) -> dict:
        return {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

    def chat(self, messages: list[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        # 将 OpenAI 风格的 messages 转换为 Anthropic 格式
        system_content = ""
        api_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_content = msg["content"]
            else:
                api_messages.append({"role": msg["role"], "content": msg["content"]})

        payload = {
            "model": self.model,
            "max_tokens": kwargs.pop("max_tokens", 4096),
            "messages": api_messages,
            **kwargs,
        }
        if system_content:
            payload["system"] = system_content

        with httpx.Client(timeout=60.0) as client:
            response = client.post(self.api_url, json=payload, headers=self._build_headers())
            response.raise_for_status()
            return response.json()

    def chat_stream(self, messages: list[Dict[str, str]], **kwargs) -> Iterator[str]:
        """流式聊天，返回每个 token 的生成内容（Anthropic SSE 格式）"""
        system_content = ""
        api_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_content = msg["content"]
            else:
                api_messages.append({"role": msg["role"], "content": msg["content"]})

        payload = {
            "model": self.model,
            "max_tokens": kwargs.pop("max_tokens", 4096),
            "messages": api_messages,
            "stream": True,
            **kwargs,
        }
        if system_content:
            payload["system"] = system_content

        with httpx.Client(timeout=120.0) as client:
            with client.stream("POST", self.api_url, json=payload, headers=self._build_headers()) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        # Anthropic 流式格式: content_block_delta -> delta.text
                        event_type = chunk.get("type", "")
                        if event_type == "content_block_delta":
                            text = chunk.get("delta", {}).get("text", "")
                            if text:
                                yield text
                    except json.JSONDecodeError:
                        continue

    def chat_with_system_prompt(
        self, user_message: str, system_prompt: str, **kwargs
    ) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        response = self.chat(messages, **kwargs)
        # Anthropic 格式: content 是一个数组 [{"type": "text", "text": "..."}]
        content_blocks = response.get("content", [])
        for block in content_blocks:
            if block.get("type") == "text":
                return block["text"]
        return ""
