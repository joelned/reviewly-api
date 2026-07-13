import os
import resend
from fastapi import BackgroundTasks
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.config import settings
import logging

resend.api_key = settings.resend_api_key

logger = logging.getLogger(__name__)

TEMPLATE_DIR = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "templates", "emails")
)

env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"]),
)


class EmailService:
    def _queue_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str,
        background_tasks: BackgroundTasks,
    ):
        params: resend.Emails.SendParams = {
            "from": settings.resend_from_email,
            "to": [to_email],
            "subject": subject,
            "html": html_content,
            "text": text_content,
        }

        background_tasks.add_task(self._send_email_task(params))

    async def _send_email_task(self, params):
        try:
            await resend.Emails.send_async(params)
            logger.info(
                "Email sent successfully",
                extra={"to": params["to"], "subject": params["subject"]},
            )
        except Exception as e:
            logger.error(
                "Email sending failed",
                extra={
                    "to": params["to"],
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                },
            )

    def _render(self, template_name: str, **kwargs) -> str:
        template = env.get_template(template_name)
        return template.render(**kwargs)

    async def send_verification_code(
        self, to_email: str, username: str, code: str, background_tasks: BackgroundTasks
    ):
        html_content = self._render(
            "verification_code.html",
            username=username,
            code=code,
        )

        text_content = self._render(
            "verification_code.txt",
            username=username,
            code=code,
        )

        self._queue_email(
            to_email=to_email,
            subject="Your verification code - Reviewly",
            html_content=html_content,
            text_content=text_content,
            background_tasks=background_tasks,
        )

    def _build_submission_status_context(
        self,
        status_type: str,
        submitter_name: str,
        submission_title: str,
        reviewer_name: str,
    ) -> dict:

        base_context = {
            "primary_label": "Submission",
            "primary_value": submission_title,
            "note_class": "notice",  # Default value
        }

        if status_type == "accepted":
            specific = {
                "email_title": "Submission accepted",
                "eyebrow": "Submission Accepted",
                "heading": f"Your submission was accepted, {submitter_name}",
                "intro": f"{reviewer_name} has accepted your submission.",
                "secondary_label": "Reviewer",
                "secondary_value": reviewer_name,
                "status_text": "Your submission is now active under this reviewer.",
                "status_class": "meta",  # Green positive styling
                "note_text": "No further action is needed from you right now. We will notify you when the review progresses",
            }

        elif status_type == "declined":
            specific = {
                "email_title": "Submission declined",
                "eyebrow": "Submission Declined",
                "heading": f"Your submission was declined, {submitter_name}",
                "intro": f"{reviewer_name} declined this submission.",
                "secondary_label": "Reviewer",
                "secondary_value": reviewer_name,
                "status_text": "This reviewer will not continue with this submission",
                "status_class": "warning",  # Orange/yellow styling
                "note_text": "Please return to Reviewly and choose another reviewer to continue your request",
            }

        elif status_type == "canceled":
            specific = {
                "email_title": "Submission canceled",
                "eyebrow": "Submission Canceled",
                "heading": f"Submission canceled, {reviewer_name}",
                "intro": f"{submitter_name} canceled a submission that had been sent to you for review .",
                "secondary_label": "Submitter",
                "secondary_value": submitter_name,
                "status_text": "This submission is no longer active in Reviewly.",
                "status_class": "warning.",
                "note_text": "No further action is required from you.",
            }
        else:
            raise ValueError(f"Unknown status_type: {status_type}")

        return {**base_context, **specific}

    async def send_submission_accepted_email(
        self,
        to_email: str,
        submitter_name: str,
        submission_title: str,
        reviewer_name: str,
        background_tasks: BackgroundTasks,
    ):
        context = self._build_submission_status_context(
            "accepted", submitter_name, submission_title, reviewer_name
        )

        html_content = self._render("submission_status.html", **context)
        text_content = self._render("submission_status.txt", **context)

        self._queue_email(
            to_email=to_email,
            subject=f"Your submission was accepted by {reviewer_name} - Reviewly",
            html_content=html_content,
            text_content=text_content,
            background_tasks=background_tasks,
        )

    async def send_submission_declined_email(
        self,
        to_email: str,
        submitter_name: str,
        submission_title: str,
        reviewer_name: str,
        background_tasks: BackgroundTasks,
    ):
        context = self._build_submission_status_context(
            "declined", submitter_name, submission_title, reviewer_name
        )

        html_content = self._render("submission_status.html", **context)
        text_content = self._render("submission_status.txt", **context)

        self._queue_email(
            to_email=to_email,
            subject=f"Your submission was declined by {reviewer_name} - Reviewly",
            html_content=html_content,
            text_content=text_content,
            background_tasks=background_tasks,
        )

    async def send_submission_canceled_by_submitter_email(
        self,
        to_email: str,
        reviewer_name: str,
        submission_title: str,
        submitter_name: str,
        background_tasks: BackgroundTasks,
    ):
        context = self._build_submission_status_context(
            "canceled", submitter_name, submission_title, reviewer_name
        )

        html_content = self._render("submission_status.html", **context)
        text_content = self._render("submission_status.txt", **context)

        self._queue_email(
            to_email=to_email,
            subject=f"Submission canceled by {submitter_name} - Reviewly",
            html_content=html_content,
            text_content=text_content,
            background_tasks=background_tasks,
        )
