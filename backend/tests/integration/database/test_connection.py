
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def test_database_connection(db_session: AsyncSession):
    result = await db_session.execute(text("SELECT 1"))

    assert result.scalar_one() == 1


async def test_application_tables_exist(db_session: AsyncSession):
    result = await db_session.execute(
        text("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """)
    )

    tables = set(result.scalars().all())

    assert "users" in tables
    assert "projects" in tables
    assert "production_jobs" in tables
    assert "task_attempts" in tables


async def test_foreign_keys_are_enabled(db_session: AsyncSession):
    result = await db_session.execute(text("PRAGMA foreign_keys"))

    assert result.scalar_one() == 1
