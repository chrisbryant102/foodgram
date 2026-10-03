FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["sh", "-c", "python manage.py migrate && python manage.py collectstatic --noinput && python manage.py load_ingredients && python manage.py load_tags && gunicorn --bind 0.0.0.0:8000 foodgram_backend.wsgi"]
