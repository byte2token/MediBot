.PHONY: install dev-backend dev-frontend

install:
	cd backend && uv sync --all-groups
	cd frontend && pnpm install

dev-backend:
	$(MAKE) -C backend dev

dev-frontend:
	cd frontend && pnpm dev
