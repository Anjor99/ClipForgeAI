
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from clipforge.domain.models.user import User
from clipforge.domain.models.project import Project


async def test_user_email_must_be_unique(
    db_session: AsyncSession,
):
    first_user = User(
        email="duplicate@example.com",
        password_hash="hash-one",
    )
    second_user = User(
        email="duplicate@example.com",
        password_hash="hash-two",
    )

    db_session.add_all([first_user, second_user])

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_different_user_emails_are_allowed(
    db_session: AsyncSession,
):
    users = [
        User(email="first@example.com", password_hash="hash-one"),
        User(email="second@example.com", password_hash="hash-two"),
    ]

    db_session.add_all(users)
    await db_session.commit()

    assert len({user.id for user in users}) == 2


async def test_user_cannot_have_duplicate_active_project_names(
    db_session: AsyncSession,
):
    user = User(
        email="owner@example.com",
        password_hash="test-hash",
    )
    db_session.add(user)
    await db_session.flush()

    projects = [
        Project(user_id=user.id, name="Tech Shorts", niche="Technology"),
        Project(user_id=user.id, name="Tech Shorts", niche="AI"),
    ]
    db_session.add_all(projects)

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_user_can_reuse_archived_project_name(
    db_session: AsyncSession,
):
    user = User(
        email="owner@example.com",
        password_hash="test-hash",
    )
    db_session.add(user)
    await db_session.flush()

    archived_project = Project(
        user_id=user.id,
        name="Tech Shorts",
        niche="Technology",
        status="archived",
    )
    active_project = Project(
        user_id=user.id,
        name="Tech Shorts",
        niche="AI",
        status="active",
    )

    db_session.add_all([archived_project, active_project])
    await db_session.commit()

    assert archived_project.id is not None
    assert active_project.id is not None


async def test_different_users_can_have_same_active_project_name(
    db_session: AsyncSession,
):
    first_user = User(
        email="first@example.com",
        password_hash="test-hash",
    )
    second_user = User(
        email="second@example.com",
        password_hash="test-hash",
    )
    db_session.add_all([first_user, second_user])
    await db_session.flush()

    projects = [
        Project(
            user_id=first_user.id,
            name="Tech Shorts",
            niche="Technology",
        ),
        Project(
            user_id=second_user.id,
            name="Tech Shorts",
            niche="Technology",
        ),
    ]

    db_session.add_all(projects)
    await db_session.commit()

    assert projects[0].id != projects[1].id
