/** 聊天相关 API */
import request from './request';

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface ChatResult {
  role: string;
  content: string;
}

export const sendMessage = (data: {
  content: string;
  session_id?: string;
  history?: ChatMessage[];
}) => request.post<any, ChatResult>('/chat', data);
