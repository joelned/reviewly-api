import pytest
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from app.services.submission_service import (
    create_submission,
    list_submissions,
    get_submission,
    close_submission,
    get_reviewer_submissions,
    cancel_submission,
    decline_submission,
)
from app.schemas.submissions import CreateSubmissionRequest
from app.models.user import User
from app.models.submissions import Submission


@pytest.mark.asyncio
async def test_create_submission_user_not_found():
    db = AsyncMock()

    db.get = AsyncMock(return_value=None)

    payload = CreateSubmissionRequest(
        title="Test Project",
        code_content="print('hello')",
        language="python",
        description="A test submission",
    )

    with pytest.raises(HTTPException) as exc:
        await create_submission(db, submitter_id=999, payload=payload)

    assert exc.value.status_code == 404
    assert exc.value.detail == "User not found"

    db.add.assert_not_called()
    db.commit.assert_not_called()
    db.refresh.assert_not_called()


@pytest.mark.asyncio
async def test_create_submission_success():
    db = AsyncMock()

    fake_user = User(
        id=1,
        email="test@example.com",
        username="testuser",
        password="hashed_password_123",
    )

    db.get = AsyncMock(return_value=fake_user)
    db.add = MagicMock()

    payload = CreateSubmissionRequest(
        title="Test Project",
        code_content="print('hello')",
        language="python",
        description="A test submission",
    )

    async def fake_refresh(obj):
        obj.id = 1
        obj.status = "pending"

    db.refresh = AsyncMock(side_effect=fake_refresh)

    result = await create_submission(db, submitter_id=fake_user.id, payload=payload)

    assert result.id == 1
    assert result.title == payload.title
    assert result.code_content == payload.code_content
    assert result.language == payload.language
    assert result.description == payload.description
    assert result.submitter_id == fake_user.id
    assert result.status == "pending"

    db.get.assert_called_once_with(User, fake_user.id)

    db.add.assert_called_once()
    added_submission = db.add.call_args[0][0]
    assert isinstance(added_submission, Submission)
    assert added_submission.title == payload.title
    assert added_submission.code_content == payload.code_content
    assert added_submission.submitter_id == fake_user.id

    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(added_submission)


@pytest.mark.asyncio
async def test_list_submissions_database_error():
    db = AsyncMock()

    db.execute = AsyncMock(side_effect=SQLAlchemyError)

    with pytest.raises(HTTPException) as exc:
        await list_submissions(db, submitter_id=1)

    db.execute.assert_called_once()
    assert exc.value.status_code == 500
    assert exc.value.detail == "Database error occurred while fetching submissions"


@pytest.mark.asyncio
async def test_list_submissions_empty():
    db = AsyncMock()

    mock_result = MagicMock()
    mock_scalar = MagicMock()

    mock_scalar.all = MagicMock(return_value=[])
    mock_result.scalars = MagicMock(return_value=mock_scalar)

    db.execute = AsyncMock(return_value=mock_result)

    result = await list_submissions(db, submitter_id=1)

    assert result == []
    db.execute.assert_called_once()


@pytest.mark.asyncio
async def test_list_submissions_success():
    db = AsyncMock()

    submissions_list = [
        Submission(
            title="Python Data Analysis",
            description="Pandas script for cleaning user data",
            code_content="import pandas as pd\ndf = pd.read_csv('data.csv')",
            language="python",
            submitter_id=101,
        ),
        Submission(
            title="JavaScript API Fetch",
            description="Asynchronous function to request endpoint data.",
            code_content="async function getData() { return await fetch('/api'); }",
            language="javascript",
            submitter_id=101,
        ),
    ]

    mock_result = MagicMock()
    mock_scalars = MagicMock()
    mock_scalars.all = MagicMock(return_value=submissions_list)

    mock_result.scalars = MagicMock(return_value=mock_scalars)

    db.execute = AsyncMock(return_value=mock_result)

    result = await list_submissions(db, submitter_id=101)

    assert result == submissions_list
    assert len(result) == 2
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_get_submission_not_found():
    db = AsyncMock()

    db.get = AsyncMock(return_value=None)

    with pytest.raises(HTTPException) as exc:
        await get_submission(db, submission_id=1)

    db.get.assert_called_once()
    assert exc.value.status_code == 404
    assert exc.value.detail == "Submission not found"


@pytest.mark.asyncio
async def test_get_submission_success():
    db = AsyncMock()

    submission = Submission(
        id=101,
        title="JavaScript API Fetch",
        description="Asynchronous function to request endpoint data.",
        code_content="async function getData() { return await fetch('/api'); }",
        language="javascript",
        submitter_id=102,
    )

    db.get = AsyncMock(return_value=submission)

    result = await get_submission(db, submission_id=101)

    db.get.assert_called_once()
    assert isinstance(result, Submission)
    assert result.id == 101
    assert result.title == submission.title


