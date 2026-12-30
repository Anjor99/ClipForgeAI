
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from clipforge.domain.models.user import User
from clipforge.domain.models.project import Project


async def test_user_rejects_empty_email(db_session: AsyncSession):
    user = User(
        email="   ",
        password_hash="test-hash",
    )
    db_session.add(user)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_project_rejects_empty_name(db_session: AsyncSession):
    user = User(email="owner@example.com", password_hash="test-hash")
    db_session.add(user)
    await db_session.flush()

    project = Project(
        user_id=user.id,
        name="   ",
        niche="Technology",
    )
    db_session.add(project)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_project_rejects_empty_niche(db_session: AsyncSession):
    user = User(email="owner@example.com", password_hash="test-hash")
    db_session.add(user)
    await db_session.flush()

    project = Project(
        user_id=user.id,
        name="Tech Shorts",
        niche="   ",
    )
    db_session.add(project)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_project_rejects_invalid_status(db_session: AsyncSession):
    user = User(email="owner@example.com", password_hash="test-hash")
    db_session.add(user)
    await db_session.flush()

    project = Project(
        user_id=user.id,
        name="Tech Shorts",
        niche="Technology",
        status="invalid",
    )
    db_session.add(project)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_project_accepts_valid_statuses(db_session: AsyncSession):
    user = User(email="owner@example.com", password_hash="test-hash")
    db_session.add(user)
    await db_session.flush()

    projects = [
        Project(
            user_id=user.id,
            name=f"Project {status}",
            niche="Technology",
            status=status,
        )
        for status in ("active", "paused", "archived")
    ]

    db_session.add_all(projects)
    await db_session.commit()

    assert len({project.id for project in projects}) == 3
