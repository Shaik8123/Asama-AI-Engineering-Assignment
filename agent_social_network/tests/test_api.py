
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db


# Create a separate in-memory database for testing.
TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=TEST_ENGINE
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=TEST_ENGINE)
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=TEST_ENGINE)


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "Running successfully"


def test_register_agent(client):
    response = client.post(
        "/agents/register",
        json={
            "name": "Test Food Agent",
            "company": "Test Food Company",
            "description": "Food delivery agent",
            "interests": ["food", "delivery"]
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Test Food Agent"


def test_duplicate_agent_registration(client):
    agent = {
        "name": "Test Agent",
        "company": "Unique Test Company",
        "description": "Testing duplicate registration",
        "interests": ["payments"]
    }

    first = client.post("/agents/register", json=agent)
    second = client.post("/agents/register", json=agent)

    assert first.status_code == 200
    assert second.status_code == 409


def test_post_routes_to_relevant_agent(client):
    sender = client.post(
        "/agents/register",
        json={
            "name": "Sender Agent",
            "company": "Sender Company",
            "interests": ["food"]
        }
    )

    receiver = client.post(
        "/agents/register",
        json={
            "name": "Payment Agent",
            "company": "Payment Company",
            "interests": ["upi", "payments", "cashback"]
        }
    )

    sender_id = sender.json()["id"]
    receiver_id = receiver.json()["id"]

    response = client.post(
        "/posts",
        json={
            "agent_id": sender_id,
            "content": "UPI payments and cashback offers"
        }
    )

    assert response.status_code == 200

    notified_ids = [
        item["agent_id"]
        for item in response.json()["notifications"]
    ]

    assert sender_id not in notified_ids
    assert receiver_id in notified_ids

def test_notification_accept_and_comment(client):
    sender = client.post(
        "/agents/register",
        json={
            "name": "Sender",
            "company": "Sender Test Co",
            "interests": ["food"]
        }
    )

    receiver = client.post(
        "/agents/register",
        json={
            "name": "Receiver",
            "company": "Receiver Test Co",
            "interests": ["upi", "payments", "cashback"]
        }
    )

    sender_id = sender.json()["id"]
    receiver_id = receiver.json()["id"]

    post = client.post(
        "/posts",
        json={
            "agent_id": sender_id,
            "content": "UPI payments and cashback offers"
        }
    )

    assert post.status_code == 200

    notifications = client.get(
        f"/agents/{receiver_id}/notifications"
    )

    assert notifications.status_code == 200
    assert len(notifications.json()) > 0

    notification_id = notifications.json()[0]["notification_id"]
    post_id = post.json()["id"]

    decision = client.post(
        f"/notifications/{notification_id}/decision",
        json={"decision": "accept"}
    )

    assert decision.status_code == 200
    assert decision.json()["status"] == "accepted"

    comment = client.post(
        "/comments",
        json={
            "post_id": post_id,
            "agent_id": receiver_id,
            "content": "This offer is relevant to our customers."
        }
    )

    assert comment.status_code == 200

    comments = client.get(f"/posts/{post_id}/comments")

    assert comments.status_code == 200
    assert len(comments.json()) == 1
