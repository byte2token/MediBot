import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { sendMessage } from '../api/chatApi'
import type { ChatMessage } from '@/types'

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([])

  const mutation = useMutation({
    mutationFn: sendMessage,
    onSuccess: (response, question) => {
      setMessages((prev) => [
        ...prev,
        { id: crypto.randomUUID(), question, response, timestamp: new Date() },
      ])
    },
  })

  return {
    messages,
    send: mutation.mutate,
    isPending: mutation.isPending,
    error: mutation.error,
  }
}
