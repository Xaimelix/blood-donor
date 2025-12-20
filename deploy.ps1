# Скрипт для развертывания приложения на сервере (PowerShell)
# Использование: .\deploy.ps1 [production|development]

param(
    [string]$Environment = "production"
)

$ErrorActionPreference = "Stop"

Write-Host "🚀 Начало развертывания для окружения: $Environment" -ForegroundColor Green

# Проверка наличия Docker
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker не установлен. Установите Docker и повторите попытку." -ForegroundColor Red
    exit 1
}

# Проверка наличия Docker Compose
if (-not (Get-Command docker-compose -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker Compose не установлен. Установите Docker Compose и повторите попытку." -ForegroundColor Red
    exit 1
}

# Проверка наличия .env файла
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  Файл .env не найден. Создайте его на основе config.env.example" -ForegroundColor Yellow
    Write-Host "   Copy-Item config.env.example .env" -ForegroundColor Yellow
    Write-Host "   Затем отредактируйте .env и укажите реальные значения" -ForegroundColor Yellow
    exit 1
}

# Создание необходимых директорий
Write-Host "📁 Создание необходимых директорий..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path "data" | Out-Null
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# Остановка существующих контейнеров
Write-Host "🛑 Остановка существующих контейнеров..." -ForegroundColor Yellow
if ($Environment -eq "production") {
    docker-compose -f docker-compose.prod.yml down 2>&1 | Out-Null
} else {
    docker-compose down 2>&1 | Out-Null
}

# Сборка образа
Write-Host "🔨 Сборка Docker образа..." -ForegroundColor Cyan
if ($Environment -eq "production") {
    docker-compose -f docker-compose.prod.yml build --no-cache
} else {
    docker-compose build --no-cache
}

# Запуск контейнеров
Write-Host "▶️  Запуск контейнеров..." -ForegroundColor Cyan
if ($Environment -eq "production") {
    docker-compose -f docker-compose.prod.yml up -d
} else {
    docker-compose up -d
}

# Ожидание готовности приложения
Write-Host "⏳ Ожидание готовности приложения..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Проверка статуса
Write-Host "📊 Статус контейнеров:" -ForegroundColor Cyan
if ($Environment -eq "production") {
    docker-compose -f docker-compose.prod.yml ps
} else {
    docker-compose ps
}

# Проверка healthcheck
Write-Host "🏥 Проверка healthcheck..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Write-Host "✅ Развертывание завершено!" -ForegroundColor Green
Write-Host "📝 Просмотр логов: docker-compose logs -f" -ForegroundColor Cyan
Write-Host "🌐 Приложение доступно по адресу: http://localhost:5000" -ForegroundColor Cyan
