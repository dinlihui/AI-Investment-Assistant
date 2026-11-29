/**
 * axios 实例 - 统一拦截器
 */
import axios from 'axios';
import { MessagePlugin } from 'tdesign-react';
import { useUserStore } from '@/store/user';

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30000,
});

// 请求拦截器 - 注入 token
request.interceptors.request.use((config) => {
  const token = useUserStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// 响应拦截器 - 统一解包
request.interceptors.response.use(
  (res) => {
    const { code, message, data } = res.data || {};
    if (code === 0) {
      return data;
    }
    // 业务错误
    if (code === 401) {
      useUserStore.getState().logout();
      MessagePlugin.error('登录已过期，请重新登录');
    } else {
      MessagePlugin.error(message || '请求失败');
    }
    return Promise.reject(new Error(message || '请求失败'));
  },
  (err) => {
    MessagePlugin.error(err?.message || '网络异常');
    return Promise.reject(err);
  }
);

export default request;
