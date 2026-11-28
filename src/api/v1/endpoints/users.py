from fastapi import APIRouter, status

from src.schemas.user import UserCreate, UserResponse

router = APIRouter()

# Demo-only in-memory storage. Replace with a database for real applications.
_users: list[UserResponse] = []


@router.get("/", response_model=list[UserResponse])
async def get_users():
    return _users


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    new_user = UserResponse(id=len(_users) + 1, **user.model_dump())
    _users.append(new_user)
    return new_user
