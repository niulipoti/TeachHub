from csv import DictReader
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, Field

USERS_CSV = Path(__file__).with_name("users.csv")


class AuthRequest(BaseModel):
    phone: str = Field(pattern=r"^1\d{10}$")
    password: str


class AuthResponse(BaseModel):
    is_user: bool
    name: str | None = None
    role: str | None = None
    student_ref: str | None = None  # 虚构脱敏学籍引用；仅学生有值，教师/管理员为 null


app = FastAPI()


def find_user(phone: str, password: str) -> dict[str, str] | None:
    with USERS_CSV.open(encoding="utf-8-sig", newline="") as file:
        for row in DictReader(file):
            if row["phone"] == phone and row["password"] == password:
                return row
    return None


@app.post("/auth", response_model=AuthResponse)
def authenticate(request: AuthRequest) -> AuthResponse:
    user = find_user(request.phone, request.password)
    if user is None:
        return AuthResponse(is_user=False)
    # CSV 空字段读出来是 ""，归一为 None；教师/管理员不返回学籍引用
    ref = (user.get("student_ref") or "").strip() or None
    return AuthResponse(is_user=True, name=user["name"], role=user["role"], student_ref=ref)
