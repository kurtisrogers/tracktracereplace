# Architecture

## Application structure

```
tracktracereplace/
├── accounts/          # User registration, profiles, NHS numbers
├── testing_app/       # Test sites, bookings, results
├── tracing/           # Contact trace cases, close contacts, services
├── venues/            # Venue registration, QR check-in
├── isolation/         # Isolation periods, support payments
├── notifications/     # Exposure alerts
├── dashboard/         # Home, notifications, analytics
├── tracktrace/        # Project settings, URLs, API routing
├── templates/         # Mobile-first HTML templates
├── static/            # CSS assets
├── fixtures/          # Demo data
├── tests/             # pytest unit tests
├── features/          # behave BDD scenarios
└── docs/              # MkDocs documentation
```

## Data flow: positive test

```mermaid
sequenceDiagram
    participant User
    participant Testing
    participant Tracing
    participant Isolation
    participant Notifications

    User->>Testing: Report positive result
    Testing->>Tracing: Signal triggers open_trace_case
    Tracing->>Isolation: Create isolation period
    Tracing->>Notifications: Send positive result alert
    Tracing->>Tracing: Process venue exposures
    User->>Tracing: Add close contacts
    Tracer->>Tracing: Notify close contacts
    Tracing->>Isolation: Start contact isolation
    Tracing->>Notifications: Send exposure alerts
```

## Key models

| Model | App | Purpose |
|-------|-----|---------|
| `UserProfile` | accounts | Extended user data, tracer/PH roles |
| `TestSite` | testing_app | Physical and home kit test locations |
| `TestBooking` | testing_app | Scheduled tests |
| `TestResult` | testing_app | Lab/self-reported outcomes |
| `ContactTraceCase` | tracing | Open tracing cases |
| `CloseContact` | tracing | Identified close contacts |
| `Venue` | venues | Registered premises with QR codes |
| `VenueCheckIn` | venues | Visitor check-in records |
| `IsolationPeriod` | isolation | Self-isolation tracking |
| `IsolationSupportPayment` | isolation | £500 payment applications |
| `ExposureNotification` | notifications | User alerts |

## API layer

Django REST Framework provides authenticated JSON endpoints mirroring the web interface. ViewSets enforce per-user data scoping.

## Testing strategy

- **Unit tests (pytest):** Models, services, signals, views
- **BDD (behave):** End-to-end user journeys in Gherkin
- **Fixtures:** Reproducible demo dataset via `load_demo_data`
- **Pre-commit:** Formatting, linting, Django system checks
