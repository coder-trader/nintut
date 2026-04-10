PYTHON := uv run python
MANAGE := $(PYTHON) manage.py
HOST ?= 127.0.0.1
PORT ?= 8000

.PHONY: help install migrate makemigrations run shell test lint format check

help:
	@echo "Available targets:"
	@echo "  make install         - Sync dependencies with uv"
	@echo "  make migrate         - Apply Django migrations"
	@echo "  make makemigrations  - Create Django migrations"
	@echo "  make run             - Start the Django development server"
	@echo "  make shell           - Open the Django shell"
	@echo "  make test            - Run Django tests"
	@echo "  make lint            - Run Ruff lint checks"
	@echo "  make format          - Format code with Ruff"
	@echo "  make check           - Run lint checks and tests"

install:
	uv sync

migrate:
	$(MANAGE) migrate

makemigrations:
	$(MANAGE) makemigrations

run:
	$(MANAGE) runserver $(HOST):$(PORT)

shell:
	$(MANAGE) shell

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run ruff format .

check: lint test
