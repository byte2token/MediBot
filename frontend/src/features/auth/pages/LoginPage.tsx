import { Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/useAuthStore'
import LoginForm from '../components/LoginForm'

export default function LoginPage() {
  const token = useAuthStore((s) => s.token)
  if (token) return <Navigate to="/chat" replace />

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 p-4">
      <LoginForm />
    </div>
  )
}
