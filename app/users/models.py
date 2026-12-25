from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

import app.tasks.models  # Register Task before SQLAlchemy configures the relationship.
from app.core import security
from app.core.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    pass_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    date_joined = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    tasks = relationship("Task", back_populates="user")

    def __init__(self, *, password: str, **kwargs):
        super().__init__(**kwargs)
        self.hash_password(password)

    def hash_password(self, password: str) -> None:
        self.pass_hash = security.hash_password(password)

    def verify_password(self, password: str) -> bool:
        return security.verify_password(password, self.pass_hash)

    def __repr__(self):
        return f"<UserModel(id={self.id}, email={self.email})>"
