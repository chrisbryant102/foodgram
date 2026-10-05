# Фудграм

[![Foodgram workflow](https://github.com/chrisbryant102/foodgram/actions/workflows/main.yml/badge.svg)](https://github.com/chrisbryant102/foodgram/actions/workflows/main.yml)

Адрес сайта: https://foodgramrysaev.duckdns.org

«Фудграм» — сайт, на котором пользователи публикуют свои рецепты, добавляют
чужие рецепты в избранное и подписываются на других авторов. Зарегистрированным
пользователям доступен сервис «Список покупок»: он позволяет собрать продукты
для выбранных рецептов и скачать их одним файлом с суммированным количеством.

- [Сайт проекта](https://foodgramrysaev.duckdns.org)
- [Админка](https://foodgramrysaev.duckdns.org/admin/)
- [Документация API](https://foodgramrysaev.duckdns.org/api/docs/)

## Возможности

- регистрация и авторизация по токену;
- создание, редактирование и удаление рецептов с картинкой, тегами и продуктами;
- фильтрация рецептов по тегам, автору, избранному и списку покупок;
- подписки на авторов;
- избранное;
- список покупок с выгрузкой в файл `.txt`;
- короткие ссылки на рецепты;
- загрузка и удаление аватара пользователя;
- админ-зона с поиском и фильтрацией.

## Технологии

- Python 3.12
- Django 6.1
- Django REST Framework
- Djoser (аутентификация по токенам)
- django-filter
- PostgreSQL
- Gunicorn
- Nginx
- Docker, Docker Compose
- React (фронтенд)

## Как запустить проект локально (без Docker)

1. Клонировать репозиторий и перейти в папку бэкенда:

   ```bash
   git clone https://github.com/chrisbryant102/foodgram.git
   cd foodgram/backend
   ```

2. Создать и активировать виртуальное окружение, установить зависимости:

   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows (Git Bash)
   # source venv/bin/activate    # Linux / macOS
   pip install -r requirements.txt
   ```

3. Создать в папке `backend` файл `.env`:

   ```
   SECRET_KEY=любой-секретный-ключ
   USE_SQLITE=True
   ```

   Строка `USE_SQLITE=True` включает SQLite для локальной разработки.
   Без неё проект использует PostgreSQL.

4. Выполнить миграции, загрузить продукты и теги, создать суперпользователя:

   ```bash
   python manage.py migrate
   python manage.py load_ingredients
   python manage.py load_tags
   python manage.py createsuperuser
   ```

5. Запустить сервер разработки:

   ```bash
   python manage.py runserver
   ```

После запуска доступны [API](http://127.0.0.1:8000/api/) и
[админка](http://127.0.0.1:8000/admin/).

## Как развернуть проект на сервере

1. Установить на сервер Docker и Docker Compose.

2. Создать на сервере папку `foodgram` и скопировать в неё файл
   `docker-compose.production.yml` из корня репозитория.

3. Создать в папке `foodgram` файл `.env`:

   ```
   POSTGRES_USER=foodgram_user
   POSTGRES_PASSWORD=надёжный-пароль
   SECRET_KEY=секретный-ключ-django
   ALLOWED_HOSTS=домен-сервера
   ```

4. Запустить контейнеры:

   ```bash
   cd foodgram
   sudo docker compose -f docker-compose.production.yml up -d
   ```

   При запуске контейнера бэкенда автоматически выполняются миграции,
   сбор статики и загрузка продуктов и тегов.

5. Создать суперпользователя:

   ```bash
   sudo docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser
   ```

6. Настроить nginx сервера: проксировать запросы домена на порт 7000,
   передавая заголовки `Host` и `X-Forwarded-Proto`, и получить
   SSL-сертификат, например через `certbot --nginx`:

   ```
   location / {
       proxy_set_header Host $http_host;
       proxy_set_header X-Forwarded-Proto $scheme;
       proxy_pass http://127.0.0.1:7000;
   }
   ```

## Автор

Ильдус Рысаев — [Telegram](https://t.me/ildus_r),
[почта](mailto:e7328789@yandex.ru),
[GitHub](https://github.com/chrisbryant102)
