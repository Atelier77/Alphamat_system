from pydantic import BaseModel, Field, field_validator, ConfigDict


class CreateUser(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(..., pattern=r"^[a-z0-9_]{3,32}$")
    display_name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=12, max_length=128)


    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name cannot be whitespaces or none")
        return v


class User(BaseModel):
    id: str
    username: str
    display_name: str
    created_at: str
