/** 认证相关 API */
import request from './request';

export interface LoginParams {
  username: string;
  password: string;
}

export interface LoginResult {
  access_token: string;
  token_type: string;
}

export interface UserInfo {
  id: string;
  username: string;
  nickname: string;
}

export const login = (data: LoginParams) => request.post<any, LoginResult>('/auth/login', data);

export const getUserInfo = () => request.get<any, UserInfo>('/auth/me');
