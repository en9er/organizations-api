# Organizations API Service (DDD)

Мини-сервис для поиска организаций по различным критериям DDD-архитектуре.

## Требования

- Python 3.12
- Poetry
- Docker и Docker Compose (опционально)
- Make

## Установка и запуск

### Локальная установка

```bash
# Клонировать репозиторий
git clone https://github.com/en9er/organizations-api.git
cd organizations-api

# Установить зависимости через Poetry
make install

# Запустить сервис
make run
```

### Запуск через Docker

```bash
# Собрать и запустить контейнеры
make docker-build
make docker-up

# Или запустить в фоновом режиме
make docker-up-daemon
```

## Разработка

### Генерация тестовых данных

```bash
# Сгенерировать тестовые данные
make generate-test-data
```

### Проверка кода

В проекте настроены pre-commit хуки для автоматической проверки кода при коммите:

- ruff - проверка стиля и автоисправление
- ruff format - форматирование кода
- isort - сортировка импортов

Запуск проверок вручную:

```bash
make lint
```

### Очистка

Для очистки базы данных:

```bash
make clear-test-data
```

## Доступные команды Make

Полный список команд можно посмотреть выполнив:

```bash
make help
```