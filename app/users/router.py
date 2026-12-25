from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.users.models import UserModel
from app.users.schemas import UserSchemaCreate


router = APIRouter(prefix="/users", tags=["Users"])


class UserNotFoundException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(request: UserSchemaCreate, db: Session = Depends(get_db)):
    if request.password != request.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Passwords do not match",
        )

    user = UserModel(email=request.email, password=request.password)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if db.scalar(select(UserModel.id).where(UserModel.email == request.email)) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            ) from exc
        raise

    db.refresh(user)
    return {"message": "User registered successfully", "user_id": user.id}
