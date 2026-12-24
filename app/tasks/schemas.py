from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class TaskBaseSchema(BaseModel):
    title: str = Field(
        ...,
        min_length=3,
        max_length=255,
        description="The title of the task",
    )

    description: str | None = Field(
        default=None,
        max_length=2000,
        description="The description of the task",
    )


class TaskCreateSchema(TaskBaseSchema):
    pass


class TaskUpdateSchema(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=255,
    )

    description: str | None = Field(
        default=None,
        max_length=2000,
    )

    is_completed: bool | None = None


class TaskResponseSchema(TaskBaseSchema):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_completed: bool
    created_at: datetime
    updated_at: datetime