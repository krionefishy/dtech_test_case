### Запуск проекта

#### Вариант 1: С использованием Docker Compose

1. Убедитесь, что установлены Docker и Docker Compose.
2. Склонируйте репозиторий:
   ```bash
   git clone <ссылка_на_репозиторий>
   cd testovoe_dtech
   ```
3. Создайте файл `.env` в корне проекта со следующим содержимым:
   ```
   DB_NAME=testovoe_db
   DB_USER=testovoe
   DB_PASSWORD=123456
   SECRET_KEY=gfdmhghif38yrf9ew0jkf32
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

4. Заполнить файл config.yaml:
   ```
   database:
     host: db 
     port: 5432
     user: testovoe
     password: 123456
     database: test 
   
   logging:
     level: INFO
   
   jwt:
     secret_key: gfdmhghif38yrf9ew0jkf32
   ```
5. Запустите сервисы:
   ```bash
   docker-compose up --build
   ```

Приложение будет доступно на `http://localhost:8000`, документация — на `http://localhost:8000/docs`.

#### Вариант 2: Без использования Docker

1. Убедитесь, что установлен Python 3.12 и PostgreSQL.
2. Склонируйте репозиторий:
   ```bash
   git clone <ссылка_на_репозиторий>
   cd testovoe_dtech
   ```
3. Создайте и активируйте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # или
   venv\Scripts\activate     # Windows
   ```
4. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
5. Запустите PostgreSQL и создайте базу данных:
   ```sql
   CREATE USER testovoe WITH PASSWORD '123456';
   CREATE DATABASE testovoe_db OWNER testovoe;
   ```
6. Примените миграции:
   ```bash
   alembic upgrade head
   ```
7. Запустите приложение:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

Приложение будет доступно на `http://localhost:8000`, документация — на `http://localhost:8000/docs`.

#### Учётные данные по умолчанию

- **Пользователь**:  
  Email: `user@example.com`  
  Пароль: `user123`

- **Администратор**:  
  Email: `admin@example.com`  
  Пароль: `admin123`
