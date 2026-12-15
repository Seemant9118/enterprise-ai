from fastapi import APIRouter
from app.schemas.users.user import UserCreate

router = APIRouter()


@router.post("/")
async def create_user(user: UserCreate):

    return {
        "message": "User created successfully",
        "data": user.model_dump()
    }