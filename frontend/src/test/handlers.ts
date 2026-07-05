import { http, HttpResponse } from 'msw'

export const handlers = [
  http.post('/api/v1/auth/login', async ({ request }) => {
    const body = await request.json() as { username: string; password: string }
    if (body.username === 'doctor' && body.password === 'doctor123') {
      return HttpResponse.json({
        access_token: 'mock-jwt-token',
        token_type: 'bearer',
        role: 'doctor',
      })
    }
    return HttpResponse.json({ detail: 'Invalid credentials' }, { status: 401 })
  }),

  http.get('/api/v1/auth/me', () =>
    HttpResponse.json({ username: 'doctor', role: 'doctor' }),
  ),

  http.post('/api/v1/chat', async ({ request }) => {
    const body = await request.json() as { question: string }
    const isAnalytical = /total|count|how many/i.test(body.question)
    return HttpResponse.json({
      answer: isAnalytical
        ? 'Total billing this month: $120,000'
        : 'The treatment protocol for hypertension includes Amlodipine 5mg.',
      route: isAnalytical ? 'sql' : 'rag',
      role: 'doctor',
      sql_result: isAnalytical ? "[('120000',)]" : null,
    })
  }),

  http.get('/api/v1/collections/:role', ({ params }) => {
    const collections: Record<string, string[]> = {
      doctor: ['general', 'clinical', 'nursing'],
      nurse: ['general', 'nursing'],
      billing_executive: ['general', 'billing'],
      technician: ['general', 'equipment'],
      admin: ['general', 'clinical', 'nursing', 'billing', 'equipment'],
    }
    return HttpResponse.json({
      role: params.role,
      collections: collections[params.role as string] ?? [],
    })
  }),
]