@pytest.mark.asyncio
async def test_close_submission_not_found():
    db = AsyncMock()

    db.get = AsyncMock(return_value=None)

    with pytest.raises(HTTPException) as exc:
        await close_submission(db, submission_id=1, current_user_id=1)

    db.get.assert_called_once()
    db.commit.assert_not_called()
    assert exc.value.status_code == 404
    assert exc.value.detail == "Submission not found"


@pytest.mark.asyncio
async def test_close_submission_success():
    db = AsyncMock()

    submission = Submission(
        id=101,
        title="JavaScript API Fetch",
        description="Asynchronous function to request endpoint data.",
        code_content="async function getData() { return await fetch('/api'); }",
        language="javascript",
        status="pending",
        submitter_id=102,
    )

    db.get = AsyncMock(return_value=submission)

    result = await close_submission(db, submission_id=101, current_user_id=102)

    db.get.assert_called_once_with(Submission, 101)
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(submission)

    assert result.status == "completed"


@pytest.mark.asyncio
async def test_get_reviewer_submissions_empty():
    db = AsyncMock()

    mock_result = MagicMock()
    mock_scalar = MagicMock()

    mock_result.scalars = MagicMock(return_value=mock_scalar)
    mock_result.scalars.all = MagicMock(return_value=[])

    db.execute = AsyncMock(return_value=mock_result)

    result = await get_reviewer_submissions(db, reviewer_id=1)

    assert result == []
    assert isinstance(result, list)
    db.execute.assert_called_once()


@pytest.mark.asyncio
async def test_get_reviewer_submissions_error():
    db = AsyncMock()

    db.execute = AsyncMock(side_effect=SQLAlchemyError)

    with pytest.raises(HTTPException) as exc:
        await get_reviewer_submissions(db, reviewer_id=101)

    assert exc.value.status_code == 500
    assert (
        exc.value.detail
        == "Database error occurred while fetching reviewer submissions"
    )


@pytest.mark.asyncio
async def test_get_reviewer_submissions_success():
    db = AsyncMock()

    submissions_list = [
        Submission(
            title="Python Data Analysis",
            description="Pandas script for cleaning user data",
            code_content="import pandas as pd\ndf = pd.read_csv('data.csv')",
            language="python",
            submitter_id=101,
        ),
        Submission(
            title="JavaScript API Fetch",
            description="Asynchronous function to request endpoint data.",
            code_content="async function getData() { return await fetch('/api'); }",
            language="javascript",
            submitter_id=101,
        ),
    ]
    mock_result = MagicMock()
    mock_scalar = MagicMock()

    mock_result.scalars = MagicMock(return_value=mock_scalar)
    mock_scalar.all = MagicMock(return_value=submissions_list)

    db.execute = AsyncMock(return_value=mock_result)

    result = await get_reviewer_submissions(db, reviewer_id=101)

    assert isinstance(result, list)
    assert len(result) == 2
    assert result == submissions_list


@pytest.mark.asyncio
async def test_cancel_submission_not_found():
    db = AsyncMock()

    db.get = AsyncMock(return_value=None)

    with pytest.raises(HTTPException) as exc:
        await cancel_submission(db, submission_id=1, current_user_id=1)

    db.commit.assert_not_called()
    assert exc.value.status_code == 404
    assert exc.value.detail == "Submission not found"


@pytest.mark.asyncio
async def test_cancel_submission_success():
    db = AsyncMock()

    submission = Submission(
        title="JavaScript API Fetch",
        description="Asynchronous function to request endpoint data.",
        code_content="async function getData() { return await fetch('/api'); }",
        language="javascript",
        status="pending",
        submitter_id=101,
    )

    db.get = AsyncMock(return_value=submission)

    result = await cancel_submission(db, submission_id=101, current_user_id=101)

    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(submission)
    assert result.status == "cancelled"


@pytest.mark.asyncio
async def test_decline_submission_not_found():
    db = AsyncMock()

    db.get = AsyncMock(return_value=None)

    with pytest.raises(HTTPException) as exc:
        await decline_submission(db, submission_id=1, current_user_id=1)

    db.commit.assert_not_called()
    assert exc.value.status_code == 404
    assert exc.value.detail == "Submission not found"


@pytest.mark.asyncio
async def test_decline_submission_success():
    db = AsyncMock()

    submission = Submission(
        title="JavaScript API Fetch",
        description="Asynchronous function to request endpoint data.",
        code_content="async function getData() { return await fetch('/api'); }",
        language="javascript",
        status="pending",
        submitter_id=101,
        reviewer_id=101,
    )

    db.get = AsyncMock(return_value=submission)

    result = await decline_submission(db, submission_id=101, current_user_id=101)

    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(submission)
    assert result.status == "open"
