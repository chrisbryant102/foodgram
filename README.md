# Фудграм

«Фудграм» — сайт, на котором пользователи публикуют свои рецепты, добавляют
чужие рецепты в избранное и подписываются на других авторов. Зарегистрированным
пользователям доступен сервис «Список покупок»: он позволяет собрать продукты
для выбранных рецептов и скачать их одним файлом с суммированным количеством.

Проект доступен по адресу: **http://158.160.162.228**

Документация API: **http://158.160.162.228/api/docs/**

## Возможности

- регистрация и авторизация по токену;
- создание, редактирование и удаление рецептов с картинкой, тегами и ингредиентами;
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
- GitHub Actions (CI/CD)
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
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   USE_SQLITE=True
   ```

4. Выполнить миграции, загрузить ингредиенты и создать суперпользователя:

   ```bash
   python manage.py migrate
   python manage.py load_ingredients
   python manage.py createsuperuser
   ```

5. Запустить сервер разработки:

   ```bash
   python manage.py runserver
   ```

API будет доступно по адресу http://127.0.0.1:8000/api/, админка — по адресу
http://127.0.0.1:8000/admin/.

## Как развернуть проект на сервере

1. Установить на сервер Docker и Docker Compose.

2. Создать на сервере папку `foodgram` и файл `.env` в ней:

   ```
   POSTGRES_DB=foodgram
   POSTGRES_USER=foodgram_user
   POSTGRES_PASSWORD=надёжный-пароль
   DB_HOST=db
   DB_PORT=5432
   SECRET_KEY=секретный-ключ-django
   DEBUG=False
   ALLOWED_HOSTS=IP-сервера,домен
   CSRF_TRUSTED_ORIGINS=http://IP-сервера
   ```

3. Добавить в настройках репозитория GitHub (Settings → Secrets and variables →
   Actions) секреты:

   | Секрет | Значение |
   |---|---|
   | `DOCKER_USERNAME` | логин Docker Hub |
   | `DOCKER_PASSWORD` | токен доступа Docker Hub |
   | `HOST` | IP-адрес сервера |
   | `USER` | имя пользователя на сервере |
   | `SSH_KEY` | приватный SSH-ключ |
   | `SSH_PASSPHRASE` | пароль от ключа (если есть) |

4. Выполнить `git push` в ветку `main`. GitHub Actions соберёт образы
   бэкенда, фронтенда и nginx, загрузит их в Docker Hub и перезапустит
   контейнеры на сервере.

5. Создать суперпользователя на сервере:

   ```bash
   cd foodgram
   sudo docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser
   ```

Миграции, сбор статики и загрузка ингредиентов выполняются автоматически
при запуске контейнера бэкенда.

Контейнеры nginx проекта слушают порт 7000, внешний nginx сервера
проксирует на него запросы с порта 80.

## Автор

Рысаев Ильдус — [chrisbryant102](https://github.com/chrisbryant102)
