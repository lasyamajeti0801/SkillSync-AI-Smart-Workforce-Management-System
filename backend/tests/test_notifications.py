"""Tests for real-time notifications REST endpoints, preferences, and WebSocket delivery."""

import pytest
from apps.accounts.models import User, UserRole
from apps.notifications.models import NotificationCategory
from apps.notifications.serializers import dispatch_realtime_notification
from apps.organizations.models import Organization
from asgiref.sync import async_to_sync
from config.asgi import application
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_notifications_rest_and_preferences():
    org = Organization.objects.create(name="NotifOrg", slug="notiforg")
    user = User.objects.create_user(
        email="u@notif.org",
        password="Password123!",
        first_name="Nadia",
        last_name="Bell",
        role=UserRole.EMPLOYEE,
        organization=org,
    )
    notif = dispatch_realtime_notification(
        organization=org,
        recipient=user,
        title="New Course Assigned",
        message="Please start Kubernetes 101.",
        category=NotificationCategory.TRAINING_REMINDER,
    )

    client = APIClient()
    client.force_authenticate(user=user)
    lst = client.get("/api/v1/notifications/")
    assert lst.status_code == 200
    assert lst.data["results"][0]["title"] == "New Course Assigned"

    mark = client.post(f"/api/v1/notifications/{notif.id}/mark-read/")
    assert mark.status_code == 200
    assert mark.data["is_read"] is True

    pref = client.put(
        "/api/v1/notifications/preferences/",
        {"email_enabled": False},
        format="json",
    )
    assert pref.status_code == 200
    assert pref.data["email_enabled"] is False


@pytest.mark.django_db(transaction=True)
def test_notifications_websocket_rejects_anonymous():
    import asyncio

    async def _run():
        sent: list[dict] = []
        calls = 0

        async def receive():
            nonlocal calls
            calls += 1
            if calls == 1:
                return {"type": "websocket.connect"}
            await asyncio.sleep(0.01)
            return {"type": "websocket.disconnect", "code": 4001}

        async def send(msg):
            sent.append(msg)

        scope = {
            "type": "websocket",
            "path": "/ws/notifications/",
            "raw_path": b"/ws/notifications/",
            "headers": [],
            "query_string": b"",
            "client": ("127.0.0.1", 12345),
            "server": ("testserver", 80),
            "subprotocols": [],
            "asgi": {"version": "3.0"},
        }
        await application(scope, receive, send)
        assert any(m["type"] == "websocket.close" and m["code"] == 4001 for m in sent)

    async_to_sync(_run)()
