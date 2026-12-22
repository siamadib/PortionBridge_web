# PortionBridge — Django Backend

PortionBridge rewritten as a **Django (server-rendered templates) + DRF-ready**
backend with a **zero-JavaScript** frontend (pure HTML + Tailwind CSS).

## Stack

- **Python 3.14 + Django 6.1**
- **MySQL 8.4** (existing `portionbridge` database — all tables reused, `managed=False` models)
- **PyMySQL** as the MySQL driver
- **Tailwind CSS v4** — pre-compiled to `static/css/app.css` (no CDN/JS)
- Django sessions for auth (login required for all app pages)

## Requirements

- Python 3.12+
- MySQL 8.x running (default config expects `127.0.0.1:3307`, db `portionbridge`, user `root`, no password — see `pb/settings.py` `DATABASES`)

## Setup

```bash
pip install -r requirements.txt   # if present, else: pip install django djangorestframework djangorestframework-simplejwt django-cors-headers channels pymysql
cd backend
python manage.py migrate          # creates django_session etc. (app tables already exist)
python manage.py runserver 8000
```

## Rebuild CSS after editing templates/CSS

```bash
cd backend/static/src
npx tailwindcss -i input.css -o ../css/app.css --minify
```

(`backend/node_modules` already contains the Tailwind CLI.)

## Project layout

```
backend/
├── pb/                  # Django project (settings, urls, asgi/wsgi)
├── core/
│   ├── models.py        # All DB tables mapped (managed=False → existing schema)
│   ├── constants.py     # Statuses, enums, relief config
│   ├── services/        # auth_service, public_data (business logic)
│   ├── views/           # auth, pages (dashboards), app (all features), decorators
│   ├── templatetags/    # icon/logo/avatar/file_url template tags
│   └── urls.py          # All routes
├── templates/           # Server-rendered HTML (landing, auth, dashboards, admin, relief…)
└── static/
    ├── css/app.css      # Compiled Tailwind output
    └── src/input.css    # Tailwind source + design tokens
```

## Notes

- **No JavaScript anywhere** — all interactions are plain HTML forms + server
  redirects. Live updates use page refresh.
- Passwords are stored as **bcrypt** hashes (compatible with the previous
  Node backend's `users.password` column).
- Email verification / password reset tokens are stored hashed; in `DEBUG`
  mode the raw link is shown on the pending pages (dev convenience — remove
  before production and wire an email backend).
- `channels` is installed but unused (no WebSocket frontend without JS).
- Uploads go to `backend/media/uploads/` (served at `/media/` in DEBUG).
