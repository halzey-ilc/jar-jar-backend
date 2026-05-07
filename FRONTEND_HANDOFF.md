Ниже вставь файлы в корень проекта:

```txt
C:\Users\abdyl\jarjar-backend
```

---

# 1. `README.md`

````md
# jarjar Backend

Backend API for **jarjar** — event marketplace platform for Kyrgyzstan.

Logic reference: Bridebook, adapted for Kyrgyzstan.

## Tech Stack

```txt
Python
Django
Django REST Framework
PostgreSQL
Redis
Celery
JWT
Google Auth
SMS OTP skeleton
Swagger/OpenAPI
Docker
Nginx later
````

## Current Local API

When backend is running locally:

```txt
http://127.0.0.1:8000/api/v1
```

Swagger:

```txt
http://127.0.0.1:8000/api/docs/
```

Admin:

```txt
http://127.0.0.1:8000/admin/
```

Health:

```txt
http://127.0.0.1:8000/api/v1/health/
```

Readiness:

```txt
http://127.0.0.1:8000/api/v1/ready/
```

## Current Public Dev API via ngrok

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/v1
```

Swagger:

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/docs/
```

Admin:

```txt
https://nephew-scientist-bully.ngrok-free.dev/admin/
```

Health:

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/v1/health/
```

Readiness:

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/v1/ready/
```

Important header for ngrok:

```txt
ngrok-skip-browser-warning: true
```

## Project Structure

```txt
config/
  settings/
    base.py
    local.py
    production.py
  urls.py
  celery.py
  asgi.py
  wsgi.py

apps/
  users/
  authentication/
  catalog/
  vendors/
  leads/
  favorites/
  reviews/
  planner/
  mediafiles/
  notifications/
  analytics/
  common/
```

## Main Apps

```txt
users             Custom User, roles, profile
authentication    SMS OTP, Google Login, JWT
catalog           Cities, categories
vendors           Vendors, services, moderation, dashboard
leads             WhatsApp leads
favorites         Favorite vendors
reviews           Reviews, moderation, rating recalculation
planner           Event plan, checklist, budget, guests, timeline
mediafiles        Media upload and moderation
notifications     In-app notifications
analytics         EventLog and admin analytics
common            Pagination, errors, healthcheck, redis
```

## Roles

```txt
client
vendor
admin
```

## Vendor Statuses

```txt
draft
pending_moderation
active
rejected
blocked
```

## Lead Statuses

```txt
new
in_progress
completed
cancelled
spam
```

## Review Statuses

```txt
pending
approved
rejected
hidden
```

## Local Docker Run

Create `.env.docker` from example:

```powershell
copy .env.docker.example .env.docker
```

Run:

```powershell
docker compose --env-file .env.docker up --build
```

In another PowerShell:

```powershell
docker compose --env-file .env.docker exec web python manage.py seed_demo_vendors
```

Check:

```powershell
curl.exe http://127.0.0.1:8000/api/v1/health/
curl.exe http://127.0.0.1:8000/api/v1/ready/
curl.exe http://127.0.0.1:8000/api/v1/vendors/
```

## Create Superuser

```powershell
docker compose --env-file .env.docker exec web python manage.py createsuperuser
```

## Seed Demo Vendors

```powershell
docker compose --env-file .env.docker exec web python manage.py seed_demo_vendors
```

## Run Tests

```powershell
docker compose --env-file .env.docker exec web python manage.py test
```

Specific app:

```powershell
docker compose --env-file .env.docker exec web python manage.py test apps.authentication
docker compose --env-file .env.docker exec web python manage.py test apps.vendors
docker compose --env-file .env.docker exec web python manage.py test apps.leads
```

## Celery / Redis Check

```powershell
curl.exe http://127.0.0.1:8000/api/v1/ready/
```

Expected:

```json
{
  "status": "ok",
  "database": true,
  "redis": true
}
```

Celery task check:

```powershell
docker compose --env-file .env.docker exec web python manage.py shell -c "from apps.common.tasks import celery_healthcheck; r=celery_healthcheck.delay(); print(r.get(timeout=10))"
```

Expected:

```txt
{'status': 'ok', 'redis': True}
```

## Run ngrok Tunnel

Backend must already be running on:

```txt
http://127.0.0.1:8000
```

Start ngrok:

```powershell
ngrok http 8000
```

Current dev URL:

```txt
https://nephew-scientist-bully.ngrok-free.dev
```

Do not close the terminal with ngrok. If it is closed, public API stops working.

## Frontend Handoff

See:

```txt
FRONTEND_HANDOFF.md
```

## Security Notes

Do not commit:

```txt
.env
.env.docker
.env.staging
.env.production
db.sqlite3
media/
staticfiles/
```

If ngrok token was exposed, regenerate it in ngrok dashboard and run:

```powershell
ngrok config add-authtoken NEW_TOKEN
```

````

---

# 2. `FRONTEND_HANDOFF.md`

```md
# jarjar Frontend API Handoff

## API Base URL

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/v1
````

## Swagger

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/docs/
```

## Admin

```txt
https://nephew-scientist-bully.ngrok-free.dev/admin/
```

## Health

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/v1/health/
```

## Readiness

```txt
https://nephew-scientist-bully.ngrok-free.dev/api/v1/ready/
```

## Required ngrok Header

Add this header to frontend requests:

```txt
ngrok-skip-browser-warning: true
```

Example:

```ts
const API_BASE_URL = "https://nephew-scientist-bully.ngrok-free.dev/api/v1";

export async function apiFetch(path: string, options: RequestInit = {}) {
  return fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "ngrok-skip-browser-warning": "true",
      ...(options.headers || {}),
    },
  });
}
```

## Demo Auth

```txt
phone: +996700111222
OTP debug: enabled
```

