.PHONY: help install run generate-test-data clear-test-data docker-build docker-up docker-down alembic-migrate alembic-upgrade alembic-downgrade lint

# Переменные
PYTHON = poetry run python
APP_PORT = 8000
APP_HOST = 0.0.0.0

help:
	@echo "Доступные команды:"
	@echo "  make install        		- Установка зависимостей"
	@echo "  make run            		- Запуск приложения"
	@echo "  make generate-test-data    - Генерация тестовых данных"
	@echo "  make clear-test-data       - Очистка базы данных"
	@echo "  make docker-build   		- Сборка Docker образа"
	@echo "  make docker-up      		- Запуск в Docker"
	@echo "  make docker-down    		- Остановка Docker контейнеров"
	@echo "  make alembic-migrate       - Генерация миграций"
	@echo "  make alembic-upgrade       - Применение миграций к бд"
	@echo "  make alembic-downgrade     - Удаление последней миграции из бд"
	@echo "  make lint           		- Проверка кода"

install:
	poetry install --no-root

run:
	poetry run uvicorn src.web.main:app --host $(APP_HOST) --port $(APP_PORT) --reload

docker-build:
	docker compose build

docker-up:
	docker compose up

docker-up-daemon:
	docker compose up -d

docker-down:
	docker compose down

lint:
	poetry run ruff check . --fix
	poetry run ruff format .
	poetry run isort .


alembic-migrate:
	alembic revision --autogenerate -m "$name"

alembic-upgrade:
	alembic upgrade head

alembic-downgrade:
	alembic downgrade -1

generate-test-data:
	$(PYTHON) -m src.infrastructure.db.fixtures.generate_test_data generate

clear-test-data:
	$(PYTHON) -m src.infrastructure.db.fixtures.generate_test_data clear

.DEFAULT_GOAL := help 