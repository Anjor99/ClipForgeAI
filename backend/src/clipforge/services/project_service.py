from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from clipforge.domain.models.project import Project
from clipforge.domain.schemas.project import ProjectCreate, ProjectUpdate


async def create_project(
    db: AsyncSession,
    user_id: UUID,
    project_data: ProjectCreate,
) -> Project:
    project = Project(
        user_id=user_id,
        **project_data.model_dump(),
    )

    db.add(project)
    await db.commit()
    await db.refresh(project)

    return project


async def get_projects(
    db: AsyncSession,
    user_id: UUID,
) -> list[Project]:
    result = await db.execute(
        select(Project)
        .where(Project.user_id == user_id)
        .order_by(Project.created_at.desc())
    )
    return list(result.scalars().all())


async def get_project(
    db: AsyncSession,
    user_id: UUID,
    project_id: UUID,
) -> Project | None:
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def update_project(
    db: AsyncSession,
    project: Project,
    project_data: ProjectUpdate,
) -> Project:
    updates = project_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(project, field, value)

    await db.commit()
    await db.refresh(project)

    return project


async def delete_project(
    db: AsyncSession,
    project: Project,
) -> None:
    await db.delete(project)
    await db.commit()