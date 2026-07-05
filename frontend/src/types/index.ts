export interface User {
  username: string
  role: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  role: string
}

export interface ChatResponse {
  answer: string
  route: 'rag' | 'sql'
  role: string
  sql_result: string | null
}

export interface CollectionsResponse {
  role: string
  collections: string[]
}

export interface ChatMessage {
  id: string
  question: string
  response: ChatResponse
  timestamp: Date
}
