# EduVerse - Local Installation Guide

This guide will help you set up and run the EduVerse application on your local machine.

## Prerequisites

- **Python 3.11 or higher** (Python 3.13 recommended)
- **pip** (Python package manager)
- **Git** (optional, for version control)

## Step-by-Step Installation

### 1. Extract the Project

Unzip the project folder and navigate to it:

```bash
cd /path/to/Avatar
```

### 2. Create a Virtual Environment

Create and activate a Python virtual environment:

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt, indicating the virtual environment is active.

### 3. Install Dependencies

Install all required Python packages:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This may take a few minutes as it installs Django, ChromaDB, and other dependencies.

### 4. Create Environment Variables File

Create a `.env` file in the project root (`Avatar/` folder) with the following content:

```env
# Django Settings
SECRET_KEY="local-dev-secret-key-change-me-in-production"
DEBUG="True"
ALLOWED_HOSTS="localhost,127.0.0.1"

# Database (SQLite will be used by default if DATABASE_URL is not set)
# DATABASE_URL=""  # Leave empty for local SQLite

# AI / Chatbot Settings (Optional)
# Leave OPENROUTER_API_KEY empty if you don't want to use the chatbot
OPENROUTER_API_KEY=""
AVATAR_LLM_MODEL="mistralai/devstral-2512:free"
AVATAR_EMBED_MODEL="nomic-embed-text"
OLLAMA_BASE_URL=""

# Data Import Settings
RUN_IMPORT="true"          # Import data from local_data_export.json
ADD_DUMMY_DATA="false"     # Set to "true" to add dummy data for testing
```

**Note:** If you don't have an OpenRouter API key, leave `OPENROUTER_API_KEY` empty. The chatbot will not work, but the rest of the app will function normally.

### 5. Run Database Migrations

Set up the database schema:

```bash
python manage.py migrate
```

This creates a SQLite database file (`db.sqlite3`) in your project root.

### 6. Import Data (Optional but Recommended)

Import the bundled data from `local_data_export.json`:

```bash
python manage.py import_local_data
```

This will populate your local database with users, teachers, subjects, events, and other data.

### 7. Add Dummy Data (Optional)

If you want additional test data (dummy students, teachers, events, etc.):

```bash
python manage.py add_dummy_data
```

**Test Credentials (if you ran add_dummy_data):**
- **Students:** `student1` to `student10` (password: `password123`)
- **Teachers:** `sarah.ahmed`, `muhammad.ali`, `fatima.khan`, `hassan.raza`, `ayesha.malik` (password: `password123`)

### 8. Create a Superuser (Admin Account)

Create an admin account to access the Django admin panel:

```bash
python manage.py createsuperuser
```

Follow the prompts to set:
- Username
- Email (optional)
- Password

### 9. Collect Static Files

Collect all static files (CSS, JavaScript, images) for the app:

```bash
python manage.py collectstatic --noinput
```

### 10. Run the Development Server

Start the Django development server:

```bash
python manage.py runserver
```

You should see output like:
```
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

### 11. Access the Application

Open your web browser and navigate to:

- **Main App:** http://127.0.0.1:8000/
- **Admin Panel:** http://127.0.0.1:8000/admin/
- **Login Page:** http://127.0.0.1:8000/login/

## Troubleshooting

### Port Already in Use

If port 8000 is already in use, run the server on a different port:

```bash
python manage.py runserver 8080
```

Then access the app at `http://127.0.0.1:8080/`

### Import Errors

If you get import errors, make sure:
1. Your virtual environment is activated (`(venv)` should appear in your terminal)
2. All dependencies are installed: `pip install -r requirements.txt`

### Database Errors

If you encounter database errors:
1. Delete `db.sqlite3` (if it exists)
2. Run `python manage.py migrate` again

### Static Files Not Loading

If CSS/images don't load:
1. Run `python manage.py collectstatic --noinput`
2. Make sure `DEBUG=True` in your `.env` file

### Chatbot Not Working

The chatbot requires an OpenRouter API key. If you don't have one:
- Leave `OPENROUTER_API_KEY=""` in `.env`
- The chatbot page will still load but won't generate responses
- All other features will work normally

## Project Structure

```
Avatar/
├── App/                    # Main Django application
│   ├── models.py          # Database models
│   ├── views.py           # View functions
│   ├── templates/         # HTML templates
│   └── static/            # Static files (CSS, JS, images)
├── Avatar/                # Django project settings
│   ├── settings.py        # Main settings file
│   └── urls.py           # URL routing
├── media/                 # User-uploaded files (profile images, etc.)
├── chroma_db/            # ChromaDB vector database (for chatbot)
├── db.sqlite3            # SQLite database (created after migrations)
├── requirements.txt      # Python dependencies
├── manage.py            # Django management script
└── .env                 # Environment variables (create this)
```

## Common Commands

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Import data
python manage.py import_local_data

# Add dummy data
python manage.py add_dummy_data

# Update all emails to *.lhr@rootsivy.edu.pk (required format for students/teachers)
python manage.py update_emails
python manage.py update_emails --dry-run   # preview only

# Run development server
python manage.py runserver

# Collect static files
python manage.py collectstatic
```

## Features

- **User Authentication:** Student and Teacher registration/login
- **Appointment Booking:** Students can book consultations with teachers
- **Events:** View and manage college events
- **Schedule:** View class schedules and subjects
- **Chatbot:** AI-powered chatbot for academic assistance
- **Notifications:** Real-time notifications for users
- **Profile Management:** Upload profile images and update information

## Support

If you encounter any issues during installation, please check:
1. Python version is 3.11 or higher
2. Virtual environment is activated
3. All dependencies are installed
4. `.env` file is created with correct settings
5. Database migrations have been run

## Production: Update emails to *.lhr@rootsivy.edu.pk

After deploying, run once to migrate existing User and Teacher emails to the required format (`.lhr@rootsivy.edu.pk` must be present):

```bash
# With Railway CLI (from project root, after railway link)
railway run python manage.py update_emails

# Or from Railway Dashboard: Project → Settings → run a one-off command
# python manage.py update_emails
```

Use `--dry-run` first to preview changes.

## Notes

- The app uses SQLite by default for local development (no separate database server needed)
- Media files (uploaded images) are stored in the `media/` folder
- Static files are collected to `staticfiles/` folder
- The chatbot uses ChromaDB for vector storage (stored in `chroma_db/` folder)

---

**Happy coding! 🚀**
