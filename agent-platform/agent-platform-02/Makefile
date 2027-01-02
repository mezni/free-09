.PHONY: api portal test
api:
	cd apps/api && uv run uvicorn agent_platform.main:app --reload --app-dir src
portal:
	cd apps/portal && npm run dev
test:
	cd apps/api && uv run --extra dev pytest
