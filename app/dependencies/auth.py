from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.utils.security import decode_access_token, InvalidTokenError
from app.models import User, UserRole


async def get_current_user(
    request: Request, db: AsyncSession = Depends(get_db)
) -> User:
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="Missing or invalid access token")

    try:
        payload = decode_access_token(access_token)
        user_id = int(payload.sub)

        user = await db.get(User, user_id)

        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="User not found or inactive")

        return user

    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def require_role(required_role: UserRole):
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != required_role:
            raise HTTPException(status_code=403, detail="Access Denied")
        return current_user

    return role_checker


require_submitter = require_role(UserRole.SUBMITTER)
require_reviewer = require_role(UserRole.REVIEWER)
require_admin = require_role(UserRole.ADMIN)
