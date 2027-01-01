from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from clipforge.domain.models.user import User
from clipforge.infrastructure.database.session import get_db


async def get_local_user(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    result = await db.execute(
        select(User).where(User.email == "local@clipforge.local")
    )
    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            email="local@clipforge.local",
            password_hash="LOCAL_WORKSPACE_NO_LOGIN",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    return user