"""AI 聊天相关接口"""
import json
from typing import List

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.exceptions import BizException
from app.core.response import ok
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.agent_service import AgentService

router = APIRouter()


def _extract(req: ChatRequest) -> tuple[str, List[dict]]:
    """取出用户输入与会话历史"""
    text = (req.content or req.prompt or "").strip()
    if not text:
        raise BizException(code=400, message="消息内容不能为空")
    history = [m.model_dump() for m in req.history] if req.history else AgentService.get_history(req.session_id)
    return text, history


@router.post("", summary="发送消息（非流式）")
async def chat(req: ChatRequest):
    """AI 对话接口 - 返回完整回复"""
    text, history = _extract(req)
    reply = await AgentService.reply(text, history, req.session_id)
    AgentService.append_history(req.session_id, text, reply)
    return ok(ChatResponse(content=reply).model_dump())


@router.post("/stream", summary="发送消息（SSE 流式）")
async def chat_stream(req: ChatRequest):
    """AI 对话接口 - 流式返回，每次推送一段文本增量"""
    text, history = _extract(req)

    async def event_generator():
        collected: List[str] = []
        try:
            async for delta in AgentService.stream_reply(text, history, req.session_id):
                collected.append(delta)
                yield f"data: {json.dumps({'content': delta}, ensure_ascii=False)}\n\n"
            AgentService.append_history(req.session_id, text, "".join(collected))
        except BizException as exc:
            yield f"data: {json.dumps({'error': exc.message}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/history", summary="获取聊天历史（预留）")
async def get_history():
    """聊天历史 - 占位"""
    return ok([])
