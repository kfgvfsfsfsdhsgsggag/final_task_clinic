# Clinic API

Учебный REST API для записи к врачу. В проекте используются FastAPI, PostgreSQL, Alembic и MinIO. Используйте только вымышленные данные.

## Запуск

Скопируйте настройки командой `cp .env.example .env`. Укажите почту администратора, пароли и секрет JWT. Запустите `docker compose up -d --build`. Структура БД, администратор и бакет для PDF создаются автоматически. В контейнере зависимости устанавливаются через pip в venv.

Swagger — http://localhost:8010/docs

## Пример работы

Войдите через `POST /api/auth/login` с данными администратора из `.env`. Вставьте `access_token` в Authorize. Создайте врача через `POST /api/doctors`.

```json
{"name":"Alex Brown","specialty":"Dentistry","start_hour":9,"end_hour":18}
```

Зарегистрируйте пользователя через `POST /api/auth/register`. С его токеном создайте профиль через `POST /api/patients`.

```json
{"name":"Sam Green","birth_date":"2000-05-01"}
```

Для `POST /api/appointments` подставьте идентификаторы врача и пациента и будущую дату. Приём длится 30 минут. Расписание действует ежедневно по московскому времени.

```json
{"patient_id":1,"doctor_id":1,"starts_at":"2030-05-20T10:30:00+03:00"}
```

История болезни доступна через `GET /api/records?patient_id=1`. Администратор добавляет записи и загружает результаты анализов через `POST /api/records/{id}/pdf`. Пациент видит только свои данные. Справочник лекарств использует openFDA, пример запроса `GET /api/drugs?name=aspirin`.
