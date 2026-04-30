from pydantic import BaseModel, Field


class UserCredentials(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=100)


class RegisterRequest(UserCredentials):
    email: str = Field(..., min_length=3, max_length=100)


class VerifyCodeRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    code: str = Field(..., min_length=4, max_length=10)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    token: str
    user: UserResponse


class LoginCodeResponse(BaseModel):
    message: str
    requires_code: bool = True
    dev_code: str | None = None
