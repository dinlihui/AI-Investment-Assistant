/** 登录页 - 豆包风格 */
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Input, Button, MessagePlugin } from 'tdesign-react';
import { login } from '@/api/auth';
import { useUserStore } from '@/store/user';

export default function Login() {
  const navigate = useNavigate();
  const setToken = useUserStore((s) => s.setToken);
  const [loading, setLoading] = useState(false);
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('admin123');

  const handleLogin = async () => {
    if (!username.trim()) {
      MessagePlugin.warning('请输入用户名');
      return;
    }
    if (!password) {
      MessagePlugin.warning('请输入密码');
      return;
    }
    setLoading(true);
    try {
      const res = await login({ username, password });
      setToken(res.access_token);
      MessagePlugin.success('登录成功');
      navigate('/', { replace: true });
    } catch {
      // 错误已在拦截器处理
    } finally {
      setLoading(false);
    }
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') handleLogin();
  };

  return (
    <div className="doubao-login-wrapper">
      <div className="doubao-login-card">
        <div className="doubao-login-logo">D</div>
        <h1 className="doubao-login-title">投资建议 Agent</h1>
        <p className="doubao-login-subtitle">你的智能投资助手</p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div>
            <div className="doubao-form-label">用户名</div>
            <Input
              value={username}
              onChange={(v) => setUsername(v)}
              placeholder="请输入用户名"
              size="large"
              onKeyDown={onKeyDown}
            />
          </div>

          <div>
            <div className="doubao-form-label">密码</div>
            <Input
              type="password"
              value={password}
              onChange={(v) => setPassword(v)}
              placeholder="请输入密码"
              size="large"
              onKeyDown={onKeyDown}
            />
          </div>

          <Button
            theme="primary"
            block
            size="large"
            loading={loading}
            onClick={handleLogin}
            style={{
              height: 46,
              fontSize: 16,
              background: 'var(--doubao-gradient)',
              border: 'none',
              borderRadius: 'var(--doubao-radius-pill)',
              boxShadow: '0 4px 16px rgba(76, 139, 255, 0.35)',
              marginTop: 8,
            }}
          >
            登 录
          </Button>
        </div>

        <p
          style={{
            textAlign: 'center',
            marginTop: 20,
            fontSize: 12,
            color: 'var(--doubao-text-3)',
          }}
        >
          测试账号：admin / admin123
        </p>
      </div>
    </div>
  );
}
