from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from app.models import User, Submission
from app.models.submissions import SubmissionStatus
from app.schemas.submissions import CreateSubmissionRequest


async def create_submission(
    db: AsyncSession, submitter_id: int, payload: CreateSubmissionRequest
) -> Submission:
    user = await db.get(User, submitter_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    submission = Submission(
        title=payload.title,
        code_content=payload.code_content,
        language=payload.language,
        description=payload.description,
        submitter_id=submitter_id,
    )

    db.add(submission)
    await db.commit()
    await db.refresh(submission)

    return submission


async def list_submissions(db: AsyncSession, submitter_id: int) -> list[Submission]:
    try:
        result = await db.execute(
            select(Submission)
            .where(Submission.submitter_id == submitter_id)
            .order_by(Submission.created_at.desc())
        )

        return list(result.scalars().all())

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500, detail="Database error occurred while fetching submissions"
        )


async def get_submission(db: AsyncSession, submission_id: int) -> Submission:
    submission = await db.get(Submission, submission_id)

    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    return submission


async def close_submission(
    db: AsyncSession, submission_id: int, current_user_id: int
) -> Submission:
    submission = await db.get(Submission, submission_id)

    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    if submission.submitter_id != current_user_id:
        raise HTTPException(
            status_code=403, detail="Only the submitter can close this submission"
        )

    submission.status = SubmissionStatus.COMPLETED
    await db.commit()
    await db.refresh(submission)

    return submission


async def get_reviewer_submissions(
    db: AsyncSession, reviewer_id: int
) -> list[Submission]:
    try:
        result = await db.execute(
            select(Submission).where(
                Submission.reviewer_id == reviewer_id,
                Submission.status == SubmissionStatus.PENDING,
            )
        )
        return list(result.scalars().all())
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database error occurred while fetching reviewer submissions",
        )


async def cancel_submission(
    db: AsyncSession, submission_id: int, current_user_id: int
) -> Submission:
    submission = await db.get(Submission, submission_id)

    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    if submission.submitter_id != current_user_id:
        raise HTTPException(
            status_code=403, detail="Only the submitter can cancel this submission"
        )

    submission.status = SubmissionStatus.CANCELLED
    await db.commit()
    await db.refresh(submission)
    return submission


async def decline_submission(
    db: AsyncSession, submission_id: int, current_user_id: int
) -> Submission:
    submission = await db.get(Submission, submission_id)

    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    if submission.reviewer_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="Only the assigned reviewer can decline this submission",
        )

    submission.status = SubmissionStatus.OPEN
    await db.commit()
    await db.refresh(submission)
    return submission
