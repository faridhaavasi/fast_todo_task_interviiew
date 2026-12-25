from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserScchemaBase(BaseModel):
    email: EmailStr
    is_active: Optional[bool] = True
    is_superuser: Optional[bool] = False


class UserSchemaCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    confirm_password: str = Field(..., min_length=8)


class UserSchemaResponse(UserScchemaBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
