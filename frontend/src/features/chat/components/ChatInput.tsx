import { useState, KeyboardEvent } from 'react'
import { SendHorizonal } from 'lucide-react'
import Spinner from '@/components/ui/Spinner'

interface ChatInputProps {
  onSend: (question: string) => void
  disabled?: boolean
}

export default function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [value, setValue] = useState('')

  const submit = () => {
    const trimmed = value.trim()
    if (!trimmed || disabled) return
    onSend(trimmed)
    setValue('')
  }

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  return (
    <div className="flex items-end gap-2 rounded-2xl border border-slate-200 bg-white p-3 shadow-sm">
      <textarea
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={onKeyDown}
        disabled={disabled}
        rows={1}
        placeholder="Ask MediBot… (Enter to send, Shift+Enter for newline)"
        className="flex-1 resize-none bg-transparent text-sm text-slate-700 outline-none placeholder:text-slate-400 disabled:opacity-50"
        style={{ maxHeight: '8rem', overflowY: 'auto' }}
        aria-label="Chat input"
      />
      <button
        onClick={submit}
        disabled={disabled || !value.trim()}
        aria-label="Send message"
        className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white transition-colors hover:bg-blue-700 disabled:bg-slate-200 disabled:text-slate-400"
      >
        {disabled ? <Spinner size="sm" /> : <SendHorizonal className="h-4 w-4" />}
      </button>
    </div>
  )
}
