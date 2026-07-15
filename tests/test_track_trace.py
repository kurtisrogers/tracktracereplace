import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from accounts.models import UserProfile
from isolation.models import IsolationPeriod, IsolationSupportPayment
from testing_app.models import TestBooking, TestResult, TestSite
from tracing.models import CloseContact, ContactTraceCase
from tracing.services import generate_reference, notify_close_contact
from venues.models import Venue, VenueCheckIn


@pytest.fixture
def user(db):
    user = User.objects.create_user(username="testuser", password="pass12345")
    UserProfile.objects.create(user=user, phone="07700900000", postcode="SW1A 1AA")
    return user


@pytest.fixture
def tracer(db):
    user = User.objects.create_user(username="tracer", password="pass12345")
    UserProfile.objects.create(user=user, phone="07700900001", postcode="E1 6AN", is_tracer=True)
    return user


@pytest.fixture
def test_site(db):
    return TestSite.objects.create(
        name="Test Centre",
        site_type=TestSite.SiteType.WALK_IN,
        address="1 Test Street",
        postcode="SW1A 1AA",
    )


@pytest.fixture
def booking(user, test_site):
    return TestBooking.objects.create(
        user=user,
        test_site=test_site,
        test_type=TestBooking.TestType.PCR,
        booking_reference=generate_reference("TB"),
        scheduled_at=timezone.now(),
    )


@pytest.mark.django_db
class TestGenerateReference:
    def test_generates_unique_references(self):
        refs = {generate_reference("TT") for _ in range(100)}
        assert len(refs) == 100

    def test_includes_prefix(self):
        ref = generate_reference("TB")
        assert ref.startswith("TB")


@pytest.mark.django_db
class TestBookingModel:
    def test_create_booking(self, user, test_site):
        booking = TestBooking.objects.create(
            user=user,
            test_site=test_site,
            test_type=TestBooking.TestType.PCR,
            booking_reference="TB12345678",
            scheduled_at=timezone.now(),
        )
        assert booking.status == TestBooking.Status.BOOKED
        assert str(booking) == "TB12345678 (PCR)"


@pytest.mark.django_db
class TestPositiveTestTracing:
    def test_positive_result_triggers_tracing(self, user, booking):
        result = TestResult.objects.create(
            booking=booking,
            user=user,
            result=TestResult.Result.POSITIVE,
        )
        assert result.triggers_tracing is True
        assert ContactTraceCase.objects.filter(index_case=user).exists()

    def test_negative_result_does_not_trigger_tracing(self, user, booking):
        TestResult.objects.create(
            booking=booking,
            user=user,
            result=TestResult.Result.NEGATIVE,
        )
        assert not ContactTraceCase.objects.filter(index_case=user).exists()

    def test_positive_test_creates_isolation(self, user, booking):
        TestResult.objects.create(
            booking=booking,
            user=user,
            result=TestResult.Result.POSITIVE,
        )
        assert IsolationPeriod.objects.filter(
            user=user,
            reason=IsolationPeriod.Reason.POSITIVE_TEST,
            status=IsolationPeriod.Status.ACTIVE,
        ).exists()


@pytest.mark.django_db
class TestContactTracingWorkflow:
    def test_open_trace_case(self, user, booking):
        result = TestResult.objects.create(
            booking=booking,
            user=user,
            result=TestResult.Result.POSITIVE,
        )
        case = ContactTraceCase.objects.get(test_result=result)
        assert case.case_reference.startswith("TT")
        assert case.status == ContactTraceCase.Status.OPEN

    def test_notify_close_contact(self, user, booking):
        contact_user = User.objects.create_user(username="contact", password="pass")
        UserProfile.objects.create(user=contact_user, phone="07700900999", postcode="M1 1AE")

        result = TestResult.objects.create(
            booking=booking,
            user=user,
            result=TestResult.Result.POSITIVE,
        )
        case = ContactTraceCase.objects.get(test_result=result)
        close_contact = CloseContact.objects.create(
            trace_case=case,
            contact_user=contact_user,
            name="Contact Person",
            phone="07700900999",
            contact_type=CloseContact.ContactType.HOUSEHOLD,
            last_contact_date=timezone.localdate(),
        )
        notify_close_contact(close_contact)
        close_contact.refresh_from_db()
        assert close_contact.status == CloseContact.Status.NOTIFIED
        assert IsolationPeriod.objects.filter(user=contact_user).exists()


@pytest.mark.django_db
class TestVenueCheckIn:
    def test_check_in_creates_record(self, user):
        venue = Venue.objects.create(
            name="Test Pub",
            venue_type=Venue.VenueType.HOSPITALITY,
            address="1 High St",
            postcode="E1 6AN",
            owner=user,
        )
        check_in = VenueCheckIn.objects.create(venue=venue, user=user)
        assert str(check_in) == f"{user.username} @ {venue.name}"


@pytest.mark.django_db
class TestIsolation:
    def test_days_remaining(self, user):
        from datetime import timedelta

        period = IsolationPeriod.objects.create(
            user=user,
            reason=IsolationPeriod.Reason.CLOSE_CONTACT,
            start_date=timezone.localdate(),
            end_date=timezone.localdate() + timedelta(days=10),
        )
        assert period.days_remaining == 10

    def test_support_payment_amount(self, user):
        from datetime import timedelta

        period = IsolationPeriod.objects.create(
            user=user,
            reason=IsolationPeriod.Reason.POSITIVE_TEST,
            start_date=timezone.localdate(),
            end_date=timezone.localdate() + timedelta(days=10),
        )
        payment = IsolationSupportPayment.objects.create(user=user, isolation_period=period)
        assert payment.amount == IsolationSupportPayment.AMOUNT_GBP


@pytest.mark.django_db
class TestViews:
    def test_home_requires_login(self, client):
        response = client.get("/")
        assert response.status_code == 302

    def test_home_authenticated(self, client, user):
        client.force_login(user)
        response = client.get("/")
        assert response.status_code == 200

    def test_book_test_page(self, client, user, test_site):
        client.force_login(user)
        response = client.get("/testing/book/")
        assert response.status_code == 200

    def test_tracer_dashboard_requires_tracer(self, client, user):
        client.force_login(user)
        response = client.get("/tracing/tracer/")
        assert response.status_code == 302

    def test_tracer_dashboard_access(self, client, tracer):
        client.force_login(tracer)
        response = client.get("/tracing/tracer/")
        assert response.status_code == 200
