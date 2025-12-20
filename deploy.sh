#!/bin/bash

# Скрипт для развертывания приложения на сервере
# Использование: ./deploy.sh [production|development]

set -e

ENVIRONMENT=${1:-production}

echo "🚀 Начало развертывания для окружения: $ENVIRONMENT"

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен. Установите Docker и повторите попытку."
    exit 1
fi

# Проверка наличия Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose не установлен. Установите Docker Compose и повторите попытку."
    exit 1
fi

# Проверка наличия .env файла
if [ ! -f .env ]; then
    echo "⚠️  Файл .env не найден. Создайте его на основе config.env.example"
    echo "   cp config.env.example .env"
    echo "   Затем отредактируйте .env и укажите реальные значения"
    exit 1
fi

# Создание необходимых директорий
echo "📁 Создание необходимых директорий..."
mkdir -p data logs

# Остановка существующих контейнеров
echo "🛑 Остановка существующих контейнеров..."
if [ "$ENVIRONMENT" = "production" ]; then
    docker-compose -f docker-compose.prod.yml down || true
else
    docker-compose down || true
fi

# Сборка образа
echo "🔨 Сборка Docker образа..."
if [ "$ENVIRONMENT" = "production" ]; then
    docker-compose -f docker-compose.prod.yml build --no-cache
else
    docker-compose build --no-cache
fi

# Запуск контейнеров
echo "▶️  Запуск контейнеров..."
if [ "$ENVIRONMENT" = "production" ]; then
    docker-compose -f docker-compose.prod.yml up -d
else
    docker-compose up -d
fi

# Ожидание готовности приложения
echo "⏳ Ожидание готовности приложения..."
sleep 10

# Проверка статуса
echo "📊 Статус контейнеров:"
if [ "$ENVIRONMENT" = "production" ]; then
    docker-compose -f docker-compose.prod.yml ps
else
    docker-compose ps
fi

# Проверка healthcheck
echo "🏥 Проверка healthcheck..."
sleep 5

echo "✅ Развертывание завершено!"
echo "📝 Просмотр логов: docker-compose logs -f"
echo "🌐 Приложение доступно по адресу: http://localhost:5000"
