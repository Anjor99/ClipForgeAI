from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from clipforge.api.dependencies import get_local_user
from clipforge.domain.models.user import User
from clipforge.domain.schemas.project import (
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)
from clipforge.infrastructure.database.session import get_db
from clipforge.services import project_service


router = APIRouter(prefix="/projects", tags=["Projects"])

Database = Annotated[AsyncSession, Depends(get_db)]
LocalUser = Annotated[User, Depends(get_local_user)]


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project(
    data: ProjectCreate,
    db: Database,
    user: LocalUser,
):
    try:
        return await project_service.create_project(db, user.id, data)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A project with these details may already exist.",
        )


@router.get("", response_model=list[ProjectResponse])
async def list_projects(
    db: Database,
    user: LocalUser,
):
    return await project_service.get_projects(db, user.id)


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    db: Database,
    user: LocalUser,
):
    project = await project_service.get_project(db, user.id, project_id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    return project


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    data: ProjectUpdate,
    db: Database,
    user: LocalUser,
):
    project = await project_service.get_project(db, user.id, project_id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    try:
        return await project_service.update_project(db, project, data)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The requested project update conflicts with existing data.",
        )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_project(
    project_id: UUID,
    db: Database,
    user: LocalUser,
):
    project = await project_service.get_project(db, user.id, project_id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    try:
        await project_service.delete_project(db, project)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This project cannot be deleted because it has associated records.",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)