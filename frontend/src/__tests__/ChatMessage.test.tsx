import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import ChatMessage from '@/features/chat/components/ChatMessage'
import type { ChatMessage as ChatMessageType } from '@/types'

function makeMessage(overrides: Partial<ChatMessageType['response']> = {}): ChatMessageType {
  return {
    id: '1',
    question: 'What is the leave policy?',
    timestamp: new Date('2024-01-01T10:00:00'),
    response: {
      answer: 'The leave policy allows 20 days per year.',
      route: 'rag',
      role: 'doctor',
      sql_result: null,
      ...overrides,
    },
  }
}

describe('ChatMessage', () => {
  it('renders the question and answer', () => {
    render(<ChatMessage message={makeMessage()} />)
    expect(screen.getByText('What is the leave policy?')).toBeInTheDocument()
    expect(screen.getByText('The leave policy allows 20 days per year.')).toBeInTheDocument()
  })

  it('shows RAG badge for rag route', () => {
    render(<ChatMessage message={makeMessage({ route: 'rag' })} />)
    expect(screen.getByText('rag')).toBeInTheDocument()
  })

  it('shows SQL badge for sql route', () => {
    render(<ChatMessage message={makeMessage({ route: 'sql', sql_result: null })} />)
    expect(screen.getByText('sql')).toBeInTheDocument()
  })

  it('renders SQL table when route is sql and sql_result is present', () => {
    render(
      <ChatMessage
        message={makeMessage({
          route: 'sql',
          sql_result: "[('Alice', '42')]",
          answer: 'Here are the results.',
        })}
      />,
    )
    expect(screen.getByText('Col 1')).toBeInTheDocument()
    expect(screen.getByText('Alice')).toBeInTheDocument()
  })

  it('does not render SQL table for rag route even with sql_result', () => {
    render(
      <ChatMessage
        message={makeMessage({ route: 'rag', sql_result: "[('Alice', '42')]" })}
      />,
    )
    expect(screen.queryByText('Col 1')).not.toBeInTheDocument()
  })
})
