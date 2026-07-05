import SqlResultTable from './SqlResultTable'
import type { ChatMessage as ChatMessageType } from '@/types'

interface ChatMessageProps {
  message: ChatMessageType
}

function formatTime(date: Date) {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const { question, response, timestamp } = message

  return (
    <div className="flex flex-col gap-3">
      {/* Question bubble — right aligned */}
      <div className="flex justify-end">
        <div className="max-w-[75%] rounded-2xl rounded-tr-sm bg-blue-600 px-4 py-2.5 text-sm text-white shadow-sm">
          {question}
        </div>
      </div>

      {/* Answer bubble — left aligned */}
      <div className="flex flex-col gap-1">
        <div className="max-w-[85%] rounded-2xl rounded-tl-sm bg-white px-4 py-3 text-sm text-slate-700 shadow-sm ring-1 ring-slate-200">
          <div className="mb-2">
            <span className="text-xs font-medium text-slate-400">MediBot</span>
          </div>

          <p className="whitespace-pre-wrap leading-relaxed">{response.answer}</p>

          {response.route === 'sql' && response.sql_result && (
            <SqlResultTable raw={response.sql_result} />
          )}
        </div>
        <span className="ml-1 text-xs text-slate-400">{formatTime(timestamp)}</span>
      </div>
    </div>
  )
}
