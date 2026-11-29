"""Agent 服务 - 对接 DeepSeek 大模型"""
import json
from typing import AsyncIterator, List, Optional

import httpx

from app.config import settings
from app.core.exceptions import BizException

# 临时会话记忆：进程内存储，重启失效；后续可替换为 t_session / t_message 落库
_SESSION_STORE: dict[str, List[dict]] = {}
_MAX_TURNS = 10


class AgentService:
    """投资建议 Agent 核心逻辑"""

    @staticmethod
    def get_history(session_id: Optional[str]) -> List[dict]:
        """读取会话历史"""
        if not session_id:
            return []
        return list(_SESSION_STORE.get(session_id, []))

    @staticmethod
    def append_history(session_id: Optional[str], user_text: str, assistant_text: str) -> None:
        """写入会话历史，仅保留最近若干轮"""
        if not session_id or not assistant_text:
            return
        history = _SESSION_STORE.setdefault(session_id, [])
        history.extend([
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": assistant_text},
        ])
        del history[: -_MAX_TURNS * 2]

    @staticmethod
    def _headers() -> dict:
        """构造请求头，未配置 Key 时直接报错"""
        if not settings.DEEPSEEK_API_KEY:
            raise BizException(code=500, message="未配置 DEEPSEEK_API_KEY，请在 backend/.env 中填写")
        return {
            "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
            "Content-Type": "application/json",
        }

    @staticmethod
    def _payload(content: str, history: Optional[List[dict]], stream: bool) -> dict:
        """构造 DeepSeek 请求体"""
        messages = [{"role": "system", "content": settings.DEEPSEEK_SYSTEM_PROMPT}]
        for item in history or []:
            if item.get("role") in ("user", "assistant") and item.get("content"):
                messages.append({"role": item["role"], "content": item["content"]})
        messages.append({"role": "user", "content": content})
        return {
            "model": settings.DEEPSEEK_MODEL,
            "messages": messages,
            "stream": stream,
            "temperature": 0.7,
        }

    @staticmethod
    async def reply(content: str, history: Optional[List[dict]] = None, session_id: Optional[str] = None) -> str:
        """非流式调用，返回完整回复"""
        url = f"{settings.DEEPSEEK_BASE_URL}/chat/completions"
        try:
            async with httpx.AsyncClient(timeout=settings.DEEPSEEK_TIMEOUT) as client:
                resp = await client.post(
                    url,
                    headers=AgentService._headers(),
                    json=AgentService._payload(content, history, stream=False),
                )
        except httpx.HTTPError as exc:
            raise BizException(code=502, message=f"DeepSeek 请求失败：{exc}") from exc

        if resp.status_code != 200:
            raise BizException(code=502, message=f"DeepSeek 返回错误 {resp.status_code}：{resp.text[:200]}")

        try:
            return resp.json()["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError) as exc:
            raise BizException(code=502, message="DeepSeek 返回数据格式异常") from exc

    @staticmethod
    async def stream_reply(
        content: str, history: Optional[List[dict]] = None, session_id: Optional[str] = None
    ) -> AsyncIterator[str]:
        """流式调用，逐段产出文本增量"""
        url = f"{settings.DEEPSEEK_BASE_URL}/chat/completions"
        try:
            async with httpx.AsyncClient(timeout=settings.DEEPSEEK_TIMEOUT) as client:
                async with client.stream(
                    "POST",
                    url,
                    headers=AgentService._headers(),
                    json=AgentService._payload(content, history, stream=True),
                ) as resp:
                    if resp.status_code != 200:
                        body = (await resp.aread()).decode("utf-8", "ignore")
                        raise BizException(code=502, message=f"DeepSeek 返回错误 {resp.status_code}：{body[:200]}")

                    async for line in resp.aiter_lines():
                        if not line.startswith("data:"):
                            continue
                        chunk = line[5:].strip()
                        if chunk == "[DONE]":
                            break
                        try:
                            delta = json.loads(chunk)["choices"][0]["delta"].get("content")
                        except (json.JSONDecodeError, KeyError, IndexError, TypeError):
                            continue
                        if delta:
                            yield delta
        except httpx.HTTPError as exc:
            raise BizException(code=502, message=f"DeepSeek 请求失败：{exc}") from exc
