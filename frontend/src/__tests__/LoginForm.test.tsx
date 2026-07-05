import { describe, it, expect } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { MemoryRouter } from 'react-router-dom'
import LoginForm from '@/features/auth/components/LoginForm'

function Wrapper({ children }: { children: React.ReactNode }) {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  return (
    <QueryClientProvider client={qc}>
      <MemoryRouter>{children}</MemoryRouter>
    </QueryClientProvider>
  )
}

describe('LoginForm', () => {
  it('renders username and password fields', () => {
    render(<LoginForm />, { wrapper: Wrapper })
    expect(screen.getByLabelText(/username/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument()
  })

  it('shows validation errors when submitting empty fields', async () => {
    const user = userEvent.setup()
    render(<LoginForm />, { wrapper: Wrapper })
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    await waitFor(() => {
      expect(screen.getByText('Username is required')).toBeInTheDocument()
      expect(screen.getByText('Password is required')).toBeInTheDocument()
    })
  })

  it('shows error message on invalid credentials', async () => {
    const user = userEvent.setup()
    render(<LoginForm />, { wrapper: Wrapper })
    await user.type(screen.getByLabelText(/username/i), 'wrong')
    await user.type(screen.getByLabelText(/password/i), 'wrong')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent(/invalid username or password/i)
    })
  })

  it('submits successfully with correct credentials', async () => {
    const user = userEvent.setup()
    render(<LoginForm />, { wrapper: Wrapper })
    await user.type(screen.getByLabelText(/username/i), 'doctor')
    await user.type(screen.getByLabelText(/password/i), 'doctor123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    // No error shown after successful submit
    await waitFor(() => {
      expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    })
  })
})
