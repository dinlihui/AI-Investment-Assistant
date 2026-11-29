/** 路由配置 */
import { Navigate, useRoutes } from 'react-router-dom';
import Login from '@/pages/Login';
import Chat from '@/pages/Chat';
import { useUserStore } from '@/store/user';

/** 路由守卫 */
function RequireAuth({ children }: { children: JSX.Element }) {
  const token = useUserStore((s) => s.token);
  if (!token) return <Navigate to="/login" replace />;
  return children;
}

export default function AppRouter() {
  return useRoutes([
    { path: '/login', element: <Login /> },
    {
      path: '/',
      element: (
        <RequireAuth>
          <Chat />
        </RequireAuth>
      ),
    },
    { path: '*', element: <Navigate to="/" replace /> },
  ]);
}
