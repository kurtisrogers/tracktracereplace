from datetime import timedelta

from behave import given, then, when
from django.contrib.auth.models import User
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from accounts.models import UserProfile
from isolation.models import IsolationPeriod
from testing_app.models import TestBooking, TestSite
from tracing.models import ContactTraceCase
from venues.models import Venue, VenueCheckIn


def _get_or_create_user(username):
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password("testtrace123")
        user.save()
        UserProfile.objects.create(user=user, phone="07700900000", postcode="SW1A 1AA")
    return user


@given('a user "{username}" exists with password "{password}"')
def step_user_exists(context, username, password):
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password(password)
        user.save()
        UserProfile.objects.create(user=user, phone="07700900000", postcode="SW1A 1AA")
    context.users = getattr(context, "users", {})
    context.users[username] = user


@given('I am signed in as "{username}"')
def step_signed_in(context, username):
    context.client = Client()
    user = context.users.get(username) or User.objects.get(username=username)
    context.client.force_login(user)
    context.current_user = user


@given("I am on the registration page")
def step_registration_page(context):
    context.client = Client()
    context.response = context.client.get(reverse("accounts:register"))


@when('I register with username "{username}" and password "{password}"')
def step_register(context, username, password):
    context.response = context.client.post(
        reverse("accounts:register"),
        {
            "username": username,
            "email": f"{username}@example.com",
            "first_name": "Test",
            "last_name": "User",
            "password1": password,
            "password2": password,
            "phone": "07700900000",
            "postcode": "SW1A 1AA",
        },
    )


@when('I sign in as "{username}" with password "{password}"')
def step_sign_in(context, username, password):
    context.client = Client()
    context.response = context.client.post(
        reverse("accounts:login"),
        {"username": username, "password": password},
    )


@then("I should be redirected to the home page")
def step_redirected_home(context):
    assert context.response.status_code == 302
    assert context.response.url == reverse("dashboard:home")


@then("I should see the home page")
def step_see_home(context):
    assert context.response.status_code in (200, 302)
    if context.response.status_code == 302:
        context.response = context.client.get(context.response.url)
    assert b"Quick actions" in context.response.content


@given('a test site "{name}" exists')
def step_test_site(context, name):
    TestSite.objects.get_or_create(
        name=name,
        defaults={
            "site_type": TestSite.SiteType.DRIVE_THROUGH,
            "address": "Test Address",
            "postcode": "E16 1XL",
        },
    )


@when("I visit the book test page")
def step_visit_book_test(context):
    context.response = context.client.get(reverse("testing:book_test"))


@then('I should see "{text}"')
def step_see_text(context, text):
    assert text.encode() in context.response.content


@when('I book a PCR test at "{site_name}"')
def step_book_test(context, site_name):
    site = TestSite.objects.get(name=site_name)
    scheduled = (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    context.response = context.client.post(
        reverse("testing:book_test"),
        {
            "test_site": site.pk,
            "test_type": "pcr",
            "scheduled_at": scheduled,
        },
    )


@then("I should have a test booking")
def step_have_booking(context):
    assert TestBooking.objects.filter(user=context.current_user).exists()


@given("I have a booked PCR test")
def step_have_booked_test(context):
    site = TestSite.objects.first() or TestSite.objects.create(
        name="Test Centre",
        site_type=TestSite.SiteType.WALK_IN,
        address="1 Test St",
        postcode="SW1A 1AA",
    )
    context.booking = TestBooking.objects.create(
        user=context.current_user,
        test_site=site,
        test_type=TestBooking.TestType.PCR,
        booking_reference="TBTEST0001",
        scheduled_at=timezone.now(),
    )


@when("I report a positive test result")
def step_report_positive(context):
    context.client.post(
        reverse("testing:report_result", kwargs={"pk": context.booking.pk}),
        {"result": "positive"},
    )


@then("a contact trace case should be opened")
def step_trace_case_opened(context):
    assert ContactTraceCase.objects.filter(index_case=context.current_user).exists()


@then("an isolation period should be created")
def step_isolation_created(context):
    assert IsolationPeriod.objects.filter(user=context.current_user).exists()


@given('a venue "{name}" exists owned by "{owner}"')
def step_venue_exists(context, name, owner):
    user = context.users.get(owner) or User.objects.get(username=owner)
    Venue.objects.get_or_create(
        name=name,
        defaults={
            "venue_type": Venue.VenueType.HOSPITALITY,
            "address": "123 High Street",
            "postcode": "E1 6AN",
            "owner": user,
        },
    )


@when('I check in to "{venue_name}"')
def step_check_in(context, venue_name):
    venue = Venue.objects.get(name=venue_name)
    context.client.get(reverse("venues:check_in", kwargs={"qr_code_id": venue.qr_code_id}))


@then("I should have a venue check-in record")
def step_have_check_in(context):
    assert VenueCheckIn.objects.filter(user=context.current_user).exists()


@when("I visit the isolation page")
def step_visit_isolation(context):
    context.response = context.client.get(reverse("isolation:isolation_status"))
