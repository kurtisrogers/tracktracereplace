# Getting Started

## Prerequisites

- Python 3.12+
- pip

## Installation

```bash
# Clone the repository
git clone https://github.com/example/tracktracereplace.git
cd tracktracereplace

# Install dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py migrate

# Load demo data (sets all user passwords to testtrace123)
python manage.py load_demo_data

# Start the development server
python manage.py runserver
```

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Demo accounts

| Username | Role | Password |
|----------|------|----------|
| `jane_doe` | Public user | `testtrace123` |
| `john_smith` | Public user | `testtrace123` |
| `tracer1` | Contact tracer | `testtrace123` |
| `ph_official` | Public health official | `testtrace123` |
| `admin` | Superuser | `testtrace123` |

## Pre-commit hooks

```bash
pre-commit install
pre-commit run --all-files
```

## Running tests

```bash
# Unit tests with coverage
pytest

# BDD tests
behave
```

## API endpoints

All API endpoints require authentication. Available at `/api/`:

- `GET/POST /api/bookings/` — Test bookings
- `GET/POST /api/results/` — Test results
- `GET /api/trace-cases/` — Contact trace cases
- `GET/POST /api/venues/` — Venues
- `GET/POST /api/check-ins/` — Venue check-ins
