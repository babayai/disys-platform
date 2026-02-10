# Используем легкий Python 3.11
FROM python:3.11-slim

# Устанавливаем рабочую папку внутри контейнера
WORKDIR /app

# Сначала копируем зависимости (для кэширования Docker слоев)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код проекта
COPY . .

# Создаем папку data для базы данных
RUN mkdir -p /app/data

# Открываем порт 8000
EXPOSE 8000

# Команда запуска
CMD ["python", "main.py"]