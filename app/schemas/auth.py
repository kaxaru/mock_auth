from pydantic import BaseModel, EmailStr, model_validator


class RegisterDTO(BaseModel):
    first_name: str
    last_name: str
    middle_name: str | None = None
    email: EmailStr
    password: str
    password_confirm: str

    @model_validator(mode="after")
    def passwords_match(self) -> "RegisterDTO":
        if self.password != self.password_confirm:
            raise ValueError("Passwords do not match")
        return self

    def model_dump(self, **kwargs):
        data = super().model_dump(**kwargs)
        data.pop("password_confirm", None)
        return data


class LoginDTO(BaseModel):
    email: EmailStr
    password: str


class TokenDTO(BaseModel):
    access_token: str
    refresh_token: str


class AccessTokenDTO(BaseModel):
    access_token: str


class RefreshDTO(BaseModel):
    refresh_token: str


class LogoutDTO(BaseModel):
    refresh_token: str
