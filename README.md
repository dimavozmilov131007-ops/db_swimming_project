Итак, инструкция по запуску:
1) В PGadmin запустить локальный сервер, создать новую БД
2) Склонировать репозиторий через git clone
3) Открыть папку в VScode
4) Создать виртуальное окружение python -m venv venv и запустить его source venv/Scripts/activate
5) Установить зависимости из requirmenys.txt через pip install -r requirments.txt
6) Дублировать файл .env.example и переименовать в .env
7) Поменять данные в этом файле:
   ```env
   SECRET_KEY=change-me   (получить через терминал python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
  DEBUG=True
  ALLOWED_HOSTS=127.0.0.1,localhost
  
  DB_NAME=swim_competitions   (название твоей БД)
  DB_USER=postgres
  DB_PASSWORD=change-me       (пароль пользователя postgres)
  DB_HOST=127.0.0.1
  DB_PORT=5432
  ```
8) Ввести команды:
  python manage.py makemigrations
  python manage.py migrate
  python manage.py createsuperuser  (создание организатора)
  python manage.py runserver
