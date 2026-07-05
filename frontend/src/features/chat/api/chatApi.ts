import api from '@/lib/api'
import type { ChatResponse, CollectionsResponse } from '@/types'

export async function sendMessage(question: string): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat', { question })
  return data
}

export async function getCollections(role: string): Promise<CollectionsResponse> {
  const { data } = await api.get<CollectionsResponse>(`/collections/${role}`)
  return data
}
