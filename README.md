# EduVerse

EduVerse is a **Django-based PWA** built for Roots Ivy College. It helps students and teachers manage schedules, appointments, events, and personalized academic assistance through an AI chatbot.

This repository contains the full backend, frontend templates, AI integration (ChromaDB + LLM), and deployment configuration for Railway.

---

## Features

- **Authentication & Profiles**
  - Student / Teacher registration and login
  - Profile management with uploaded profile images
  - Separate student and teacher home screens

- **Schedules & Subjects**
  - Semesters and subjects per semester
  - Student schedules (subjects linked to a semester)
  - Time slots and ongoing/upcoming lecture view on the home screen

- **Consultations & Appointments**
  - Teacher directory with search
  - Appointment booking with teachers and available time slots
  - Consultation history and status management (Pending / Accepted / Rejected)

- **Events**
  - View upcoming campus events
  - Admin can add/edit/delete events

- **Notifications**
  - General and personal notifications
  - Notification badge and dropdown on the home screen

- **AI Chatbot**
  - Uses ChromaDB as a vector store (files in `chroma_db/`)
  - Uses OpenRouter / LLM to answer questions based on college Q&A content

- **PWA & UI**
  - Mobile-friendly, app-like UI
  - PWA configuration (service worker, manifest, icons) so it can be installed on devices

- **Deployment Ready**
  - `Dockerfile`, `nixpacks.toml`, `railway.json`, and `start.sh` for Railway deployment

---

## Tech Stack

- **Backend:** Django 5
- **Database:**
  - Local: SQLite (default)
  - Production: PostgreSQL via `DATABASE_URL` (Railway)
- **AI:** ChromaDB, OpenRouter LLM (optional locally)
- **Frontend:** Django templates, Bootstrap, custom CSS/JS
- **PWA:** Service worker, manifest, icons
- **Deployment:** Docker + Railway + Gunicorn + Whitenoise

---

## Quick Start (Local Development)

For full details, see **`README_INSTALL.md`**. Short version:

```bash
# 1. Clone or unzip the project and cd into it
cd Avatar

# 2. Create and activate virtualenv
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Create .env (see README_INSTALL.md for full example)
# Minimum for local dev:
cat > .env << 'ENVEOF'
SECRET_KEY="local-dev-secret-key-change-me"
DEBUG="True"
ALLOWED_HOSTS="localhost,127.0.0.1"
RUN_IMPORT="true"
ADD_DUMMY_DATA="false"
ENVEOF

# 5. Run migrations
python manage.py migrate

# 6. (Optional) Import bundled data
python manage.py import_local_data

# 7. (Optional) Add dummy data (students, teachers, events, etc.)
python manage.py add_dummy_data

# 8. Create superuser for /admin
python manage.py createsuperuser

# 9. Run the dev server
python manage.py runserver
```

Then open:

- App: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`

---

## Production / Railway

The repo is already configured for deployment to **Railway** using Docker and Gunicorn.

- `Dockerfile` – builds the Django + Gunicorn image
- `start.sh` – runs migrations, collects static, imports data, then starts Gunicorn
- `railway.json` – Railway-specific config (builder, healthcheck, start command)
- `nixpacks.toml` – alternative Nixpacks configuration

Environment variables (examples):

```env
SECRET_KEY="your-production-secret-key"
DEBUG="False"
ALLOWED_HOSTS="eduverse-production-f89c.up.railway.app,*.railway.app,localhost,127.0.0.1"
DATABASE_URL="postgres://..."  # from Railway

# AI / Chatbot
OPENROUTER_API_KEY="sk-or-..."           # optional
AVATAR_LLM_MODEL="mistralai/devstral-2512:free"
AVATAR_EMBED_MODEL="nomic-embed-text"

# Data import / dummy data
RUN_IMPORT="true"      # auto-import from local_data_export.json on boot
ADD_DUMMY_DATA="false" # or true if you want extra test data
```

---

## Repo Structure (High Level)

```text
Avatar/
├── App/                     # Main Django app (models, views, templates, static)
├── Avatar/                 # Project settings and URLs
├── media/                  # User-uploaded media (profile images, etc.)
├── chroma_db/              # ChromaDB vector store files
├── staticfiles/            # Collected static files (production)
├── README_INSTALL.md       # Detailed local installation guide
├── requirements.txt        # Python dependencies
├── manage.py               # Django management script
└── Dockerfile, start.sh, railway.json, nixpacks.toml
```

---

## License / Usage

This project was built for educational and internal use. If you plan to reuse or extend it, coordinate with the original owner and update environment secrets (especially `SECRET_KEY` and API keys) before deploying.

---

For detailed step‑by‑step local setup, refer to **`README_INSTALL.md`**.
