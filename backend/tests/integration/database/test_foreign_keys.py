
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from clipforge.domain.models.user import User
from clipforge.domain.models.project import Project


async def test_project_rejects_nonexistent_user(
    db_session: AsyncSession,
):
    project = Project(
        user_id=uuid4(),
        name="Invalid Project",
        niche="Technology",
    )

    db_session.add(project)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()

async def test_project_accepts_existing_user(
    db_session: AsyncSession,
):
    user = User(
        email="test@example.com",
        password_hash="test-hash",
    )

    db_session.add(user)
    await db_session.flush()

    project = Project(
        user_id=user.id,
        name="ClipForge Demo",
        niche="Technology",
    )

    db_session.add(project)
    await db_session.commit()

    result = await db_session.execute(
        select(Project).where(Project.user_id == user.id)
    )
    saved_project = result.scalar_one()

    assert saved_project.name == "ClipForge Demo"
    assert saved_project.user_id == user.id