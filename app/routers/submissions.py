from fastapi import APIRouter, Depends
from app.models import User
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies.auth import require_submitter, require_reviewer, get_current_user
from app.services.submission_service import (
    create_submission,
    list_submissions,
    get_submission,
    close_submission,
    get_reviewer_submissions,
    cancel_submission,
    decline_submission,
)
from app.schemas.submissions import CreateSubmissionRequest, SubmissionResponse

router = APIRouter(prefix="/api/submissions", tags=["submissions"])


@router.post("/", status_code=201, response_model=SubmissionResponse)
async def create_submission_route(
    payload: CreateSubmissionRequest,
    current_user: User = Depends(require_submitter),
    db: AsyncSession = Depends(get_db),
):
    submission = await create_submission(db, current_user.id, payload)
    return submission


@router.get("/me", response_model=list[SubmissionResponse])
async def list_my_submissions(
    current_user: User = Depends(require_submitter),
    db: AsyncSession = Depends(get_db),
):
    submissions = await list_submissions(db, current_user.id)
    return submissions


@router.get("/assigned-to-me", response_model=list[SubmissionResponse])
async def list_submissions_assigned_to_reviewer(
    current_user: User = Depends(require_reviewer), db: AsyncSession = Depends(get_db)
):
    submissions = await get_reviewer_submissions(current_user.id, db)
    return submissions


@router.get("/{submission_id}", response_model=SubmissionResponse)
async def get_single_submission(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    submission = await get_submission(submission_id, db)
    return submission


@router.post("/{submission_id}/complete", response_model=SubmissionResponse)
async def complete_submission(
    submission_id: int,
    current_user: User = Depends(require_reviewer),
    db: AsyncSession = Depends(get_db),
):
    submission = await close_submission(db, submission_id, current_user.id)
    return submission


@router.post("/{submission_id}/cancel", response_model=SubmissionResponse)
async def cancel_single_submission(
    submission_id: int,
    current_user: User = Depends(require_submitter),
    db: AsyncSession = Depends(get_db),
):
    submission = await cancel_submission(db, submission_id, current_user.id)
    return submission


@router.post("/{submission_id}/decline", response_model=SubmissionResponse)
async def decline_single_submission(
    submission_id: int,
    current_user: User = Depends(require_reviewer),
    db: AsyncSession = Depends(get_db),
):
    submission = await decline_submission(db, submission_id, current_user.id)
    return submission
