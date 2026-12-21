from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_valid_teacher_returns_name_role_and_null_student_ref():
    response = client.post(
        "/auth", json={"phone": "13800138000", "password": "123456"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "is_user": True,
        "name": "张伟",
        "role": "教师",
        "student_ref": None,
    }


def test_valid_student_returns_student_ref():
    response = client.post(
        "/auth", json={"phone": "13900139000", "password": "123456"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["is_user"] is True
    assert body["role"] == "学生"
    assert body["student_ref"] == "S2301001"


def test_valid_admin_returns_null_student_ref():
    response = client.post(
        "/auth", json={"phone": "13700137000", "password": "123456"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["is_user"] is True
    assert body["role"] == "管理员"
    assert body["student_ref"] is None


def test_wrong_password_returns_not_user():
    response = client.post(
        "/auth", json={"phone": "13800138000", "password": "wrong"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "is_user": False,
        "name": None,
        "role": None,
        "student_ref": None,
    }


def test_student_wrong_password_does_not_leak_student_ref():
    """防枚举：密码错误不得泄露该手机号关联的学籍引用。"""
    response = client.post(
        "/auth", json={"phone": "13900139000", "password": "wrong"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "is_user": False,
        "name": None,
        "role": None,
        "student_ref": None,
    }


def test_unknown_phone_returns_not_user():
    response = client.post(
        "/auth", json={"phone": "13900000000", "password": "123456"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["is_user"] is False
    assert body["student_ref"] is None


def test_invalid_phone_format_returns_422():
    response = client.post("/auth", json={"phone": "123", "password": "123456"})

    assert response.status_code == 422
