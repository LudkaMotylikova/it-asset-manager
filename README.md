
# IT Asset Manager

## Overview

IT Asset Manager is a web-based application designed
to manage company IT equipment, employee assignments,
and asset valuation.

## Version

1.0.0 - Minimum Viable Product (MVP)

## Features

- Employee management
- IT asset management
- Asset assignment and release
- Automatic asset valuation
- Dynamic asset search
- Asset management dashboard
- Django administration
- Automated testing

## Technology Stack

- Python
- Django
- SQLite
- HTML
- HTMX
- UnoCSS

## Architecture

The application follows Django's
Model-View-Template (MVT) architecture.

Object-oriented programming principles and design
patterns are used to implement business logic.

### Design Patterns

- Strategy Pattern
- Factory Pattern

## Installation

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Environment Configuration

Create a local environment configuration file:

```powershell
Copy-Item .env.example .env
```

Generate a Django secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Open the `.env` file and replace the placeholder
with the generated secret key.

Never commit the `.env` file to version control.


Apply database migrations:

```powershell
python manage.py migrate
```

Create an administrator account:

```powershell
python manage.py createsuperuser
```

## Running the Application

```powershell
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## Running Tests

```powershell
python manage.py test
```

## Project Status

Phase 1 - MVP completed.

Phase 2 - Enterprise Edition planned.

The current version is intended for local development
and educational purposes, not production deployment.

## Project Goals

- Learn Python and Django
- Apply object-oriented programming principles
- Understand backend architecture
- Implement real-world business logic
- Build an enterprise-level application
