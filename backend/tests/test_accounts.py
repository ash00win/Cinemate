import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse

from tests.factories import UserFactory

User = get_user_model()

pytestmark = pytest.mark.django_db

VALID_PAYLOAD = {
    "username": "ada",
    "email": "ada@example.com",
    "password": "Testpass1!",
}


def test_register_creates_unverified_user(api_client):
    response = api_client.post(reverse("register"), VALID_PAYLOAD)

    assert response.status_code == 201

    user = User.objects.get(username="ada")

    assert user.is_verified is False
    assert user.verification_token
    assert user.check_password("Testpass1!")


def test_register_does_not_return_the_password(api_client):
    response = api_client.post(reverse("register"), VALID_PAYLOAD)

    assert "password" not in response.data


def test_register_sends_verification_mail_pointing_at_the_frontend(api_client):
    api_client.post(reverse("register"), VALID_PAYLOAD)

    assert len(mail.outbox) == 1

    body = mail.outbox[0].body
    token = User.objects.get(username="ada").verification_token

    # The regression this guards: the URL used to be hardcoded to localhost,
    # so every production verification link was dead.
    assert f"https://cinemate.test/verify/{token}" in body
    assert "localhost" not in body


@pytest.mark.parametrize(
    "password,reason",
    [
        ("Ab1!xyz", "too short"),
        ("testpass1!", "no uppercase"),
        ("TESTPASS1!", "no lowercase"),
        ("Testpass!", "no digit"),
        ("Testpass1", "no special character"),
    ],
)
def test_register_rejects_weak_password(api_client, password, reason):
    response = api_client.post(
        reverse("register"), {**VALID_PAYLOAD, "password": password}
    )

    assert response.status_code == 400, reason
    assert "password" in response.data


def test_register_rejects_duplicate_email(api_client):
    UserFactory(email="ada@example.com")

    response = api_client.post(reverse("register"), VALID_PAYLOAD)

    assert response.status_code == 400
    assert "email" in response.data


def test_login_rejects_unverified_user(api_client):
    UserFactory(username="ada", is_verified=False, password="Testpass1!")

    response = api_client.post(
        reverse("login"), {"username": "ada", "password": "Testpass1!"}
    )

    assert response.status_code == 400


def test_login_returns_both_tokens_and_the_user(api_client):
    UserFactory(username="ada", email="ada@example.com", password="Testpass1!")

    response = api_client.post(
        reverse("login"), {"username": "ada", "password": "Testpass1!"}
    )

    assert response.status_code == 200

    # The frontend needs the refresh token to survive past the access token's
    # one-hour lifetime; a response missing it logs the user out silently.
    assert response.data["access"]
    assert response.data["refresh"]
    assert response.data["user"]["username"] == "ada"


def test_login_rejects_bad_password(api_client):
    UserFactory(username="ada", password="Testpass1!")

    response = api_client.post(
        reverse("login"), {"username": "ada", "password": "wrong"}
    )

    assert response.status_code == 400


def test_refresh_token_from_login_yields_a_new_access_token(api_client):
    UserFactory(username="ada", password="Testpass1!")

    login = api_client.post(
        reverse("login"), {"username": "ada", "password": "Testpass1!"}
    )

    response = api_client.post(
        reverse("token_refresh"), {"refresh": login.data["refresh"]}
    )

    assert response.status_code == 200
    assert response.data["access"]


def test_verify_email_marks_user_verified_and_clears_the_token(api_client):
    user = UserFactory(is_verified=False, verification_token="tok-123")

    response = api_client.get(reverse("verify_email", args=["tok-123"]))

    assert response.status_code == 200

    user.refresh_from_db()

    assert user.is_verified is True
    assert user.verification_token is None


def test_verify_email_rejects_unknown_token(api_client):
    response = api_client.get(reverse("verify_email", args=["nope"]))

    assert response.status_code == 400


def test_profile_requires_authentication(api_client):
    assert api_client.get(reverse("profile")).status_code == 401


def test_profile_returns_the_current_user(auth_client, user):
    response = auth_client.get(reverse("profile"))

    assert response.status_code == 200
    assert response.data["username"] == user.username
    assert "password" not in response.data
