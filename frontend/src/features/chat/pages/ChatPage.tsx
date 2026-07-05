import { useQuery } from '@tanstack/react-query'
import { useAuthStore } from '@/store/useAuthStore'
import { getCollections } from '../api/chatApi'
import ChatWindow from '../components/ChatWindow'

export default function ChatPage() {
  const user = useAuthStore((s) => s.user)
  const role = user?.role ?? ''

  const { data: collectionsData } = useQuery({
    queryKey: ['collections', role],
    queryFn: () => getCollections(role),
    enabled: !!role,
    staleTime: 10 * 60 * 1000,
  })

  return (
    <div className="flex h-full flex-col">
      {/* Collections info bar */}
      {collectionsData && (
        <div className="shrink-0 border-b border-slate-100 bg-white px-6 py-2">
          <span className="text-xs text-slate-400">
            Accessible collections:{' '}
            <span className="font-medium text-slate-600">
              {collectionsData.collections.join(', ')}
            </span>
          </span>
        </div>
      )}
      <div className="flex-1 overflow-hidden">
        <ChatWindow />
      </div>
    </div>
  )
}
