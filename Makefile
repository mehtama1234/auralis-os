.PHONY: dev-api dev-web build-web test-backend test-sdk test-python-sdk test-cli verify-labs verify-all smoke-prod publish-studio export-openapi

dev-api:
	cd services/api-bff && uvicorn app.main:app --reload --port 8000

dev-web:
	cd apps/web && npm run dev

build-web:
	cd apps/web && npm run build

publish-studio:
	python3 scripts/export_web_snapshot.py
	cd apps/web && npm run build
	rm -rf publish/studio
	mkdir -p publish/studio
	cp -r apps/web/dist/. publish/studio/

export-openapi:
	python3 scripts/export_openapi.py

test-backend:
	python3 -m pytest packages/eval-sdk/tests services/api-bff/tests -v

test-sdk:
	cd packages/auralis-sdk/ts && npm test

test-python-sdk:
	python3 -m pytest packages/auralis-sdk/python/tests -v

test-cli:
	python3 -m pytest packages/auralis-cli/tests -v

verify-labs:
	python3 labs/run_all_labs.py

smoke-prod:
	python3 scripts/smoke_production_stack.py

verify-all: verify-labs test-backend test-sdk test-python-sdk test-cli
