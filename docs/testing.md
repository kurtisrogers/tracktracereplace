# Testing

## Unit tests

Run with pytest:

```bash
pytest
```

Tests cover:

- Reference generation
- Test booking creation
- Positive result → trace case → isolation chain
- Close contact notification
- Venue check-in
- Isolation period calculations
- Support payment amounts
- View authentication and authorisation

## BDD tests

Run with behave:

```bash
behave
```

Scenarios in `features/track_trace.feature`:

- User registration and login
- Booking a COVID-19 test
- Positive test triggering contact tracing
- Venue check-in
- Isolation status viewing

## Coverage

```bash
pytest --cov=. --cov-report=html
```

Coverage reports are generated in `htmlcov/`.

## CI pipeline

GitHub Actions runs on every push and pull request:

1. Install dependencies
2. Run migrations
3. Run pre-commit checks
4. Run pytest with coverage
5. Run behave BDD tests
6. Build MkDocs site

## Fixtures

Load demo data:

```bash
python manage.py load_demo_data
```

This loads `fixtures/initial_data.json` and sets all user passwords to `testtrace123`.
