# Student Management System

A beginner-friendly Django application for administrators to manage student records.

## Features

- Django built-in authentication with admin-created accounts
- Student create, list, detail, update, and delete workflows
- Search by student name or roll number
- Server-side email, unique roll-number, and Indian mobile-number validation
- Django Admin integration
- Responsive templates styled with Bootstrap 5
- SQLite database through Django ORM

## Requirements

- Python
- Django 6.1.4

## Setup on Windows PowerShell

Run these commands from the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

If PowerShell blocks environment activation, allow it for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open `http://127.0.0.1:8000/dashboard/` for the dashboard or `http://127.0.0.1:8000/admin/` for Django Admin. A superuser can create regular application accounts under **Users** in Admin. Those accounts can sign in at `/login/`; public sign-up is disabled.

## Phone number rule

Student phone numbers must match `^[6-9][0-9]{9}$`: exactly 10 ASCII digits, starting with 6, 7, 8, or 9. Validation runs in the model and ModelForm, not only in the browser.

## Tests

Run the application tests and verify migration consistency:

```powershell
python manage.py test students
python manage.py makemigrations --check --dry-run
```

## Vercel deployment

Vercel's serverless filesystem is not persistent, so SQLite cannot be used there.
Provision a managed PostgreSQL database and add its connection URL as
`DATABASE_URL` in the Vercel project's environment variables for Production and
Preview. Also set a private `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=False`.

Run migrations against that same database before using the deployed app:

```powershell
$env:DATABASE_URL = "your managed PostgreSQL connection URL"
python manage.py migrate
```

## Project structure

```text
.
|-- config/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- students/
|   |-- migrations/
|   |-- static/students/css/styles.css
|   |-- templates/
|   |   |-- base.html
|   |   |-- registration/login.html
|   |   `-- students/
|   |       |-- dashboard.html
|   |       |-- student_confirm_delete.html
|   |       |-- student_detail.html
|   |       `-- student_form.html
|   |-- admin.py
|   |-- apps.py
|   |-- forms.py
|   |-- models.py
|   |-- tests.py
|   |-- urls.py
|   `-- views.py
|-- .gitignore
|-- manage.py
`-- requirements.txt
```

`config` contains project-wide settings and routing. `students` contains the student-management feature, including its model, forms, views, templates, static CSS, admin setup, and tests. The local `db.sqlite3` and `.venv/` are intentionally excluded from Git.

## Security note

The included settings are for local learning and development (`DEBUG=True`). Before deployment, configure a private `DJANGO_SECRET_KEY`, disable debug mode, and set appropriate allowed hosts and production security settings. Never commit production credentials or the local SQLite database.

## Resume summary

Built a responsive student administration system with Django authentication, ORM-backed CRUD, search, validated ModelForms, database uniqueness constraints, CSRF-protected deletion, and Django Admin.
# Student-Mnagement-Systemmmm
