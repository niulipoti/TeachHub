from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_valid_user_returns_name_and_role():
    response = client.post(
        "/auth", json={"phone": "13800138000", "password": "123456"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "is_user": True,
        "name": "张伟",
        "role": "教师",
    }


def test_wrong_password_returns_not_user():
    response = client.post(
        "/auth", json={"phone": "13800138000", "password": "wrong"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "is_user": False,
        "name": None,
        "role": None,
    }


def test_unknown_phone_returns_not_user():
    response = client.post(
        "/auth", json={"phone": "13900000000", "password": "123456"}
    )

    assert response.status_code == 200
    assert response.json()["is_user"] is False


def test_invalid_phone_format_returns_422():
    response = client.post("/auth", json={"phone": "123", "password": "123456"})

    assert response.status_code == 422
