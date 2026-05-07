import re
from pydantic import BaseModel, field_validator


class UserLoginSchema(BaseModel):
    email: str
    password: str

    @field_validator("email")
    def validate_email(cls, v):
        v = v.strip()
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError("Please enter a valid email")
        return v

    @field_validator("password")
    @classmethod
    def password_not_empty(cls, v):
        if not v:
            raise ValueError("Password must not be empty")
        return v


class UserRegisterSchema(BaseModel):
    username: str
    email: str
    password: str

    @field_validator("username")
    def validate_username(cls, v):
        v = v.strip()
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', v):
            raise ValueError("Username must start with a letter and contain only letters, numbers, or underscores")
        return v

    @field_validator("email")
    def validate_email(cls, v):
        v = v.strip()
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError("Please enter a valid email")
        return v

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v