## Auth

### Request OTP

```http
POST /auth/otp/request/
```

Body:

```json
{
  "phone": "+996700111222",
  "purpose": "login"
}
```

### Verify OTP

```http
POST /auth/otp/verify/
```

Body:

```json
{
  "phone": "+996700111222",
  "code": "DEBUG_CODE",
  "purpose": "login"
}
```

Response:

```json
{
  "user": {},
  "tokens": {
    "access": "...",
    "refresh": "..."
  }
}
```

Use access token:

```txt
Authorization: Bearer ACCESS_TOKEN
```

## Public Endpoints

```txt
GET /health/
GET /ready/

GET /catalog/cities/
GET /catalog/categories/

GET /vendors/
GET /vendors/?city=bishkek
GET /vendors/?category=banquet-halls
GET /vendors/?city=bishkek&category=banquet-halls
GET /vendors/{slug}/

GET /reviews/vendors/{vendor_slug}/
GET /mediafiles/vendors/{vendor_slug}/
```

## Client Endpoints

```txt
GET /users/me/
PATCH /users/me/

GET /favorites/
POST /favorites/
DELETE /favorites/{vendor_id}/

POST /reviews/

GET /planner/plans/
POST /planner/plans/
GET /planner/plans/{plan_id}/
PATCH /planner/plans/{plan_id}/
DELETE /planner/plans/{plan_id}/
```

## Vendor Dashboard Endpoints

```txt
GET /vendors/dashboard/summary/

GET /vendors/me/
POST /vendors/me/
GET /vendors/me/{vendor_id}/
PATCH /vendors/me/{vendor_id}/

GET /vendors/me/{vendor_id}/services/
POST /vendors/me/{vendor_id}/services/

GET /vendors/services/{service_id}/
PATCH /vendors/services/{service_id}/
DELETE /vendors/services/{service_id}/

GET /leads/me/
GET /leads/me/{lead_id}/
PATCH /leads/me/{lead_id}/
```

## WhatsApp Lead

```http
POST /leads/whatsapp/
```

Body:

```json
{
  "vendor_id": "VENDOR_UUID",
  "client_name": "Нурмухаммед",
  "client_phone": "+996700123456",
  "event_date": "2026-08-20",
  "guests_count": 150,
  "message": "Здравствуйте, хочу узнать цену."
}
```

Response:

```json
{
  "id": "LEAD_UUID",
  "status": "new",
  "whatsapp_redirect_url": "https://wa.me/...",
  "created_at": "..."
}
```

Frontend should open:

```txt
whatsapp_redirect_url
```

## Notifications

```txt
GET /notifications/
GET /notifications/unread-count/
PATCH /notifications/{notification_id}/read/
POST /notifications/read-all/
```

## Pagination Format

```json
{
  "count": 5,
  "page": 1,
  "page_size": 20,
  "total_pages": 1,
  "next": null,
  "previous": null,
  "results": []
}
```

## Error Format

```json
{
  "success": false,
  "error": {
    "code": "validation_error",
    "detail": {}
  }
}
```

## Demo Vendors

```txt
Royal Palace Hall
Ala-Too Wedding Hall
Тамада Эрмек
Focus KG Studio
Bloom Decor
```

## Important

The ngrok URL works only while:

```txt
1. Docker backend is running
2. ngrok terminal is open
```

If ngrok restarts, URL may change.

````

---

# 3. `.env.docker.example`

```env
DJANGO_SETTINGS_MODULE=config.settings.production

SECRET_KEY=change-me-super-secret-production-key
DEBUG=False

ALLOWED_HOSTS=127.0.0.1,localhost,0.0.0.0,.ngrok-free.dev,.trycloudflare.com
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000,https://nephew-scientist-bully.ngrok-free.dev
CORS_ALLOWED_ORIGINS=http://127.0.0.1:3000,http://localhost:3000,https://nephew-scientist-bully.ngrok-free.dev

POSTGRES_DB=jarjar
POSTGRES_USER=jarjar_user
POSTGRES_PASSWORD=change-me-postgres-password
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_CONN_MAX_AGE=60

REDIS_URL=redis://redis:6379/0

JWT_ACCESS_MINUTES=30
JWT_REFRESH_DAYS=14

GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_IDS=

OTP_CODE_LENGTH=6
OTP_TTL_SECONDS=300
OTP_MAX_VERIFY_ATTEMPTS=5
OTP_RESEND_COOLDOWN_SECONDS=60
OTP_MAX_REQUESTS_PER_HOUR=5
OTP_DEBUG_RETURN_CODE=True

SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
````

---

# 4. `.gitignore`

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# Virtual env
.venv/
venv/
env/

# Django
*.log
local_settings.py
db.sqlite3
*.sqlite3
media/
staticfiles/

# Env
.env
.env.local
.env.docker
.env.staging
.env.production

# Docker
docker-compose.override.yml

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Tests/cache
.pytest_cache/
.coverage
htmlcov/
.mypy_cache/
.ruff_cache/
```

---

# 5. Команды GitHub

```powershell
cd C:\Users\abdyl\jarjar-backend

git init
git add .
git commit -m "Prepare jarjar backend for frontend integration"
```

Если GitHub repository уже создан:

```powershell
git remote add origin YOUR_GITHUB_REPO_URL
git branch -M main
git push -u origin main
```

Если remote уже есть:

```powershell
git push
```

---

# 6. Важно перед push

Проверь, что `.env.docker` не попадёт в GitHub:

```powershell
git status
```

Если увидишь `.env.docker` в staged files, убери:

```powershell
git rm --cached .env.docker
```

Потом:

```powershell
git add .gitignore README.md FRONTEND_HANDOFF.md .env.docker.example
git commit -m "Add frontend API handoff docs"
git push
```
