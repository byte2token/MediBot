interface SqlResultTableProps {
  raw: string
}

function parseSqlResult(raw: string): string[][] {
  if (!raw || raw.trim() === '[]' || raw.trim() === '') return []

  const rows: string[][] = []
  // Match each tuple: (val1, val2, ...) allowing quoted strings and numbers
  const tupleRegex = /\(([^)]+)\)/g
  let match: RegExpExecArray | null

  while ((match = tupleRegex.exec(raw)) !== null) {
    const inner = match[1]
    // Split on comma, but not commas inside quotes
    const cells = inner
      .split(/,(?=(?:[^']*'[^']*')*[^']*$)/)
      .map((c) => c.trim().replace(/^'(.*)'$/, '$1'))
      .filter((c) => c !== '')  // strip trailing comma artefact from Python single-element tuples
    rows.push(cells)
  }

  return rows
}

export default function SqlResultTable({ raw }: SqlResultTableProps) {
  const rows = parseSqlResult(raw)
  if (rows.length === 0) return <p className="mt-2 text-sm text-slate-500">No data returned.</p>

  const colCount = rows[0].length
  const headers = Array.from({ length: colCount }, (_, i) => `Col ${i + 1}`)

  return (
    <div className="mt-3 overflow-x-auto rounded-lg border border-slate-200">
      <table className="min-w-full divide-y divide-slate-200 text-sm">
        <thead className="bg-slate-50">
          <tr>
            {headers.map((h) => (
              <th
                key={h}
                className="px-4 py-2 text-left text-xs font-semibold uppercase tracking-wide text-slate-500"
              >
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {rows.map((row, ri) => (
            <tr key={ri} className={ri % 2 === 1 ? 'bg-slate-50' : ''}>
              {row.map((cell, ci) => (
                <td key={ci} className="px-4 py-2 text-slate-700">
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export { parseSqlResult }
