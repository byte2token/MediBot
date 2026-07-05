import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useLogin } from '../hooks/useAuth'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'

const schema = z.object({
  username: z.string().min(1, 'Username is required'),
  password: z.string().min(1, 'Password is required'),
})

type FormValues = z.infer<typeof schema>

const DEMO_USERS: { username: string; password: string; role: string; color: string }[] = [
  { username: 'doctor',     password: 'doctor123',  role: 'Doctor',            color: 'bg-blue-100 text-blue-700 hover:bg-blue-200 border-blue-200' },
  { username: 'nurse',      password: 'nurse123',   role: 'Nurse',             color: 'bg-teal-100 text-teal-700 hover:bg-teal-200 border-teal-200' },
  { username: 'billing',    password: 'billing123', role: 'Billing Executive', color: 'bg-violet-100 text-violet-700 hover:bg-violet-200 border-violet-200' },
  { username: 'technician', password: 'tech123',    role: 'Technician',        color: 'bg-amber-100 text-amber-700 hover:bg-amber-200 border-amber-200' },
  { username: 'admin',      password: 'admin123',   role: 'Admin',             color: 'bg-rose-100 text-rose-700 hover:bg-rose-200 border-rose-200' },
]

export default function LoginForm() {
  const { mutate, isPending } = useLogin()
  const [serverError, setServerError] = useState('')
  const [quickLoading, setQuickLoading] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) })

  const doLogin = (username: string, password: string) => {
    setServerError('')
    mutate({ username, password }, {
      onError: (err: unknown) => {
        setQuickLoading(null)
        const status = (err as { response?: { status?: number } }).response?.status
        setServerError(
          status === 401 ? 'Invalid username or password.' : 'Something went wrong. Try again.',
        )
      },
    })
  }

  const onSubmit = (values: FormValues) => doLogin(values.username, values.password)

  const handleQuickLogin = (user: typeof DEMO_USERS[number]) => {
    setQuickLoading(user.username)
    setValue('username', user.username)
    setValue('password', user.password)
    doLogin(user.username, user.password)
  }

  return (
    <div className="w-full max-w-sm rounded-2xl border border-slate-200 bg-white p-8 shadow-lg">
      {/* Logo */}
      <div className="mb-6 text-center">
        <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-blue-600">
          <svg className="h-7 w-7 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
              d="M9 3H5a2 2 0 00-2 2v4m6-6h10a2 2 0 012 2v4M9 3v18m0 0h10a2 2 0 002-2v-4M9 21H5a2 2 0 01-2-2v-4m0 0h18" />
          </svg>
        </div>
        <h1 className="text-xl font-semibold text-slate-800">MediBot</h1>
        <p className="mt-1 text-sm text-slate-500">MediAssist Health Network</p>
      </div>

      {/* Quick-login demo users */}
      <div className="mb-5">
        <p className="mb-2 text-center text-[11px] font-medium uppercase tracking-wide text-slate-400">
          Demo — click to log in instantly
        </p>
        <div className="flex flex-wrap justify-center gap-2">
          {DEMO_USERS.map((u) => (
            <button
              key={u.username}
              type="button"
              disabled={isPending}
              onClick={() => handleQuickLogin(u)}
              className={`flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition-colors disabled:opacity-50 ${u.color}`}
            >
              {quickLoading === u.username && (
                <svg className="h-3 w-3 animate-spin" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                </svg>
              )}
              {u.role}
            </button>
          ))}
        </div>
      </div>

      <div className="mb-5 flex items-center gap-3">
        <div className="h-px flex-1 bg-slate-200" />
        <span className="text-[11px] text-slate-400">or sign in manually</span>
        <div className="h-px flex-1 bg-slate-200" />
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4" noValidate>
        <Input
          label="Username"
          placeholder="Enter your username"
          autoComplete="username"
          error={errors.username?.message}
          {...register('username')}
        />
        <Input
          label="Password"
          type="password"
          placeholder="Enter your password"
          autoComplete="current-password"
          error={errors.password?.message}
          {...register('password')}
        />

        {serverError && (
          <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
            {serverError}
          </p>
        )}

        <Button type="submit" loading={isPending} className="mt-1 w-full">
          Sign in
        </Button>
      </form>
    </div>
  )
}
