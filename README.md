# PortionBridge

Food & clothing surplus redistribution and disaster relief platform.

## Tech Stack
- **Frontend:** HTML5, CSS3, Tailwind CSS, Vanilla JavaScript (Leaflet GIS maps + Lucide icons)
- **Backend:** Python, Django, Django Channels (Daphne ASGI for real-time WebSockets, notifications & chat)
- **Database:** XAMPP MySQL (`portionbridge`)

## Folder Structure
```text
PortionBridge_web/
├── config/              # Django settings, URLs, ASGI, WSGI & PyMySQL setup
├── api/                 # REST API v1 (db helper, JWT/bcrypt auth, middleware, urls, views/)
├── realtime/            # WebSocket consumers, routing & real-time event emitter
├── templates/           # HTML5 app shell (index.html)
├── static/              # Frontend assets (css/, js/, img/)
├── media/               # Uploaded images (donations/, profiles/)
├── database/            # MySQL SQL scripts (main_schema.sql, triggers.sql, dummy_data.sql, migrations/)
├── .env                 # Local environment config (XAMPP MySQL)
├── .env.example         # Environment config template
├── .gitignore
├── manage.py            # Django CLI entry point
├── requirements.txt     # Python dependencies
├── setup_database.bat   # XAMPP MySQL schema & seed import script
└── START.bat            # One-click live server launcher (Daphne ASGI)
```

## Quick Start
1. Start **MySQL** in XAMPP Control Panel.
2. *(First time only)* Run `setup_database.bat` to create & seed the `portionbridge` database.
3. Double-click **`START.bat`** to start the live server (HTTP + WebSockets) on:
   - **App:** `http://localhost:8000`
   - **API:** `http://localhost:8000/api/v1`
   - **WebSockets:** `ws://localhost:8000/ws/app` & `ws://localhost:8000/ws/public`

## Environment Setup (if setting up on a new machine)
```powershell
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and update your XAMPP MySQL credentials if needed.
