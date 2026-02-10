FROM python:3.10-slim
WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY . .

# Открываем порт для API
EXPOSE 8000

# Запускаем скрипт-менеджер
CMD ["./entrypoint.sh"]
