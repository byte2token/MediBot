# MediBot Frontend

React SPA for the MediAssist Health Network internal AI assistant. Communicates with the MediBot FastAPI backend for JWT authentication, RAG-powered Q&A, and SQL analytics.

---

## Tech Stack

| Concern | Library |
|---|---|
| Build tool | Vite 5 |
| UI | React 18 + TypeScript |
| Routing | React Router v6 |
| Server state | TanStack Query v5 |
| Client state | Zustand v5 (persisted to localStorage) |
| Forms & validation | React Hook Form + Zod |
| HTTP client | Axios (with auth interceptors) |
| Styling | Tailwind CSS v3 |
| Unit tests | Vitest + React Testing Library + MSW |
| E2E tests | Playwright |

---

## Architecture

Vertical feature-module structure — each feature owns its API calls, hooks, components, and types. Only truly shared code lives at the top level.

```
src/
├── __tests__/                  # Unit tests
│   ├── LoginForm.test.tsx
│   ├── ChatMessage.test.tsx
│   └── SqlResultTable.test.tsx
│
├── components/
│   ├── layout/
│   │   ├── AppShell.tsx        # Authenticated shell: header + main + profile sidebar
│   │   └── UserProfile.tsx     # Avatar, role badge, collections list, logout
│   └── ui/                     # Shared primitives
│       ├── Badge.tsx
│       ├── Button.tsx
│       ├── Input.tsx
│       └── Spinner.tsx
│
├── features/
│   ├── auth/                   # Login, token management
│   │   ├── api/authApi.ts      # POST /auth/login, GET /auth/me
│   │   ├── components/LoginForm.tsx
│   │   ├── hooks/useAuth.ts    # useLogin(), useMe()
│   │   └── pages/LoginPage.tsx
│   │
│   └── chat/                   # Q&A chat
│       ├── api/chatApi.ts      # POST /chat, GET /collections/{role}
│       ├── components/
│       │   ├── ChatInput.tsx       # Enter sends, Shift+Enter = newline
│       │   ├── ChatMessage.tsx     # One Q&A turn with route badge
│       │   ├── ChatWindow.tsx      # Scrollable list + input bar
│       │   └── SqlResultTable.tsx  # Parses Python tuple-list → HTML table
│       ├── hooks/useChat.ts    # Session-scoped message state
│       └── pages/ChatPage.tsx
│
├── lib/api.ts                  # Axios instance — Bearer token + 401 interceptors
├── store/
│   ├── useAppStore.ts          # Theme preference (persisted)
│   └── useAuthStore.ts         # token + user (persisted)
├── test/                       # MSW handlers, server, setup
└── types/index.ts              # Shared TypeScript interfaces
```

### Routing

```
/        →  redirect  →  /chat
/login   →  LoginPage            (public)
/chat    →  ProtectedRoute  →  AppShell  →  ChatPage
*        →  redirect  →  /chat
```

`ProtectedRoute` reads the token from Zustand. If absent it redirects to `/login`. A 401 API response also clears the store and redirects via the Axios interceptor.

### SQL Result Rendering

When the chat API returns `route: "sql"` with a non-null `sql_result`, the value is a Python list-of-tuples string (e.g. `"[('Alice', 42), ('Bob', 38)]"`). `SqlResultTable` parses this and renders a striped `<table>` with generic `Col N` headers.

---

## Prerequisites

| Tool | Minimum version |
|---|---|
| Node.js | 18 |
| npm | 9 |
| MediBot backend | running on `http://localhost:8000` |

---

## Quick Start

### 1. Install dependencies

```bash
cd frontend
npm install
```

### 2. Start the backend

```bash
# In a separate terminal
cd backend
make dev        # starts uvicorn on http://localhost:8000
```

### 3. Start the frontend

```bash
npm run dev     # http://localhost:5173
```

The Vite dev server proxies all `/api/*` requests to `http://localhost:8000` — no environment variables needed for local development.

---

## Default Test Credentials

| Username | Password | Role |
|---|---|---|
| `doctor` | `doctor123` | doctor |
| `nurse` | `nurse123` | nurse |
| `billing` | `billing123` | billing_executive |
| `technician` | `tech123` | technician |
| `admin` | `admin123` | admin |

---

## Scripts

```bash
npm run dev          # Dev server with hot reload
npm run build        # Production build → dist/
npm run preview      # Serve the production build locally
npm run lint         # ESLint
npm test             # Vitest unit tests (single run)
npm run test:watch   # Vitest in watch mode
npm run test:e2e     # Playwright E2E tests
```

---

## Tests

### Unit tests

```bash
npm test
```

MSW intercepts all API calls — no backend required.

| File | Coverage |
|---|---|
| `LoginForm.test.tsx` | Field rendering, Zod validation, 401 error, successful submit |
| `ChatMessage.test.tsx` | Q&A rendering, route badge, SQL table shown/hidden |
| `SqlResultTable.test.tsx` | Parser edge cases, column count, empty result |

### E2E tests (Playwright)

Backend must be running on `http://localhost:8000`. Playwright starts the Vite dev server automatically.

```bash
npx playwright install chromium   # first run only
npm run test:e2e
```

| # | Scenario |
|---|---|
| 1 | Unauthenticated visit redirects to `/login` |
| 2 | Login with valid credentials lands on `/chat` |
| 3 | Profile panel shows username and role badge |
| 4 | Invalid credentials show error message |
| 5 | Sending a chat message shows an answer |
| 6 | SQL analytical question renders a data table |
| 7 | Logout redirects to `/login`; `/chat` then redirects back |

---

## Production Build

```bash
npm run build
```

Output goes to `dist/`. Serve it with any static file server and point all routes to `index.html` for SPA routing to work.
