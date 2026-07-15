# UK NHS Test and Trace

An open-source Django reproduction of the UK government's NHS Test and Trace system, built for educational and comparative analysis purposes.

!!! warning "Not affiliated with NHS England"
    This project is **not** affiliated with NHS England, the Department of Health and Social Care, or the UK Government. It is an independent technical reproduction.

## What is this?

Between May 2020 and February 2022, the UK government spent approximately **£37 billion** on NHS Test and Trace — a contact tracing and testing programme launched during the COVID-19 pandemic. This repository reproduces the core functionality of that system using modern Django practices, at a fraction of the cost.

## Key features

| Feature | Description |
|---------|-------------|
| **Test booking** | Book PCR, lateral flow, and home test kits |
| **Result reporting** | Record and view test outcomes |
| **Contact tracing** | Automatic case opening on positive results |
| **Venue check-in** | QR code venue registration and exposure alerts |
| **Self-isolation** | Period tracking and £500 support payments |
| **Exposure notifications** | Ping-style alerts for close contacts |
| **Tracer dashboard** | Contact tracer case management |
| **Public health analytics** | Aggregate testing and tracing statistics |
| **REST API** | Django REST Framework endpoints |

## Quick start

```bash
git clone https://github.com/example/tracktracereplace.git
cd tracktracereplace
pip install -r requirements.txt
python manage.py migrate
python manage.py load_demo_data
python manage.py runserver
```

Sign in with any demo user (password: `testtrace123`).

## Why does this exist?

The original Test and Trace programme cost taxpayers roughly **£1,000 per person** in England, yet failed to prevent subsequent lockdowns. This project demonstrates that the core technical functionality can be delivered with:

- A single Django application
- Standard open-source tooling
- Comprehensive automated testing
- Mobile-first responsive design

Read the full [policy analysis](policy/uk-test-trace-scandal.md) for a detailed breakdown of how public money was spent.

## Technology stack

- **Backend:** Django 5, Django REST Framework
- **Testing:** pytest, behave (BDD)
- **Quality:** pre-commit, black, ruff, isort, mypy
- **Documentation:** MkDocs Material
- **CI/CD:** GitHub Actions

## Licence

MIT — use freely for education and research.
