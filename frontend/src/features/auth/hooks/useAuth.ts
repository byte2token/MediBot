import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { login as loginApi, getMe } from '../api/authApi'
import { useAuthStore } from '@/store/useAuthStore'

export function useLogin() {
  const { login } = useAuthStore()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ username, password }: { username: string; password: string }) =>
      loginApi(username, password),
    onSuccess: (data) => {
      // flush stale cache from any previous session before setting new identity
      queryClient.clear()
      login(data.access_token, { username: '', role: data.role })
      navigate('/chat')
    },
  })
}

export function useMe() {
  const { token, login, user } = useAuthStore()

  return useQuery({
    queryKey: ['me'],
    queryFn: async () => {
      const me = await getMe()
      login(token!, me)
      return me
    },
    enabled: !!token,
    staleTime: 5 * 60 * 1000,
    initialData: user?.username ? user : undefined,
  })
}
