/**
 * Stream the assessment for a company using Fetch + ReadableStream.
 * Yields parsed SSE event objects { type, data }.
 * Uses POST because the body carries company + compare flag.
 */
export async function* streamAssessment(company, compare = false) {
  const response = await fetch('/api/assess', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ company, compare }),
  })

  if (!response.ok) {
    throw new Error(`Server error: ${response.status}`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const event = JSON.parse(line.slice(6))
          yield event
        } catch {
          // skip malformed lines
        }
      }
    }
  }
}

export async function fetchCompanies() {
  const res = await fetch('/api/companies')
  return res.json()
}
