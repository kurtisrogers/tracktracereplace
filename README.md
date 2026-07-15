# UK NHS Test and Trace — Django Reproduction

An open-source Django reproduction of the UK government's NHS Test and Trace system (£37 billion, 2020–2022), built with modern practices at a fraction of the cost.

## Features

- **Test booking** — PCR, lateral flow, and home kit tests
- **Result reporting** — Automatic contact tracing on positive results
- **Contact tracing** — Case management, close contact notification
- **Venue check-in** — QR code registration and exposure alerts
- **Self-isolation** — Period tracking and £500 support payments
- **Exposure notifications** — Ping-style alerts
- **Tracer dashboard** — Contact tracer operations
- **Public health analytics** — Aggregate statistics
- **REST API** — Django REST Framework endpoints
- **Mobile-first UI** — Responsive NHS-themed design

## Quick start

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py load_demo_data
python manage.py runserver
```

Sign in with any demo user (password: `testtrace123`).

## Testing

```bash
pytest          # Unit tests with coverage
behave          # BDD scenarios
pre-commit run --all-files  # Linting and formatting
```

## Documentation

Full documentation is available via MkDocs:

```bash
mkdocs serve
```

Read the [policy analysis](docs/policy/uk-test-trace-scandal.md) on how £37 billion was spent.

## Project structure

```
accounts/       User profiles and authentication
testing_app/    Test sites, bookings, results
tracing/        Contact trace cases and services
venues/         Venue QR check-in
isolation/      Isolation periods and support payments
notifications/  Exposure alerts
dashboard/      Home, notifications, analytics
```

## Licence

MIT

## Disclaimer

This project is not affiliated with NHS England or the UK Government. It is an independent educational reproduction.
