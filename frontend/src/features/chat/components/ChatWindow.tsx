import { useEffect, useRef } from 'react'
import { MessageSquare } from 'lucide-react'
import ChatMessage from './ChatMessage'
import ChatInput from './ChatInput'
import { useChat } from '../hooks/useChat'

export default function ChatWindow() {
  const { messages, send, isPending } = useChat()
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isPending])

  return (
    <div className="flex h-full flex-col">
      {/* Message list */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-3 text-slate-400">
            <MessageSquare className="h-12 w-12 opacity-30" />
            <p className="text-sm">Ask MediBot a question to get started</p>
          </div>
        ) : (
          <div className="mx-auto flex max-w-2xl flex-col gap-6">
            {messages.map((msg) => (
              <ChatMessage key={msg.id} message={msg} />
            ))}
            {isPending && (
              <div className="flex items-center gap-2 text-sm text-slate-400">
                <span className="flex gap-1">
                  <span className="animate-bounce [animation-delay:0ms]">●</span>
                  <span className="animate-bounce [animation-delay:150ms]">●</span>
                  <span className="animate-bounce [animation-delay:300ms]">●</span>
                </span>
                MediBot is thinking…
              </div>
            )}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      {/* Input pinned to bottom */}
      <div className="border-t border-slate-100 bg-slate-50 px-4 py-3">
        <div className="mx-auto max-w-2xl">
          <ChatInput onSend={send} disabled={isPending} />
        </div>
      </div>
    </div>
  )
}
