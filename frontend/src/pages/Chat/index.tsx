/** 聊天页 - 豆包风格 */
import { useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button, MessagePlugin } from 'tdesign-react';
import { ChatBot } from '@tdesign-react/chat';
import '@tdesign-react/chat/es/style/index.js';

import { useUserStore } from '@/store/user';

/** 欢迎消息 */
const defaultMessages = [
  {
    id: 'welcome',
    role: 'assistant',
    content: [
      {
        type: 'text',
        status: 'complete',
        data: '你好！我是投资建议 Agent 🌟\n有什么我能帮你的吗？试试问我关于股票、基金或宏观经济的问题吧~',
      },
      {
        type: 'suggestion',
        status: 'complete',
        data: [
          { title: '现在适合买新能源吗？', prompt: '现在适合买入新能源股票吗？帮我分析一下' },
          { title: '定投基金怎么选？', prompt: '我想开始定投基金，有什么建议' },
          { title: 'A股后市怎么看？', prompt: '帮我分析一下 A 股后市的走势' },
        ],
      },
    ],
  },
];

/** 豆包风格注入样式（选择器对应组件 Shadow DOM 内的真实类名） */
const injectCSS = {
  // 注入到 t-chat-sender 的 shadow root
  ChatSender: `
    .t-chat__input__content {
      border-radius: 24px !important;
      border: 1px solid var(--doubao-border) !important;
      box-shadow: var(--doubao-shadow-md) !important;
      background: #fff !important;
      padding: 8px 12px 8px 20px !important;
      transition: box-shadow var(--doubao-transition), border-color var(--doubao-transition) !important;
    }
    .t-chat__input__content:focus-within {
      border-color: var(--doubao-primary) !important;
      box-shadow: 0 0 0 4px rgba(76, 139, 255, 0.12), var(--doubao-shadow-md) !important;
    }
    .t-chat__input__textarea::part(t-textarea__inner) {
      font-size: 15px !important;
      line-height: 1.6 !important;
      min-height: 44px !important;
      padding: 4px 0 !important;
    }
    .t-chat__input__button::part(t-button) {
      background: var(--doubao-gradient) !important;
      color: #fff !important;
      border: none !important;
      box-shadow: 0 4px 12px rgba(76, 139, 255, 0.4) !important;
      transition: transform var(--doubao-transition), box-shadow var(--doubao-transition) !important;
    }
    .t-chat__input__button::part(t-button):hover {
      transform: scale(1.06) !important;
      box-shadow: 0 6px 16px rgba(76, 139, 255, 0.5) !important;
    }
  `,
  // 注入到 t-chat-list 的 shadow root
  chatList: `
    .t-chat__list {
      padding-top: 8px;
    }
  `,
  // 注入到每个 t-chat-item 的 shadow root
  chatItem: `
    /* 用户气泡：蓝色渐变 */
    .t-chat__text--user {
      background: var(--doubao-gradient) !important;
      color: #fff !important;
      border: none !important;
      border-radius: 22px 22px 4px 22px !important;
      padding: 12px 16px !important;
      box-shadow: 0 2px 8px rgba(76, 139, 255, 0.25) !important;
    }
    /* AI 气泡：白底描边 */
    .t-chat__item__role--assistant .t-chat__item__content {
      background: #fff !important;
      border: 1px solid var(--doubao-border) !important;
      border-radius: 22px 22px 22px 4px !important;
      padding: 14px 18px !important;
      box-shadow: var(--doubao-shadow-sm) !important;
      color: var(--doubao-text-1) !important;
    }
    /* 建议问题 chip */
    .t-chat__item__suggestion-item {
      background: #fff !important;
      border: 1px solid var(--doubao-border) !important;
      border-radius: 999px !important;
      transition: all var(--doubao-transition) !important;
    }
    .t-chat__item__suggestion-item:hover {
      border-color: var(--doubao-primary) !important;
      color: var(--doubao-primary) !important;
      background: rgba(76, 139, 255, 0.06) !important;
    }
  `,
};

export default function Chat() {
  const chatRef = useRef<HTMLElement>(null);
  const navigate = useNavigate();
  const userInfo = useUserStore((s) => s.userInfo);
  const logout = useUserStore((s) => s.logout);
  // 本次页面会话 ID，后端据此拼接多轮上下文
  const sessionId = useRef<string>(crypto.randomUUID());

  const nickname = userInfo?.nickname || userInfo?.username || '用户';
  const initial = nickname.charAt(0).toUpperCase();

  const handleLogout = () => {
    logout();
    MessagePlugin.success('已退出登录');
    navigate('/login', { replace: true });
  };

  // 点击默认建议 chip 时，直接用其 prompt 发送（而非仅填入输入框）
  // 注意：建议点击由 t-chat-item 抛出 chat_message_action，
  // onChatMessageAction 监听的是驼峰事件，收不到；需通过 handleActions 处理
  const handleSuggestion = (data: any) => {
    const prompt = data?.content?.prompt;
    if (prompt) {
      (chatRef.current as any)?.sendUserMessage?.({ prompt });
    }
  };

  return (
    <div className="doubao-chat-layout">
      {/* 顶部 Header */}
      <header className="doubao-chat-header">
        <div className="doubao-header-brand">
          <div className="doubao-header-logo">D</div>
          <span className="doubao-header-title">投资建议 Agent</span>
        </div>
        <div className="doubao-header-right">
          <div className="doubao-user-info">
            <div className="doubao-avatar">{initial}</div>
            <span>{nickname}</span>
          </div>
          <Button
            variant="text"
            size="small"
            onClick={handleLogout}
            style={{ color: 'var(--doubao-text-2)' }}
          >
            退出
          </Button>
        </div>
      </header>

      {/* 主聊天区 */}
      <main className="doubao-chat-main">
        <ChatBot
          ref={chatRef as any}
          defaultMessages={defaultMessages}
          injectCSS={injectCSS}
          chatServiceConfig={{
            endpoint: '/api/v1/chat/stream',
            transport: 'sse',
            // TDesign Chat 只发 prompt，这里补上会话 ID
            onRequest: (params: any) => ({
              ...params,
              body: JSON.stringify({
                prompt: params.prompt,
                session_id: sessionId.current,
              }),
            }),
            // 后端每次推一段 JSON：{ content: '增量文本' } 或 { error: '错误信息' }
            onMessage: (chunk: any) => {
              const data = chunk?.data;
              if (!data || typeof data !== 'object') return null;
              if (data.error) {
                MessagePlugin.error(data.error);
                return null;
              }
              return data.content
                ? { type: 'text', data: data.content, status: 'streaming' }
                : null;
            },
            onError: () => {
              MessagePlugin.error('AI 回复失败，请稍后重试');
            },
          }}
          messageProps={{
            assistant: {
              handleActions: { suggestion: handleSuggestion },
            },
          }}
          listProps={{ autoScroll: true }}
        />
      </main>
    </div>
  );
}
