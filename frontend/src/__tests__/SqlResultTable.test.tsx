import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import SqlResultTable, { parseSqlResult } from '@/features/chat/components/SqlResultTable'

describe('parseSqlResult', () => {
  it('parses a single-row single-column result', () => {
    const rows = parseSqlResult("[('120000',)]")
    expect(rows).toHaveLength(1)
    expect(rows[0]).toEqual(['120000'])
  })

  it('parses multi-row multi-column result', () => {
    const rows = parseSqlResult("[('Alice', '42'), ('Bob', '38')]")
    expect(rows).toHaveLength(2)
    expect(rows[0]).toEqual(['Alice', '42'])
    expect(rows[1]).toEqual(['Bob', '38'])
  })

  it('handles numeric values without quotes', () => {
    const rows = parseSqlResult('[(1, 2), (3, 4)]')
    expect(rows).toHaveLength(2)
    expect(rows[0]).toEqual(['1', '2'])
  })

  it('returns empty array for empty result', () => {
    expect(parseSqlResult('[]')).toHaveLength(0)
    expect(parseSqlResult('')).toHaveLength(0)
  })
})

describe('SqlResultTable', () => {
  it('renders table with correct column count', () => {
    render(<SqlResultTable raw="[('Alice', '42'), ('Bob', '38')]" />)
    expect(screen.getByText('Col 1')).toBeInTheDocument()
    expect(screen.getByText('Col 2')).toBeInTheDocument()
    expect(screen.getByText('Alice')).toBeInTheDocument()
    expect(screen.getByText('Bob')).toBeInTheDocument()
  })

  it('shows no-data message for empty result', () => {
    render(<SqlResultTable raw="[]" />)
    expect(screen.getByText('No data returned.')).toBeInTheDocument()
  })
})
