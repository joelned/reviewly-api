import resend
from html import escape
from fastapi import BackgroundTasks
from app.config import settings

resend.api_key = settings.resend_api_key


class EmailService:
    def __init__(self, background_tasks: BackgroundTasks):
        self.background_tasks = background_tasks

    def _queue_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str,
    ):
        params: resend.Emails.SendParams = {
            "from": settings.resend_from_email,
            "to": [to_email],
            "subject": subject,
            "html": html_content,
            "text": text_content,
        }

        self.background_tasks.add_task(resend.Emails.send, params)

    def _build_submission_email(
        self,
        *,
        email_title: str,
        eyebrow: str,
        heading: str,
        intro: str,
        primary_label: str,
        primary_value: str,
        secondary_label: str,
        secondary_value: str,
        status_text: str,
        note_text: str,
        status_class: str = "meta",
        note_class: str = "warning",
    ) -> tuple[str, str]:
        safe_email_title = escape(email_title)
        safe_eyebrow = escape(eyebrow)
        safe_heading = escape(heading)
        safe_intro = escape(intro)
        safe_primary_label = escape(primary_label)
        safe_primary_value = escape(primary_value)
        safe_secondary_label = escape(secondary_label)
        safe_secondary_value = escape(secondary_value)
        safe_status_text = escape(status_text)
        safe_note_text = escape(note_text)

        html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>{safe_email_title} - Reviewly</title>
        <style>
            body {{
                margin: 0;
                padding: 0;
                background-color: #0a0a0a;
                color: #f5f5f5;
                font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            }}

            .wrapper {{
                width: 100%;
                padding: 32px 16px;
                background:
                    radial-gradient(circle at top, rgba(59, 130, 246, 0.16), transparent 30%),
                    radial-gradient(circle at bottom right, rgba(34, 197, 94, 0.08), transparent 24%),
                    linear-gradient(180deg, rgba(255, 255, 255, 0.015), rgba(255, 255, 255, 0));
                background-color: #0a0a0a;
            }}

            .shell {{
                max-width: 640px;
                margin: 0 auto;
            }}

            .brand {{
                text-align: center;
                margin-bottom: 18px;
            }}

            .brand-mark {{
                width: 56px;
                height: 56px;
                margin: 0 auto 14px;
                border-radius: 18px;
                background: rgba(59, 130, 246, 0.14);
                border: 1px solid rgba(59, 130, 246, 0.22);
                color: #3b82f6;
                font-size: 22px;
                font-weight: 700;
                line-height: 56px;
                font-family: "JetBrains Mono", Consolas, monospace;
                box-shadow: 0 0 0 1px rgba(59,130,246,0.18), 0 18px 50px rgba(8,15,36,0.45);
            }}

            .brand-name {{
                color: #f5f5f5;
                font-size: 24px;
                font-weight: 600;
                letter-spacing: -0.02em;
                margin: 0;
            }}

            .brand-copy {{
                color: #a1a1aa;
                font-size: 14px;
                margin: 6px 0 0;
            }}

            .card {{
                background-color: rgba(17, 17, 17, 0.96);
                border: 1px solid #262626;
                border-radius: 24px;
                padding: 32px;
                box-shadow: 0 16px 40px rgba(0, 0, 0, 0.28);
            }}

            .eyebrow {{
                display: inline-block;
                margin-bottom: 14px;
                color: rgba(59, 130, 246, 0.9);
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 0.28em;
                text-transform: uppercase;
                font-family: "JetBrains Mono", Consolas, monospace;
            }}

            h1 {{
                margin: 0 0 12px;
                color: #f5f5f5;
                font-size: 28px;
                line-height: 1.2;
                font-weight: 700;
                letter-spacing: -0.03em;
            }}

            p {{
                margin: 0 0 16px;
                color: #d4d4d8;
                font-size: 15px;
                line-height: 1.7;
            }}

            .detail-block {{
                margin: 18px 0 0;
                padding: 18px 20px;
                border-radius: 18px;
                border: 1px solid rgba(59, 130, 246, 0.3);
                background: linear-gradient(180deg, rgba(59, 130, 246, 0.12), rgba(59, 130, 246, 0.05));
                box-shadow: inset 0 1px 0 rgba(255,255,255,0.03);
            }}

            .detail-label {{
                margin: 0 0 10px;
                color: #a1a1aa;
                font-size: 11px;
                letter-spacing: 0.24em;
                text-transform: uppercase;
                font-family: "JetBrains Mono", Consolas, monospace;
            }}

            .detail-value {{
                margin: 0;
                color: #f5f5f5;
                font-size: 20px;
                line-height: 1.4;
                font-weight: 700;
                letter-spacing: -0.02em;
            }}

            .meta {{
                margin-top: 18px;
                padding: 14px 16px;
                border-radius: 16px;
                background-color: rgba(34, 197, 94, 0.08);
                border: 1px solid rgba(34, 197, 94, 0.18);
                color: #bbf7d0;
                font-size: 14px;
            }}

            .notice {{
                margin-top: 18px;
                padding: 14px 16px;
                border-radius: 16px;
                background-color: rgba(59, 130, 246, 0.08);
                border: 1px solid rgba(59, 130, 246, 0.18);
                color: #bfdbfe;
                font-size: 14px;
            }}

            .warning {{
                margin-top: 18px;
                padding: 14px 16px;
                border-radius: 16px;
                background-color: rgba(239, 68, 68, 0.08);
                border: 1px solid rgba(239, 68, 68, 0.18);
                color: #fca5a5;
                font-size: 14px;
                line-height: 1.6;
            }}

            .footer {{
                margin-top: 18px;
                color: #71717a;
                font-size: 12px;
                text-align: center;
                line-height: 1.6;
            }}

            .footer a {{
                color: #93c5fd;
                text-decoration: none;
            }}

            @media only screen and (max-width: 600px) {{
                .card {{
                    padding: 24px;
                    border-radius: 20px;
                }}

                h1 {{
                    font-size: 24px;
                }}

                .detail-value {{
                    font-size: 18px;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="wrapper">
            <div class="shell">
                <div class="brand">
                    <div class="brand-mark">R</div>
                    <p class="brand-name">Reviewly</p>
                    <p class="brand-copy">Structured async code review for engineering teams.</p>
                </div>

                <div class="card">
                    <div class="eyebrow">{safe_eyebrow}</div>
                    <h1>{safe_heading}</h1>
                    <p>{safe_intro}</p>

                    <div class="detail-block">
                        <p class="detail-label">{safe_primary_label}</p>
                        <p class="detail-value">{safe_primary_value}</p>
                    </div>

                    <div class="detail-block">
                        <p class="detail-label">{safe_secondary_label}</p>
                        <p class="detail-value">{safe_secondary_value}</p>
                    </div>

                    <div class="{status_class}">
                        {safe_status_text}
                    </div>

                    <div class="{note_class}">
                        {safe_note_text}
                    </div>
                </div>

                <div class="footer">
                    <p>&copy; 2026 Reviewly. All rights reserved.</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

        text_content = f"""Reviewly

{heading}

{intro}

{primary_label}: {primary_value}
{secondary_label}: {secondary_value}

{status_text}

{note_text}

© 2026 Reviewly
"""

        return html_content, text_content

    async def send_verification_code(self, to_email: str, username: str, code: str):
        html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Verify your email - Reviewly</title>
        <style>
            body {{
                margin: 0;
                padding: 0;
                background-color: #0a0a0a;
                color: #f5f5f5;
                font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            }}

            .wrapper {{
                width: 100%;
                padding: 32px 16px;
                background:
                    radial-gradient(circle at top, rgba(59, 130, 246, 0.16), transparent 30%),
                    radial-gradient(circle at bottom right, rgba(34, 197, 94, 0.08), transparent 24%),
                    linear-gradient(180deg, rgba(255, 255, 255, 0.015), rgba(255, 255, 255, 0));
                background-color: #0a0a0a;
            }}

            .shell {{
                max-width: 640px;
                margin: 0 auto;
            }}

            .brand {{
                text-align: center;
                margin-bottom: 18px;
            }}

            .brand-mark {{
                width: 56px;
                height: 56px;
                margin: 0 auto 14px;
                border-radius: 18px;
                background: rgba(59, 130, 246, 0.14);
                border: 1px solid rgba(59, 130, 246, 0.22);
                color: #3b82f6;
                font-size: 22px;
                font-weight: 700;
                line-height: 56px;
                font-family: "JetBrains Mono", Consolas, monospace;
                box-shadow: 0 0 0 1px rgba(59,130,246,0.18), 0 18px 50px rgba(8,15,36,0.45);
            }}

            .brand-name {{
                color: #f5f5f5;
                font-size: 24px;
                font-weight: 600;
                letter-spacing: -0.02em;
                margin: 0;
            }}

            .brand-copy {{
                color: #a1a1aa;
                font-size: 14px;
                margin: 6px 0 0;
            }}

            .card {{
                background-color: rgba(17, 17, 17, 0.96);
                border: 1px solid #262626;
                border-radius: 24px;
                padding: 32px;
                box-shadow: 0 16px 40px rgba(0, 0, 0, 0.28);
            }}

            .eyebrow {{
                display: inline-block;
                margin-bottom: 14px;
                color: rgba(59, 130, 246, 0.9);
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 0.28em;
                text-transform: uppercase;
                font-family: "JetBrains Mono", Consolas, monospace;
            }}

            h1 {{
                margin: 0 0 12px;
                color: #f5f5f5;
                font-size: 28px;
                line-height: 1.2;
                font-weight: 700;
                letter-spacing: -0.03em;
            }}

            p {{
                margin: 0 0 16px;
                color: #d4d4d8;
                font-size: 15px;
                line-height: 1.7;
            }}

            .code-block {{
                margin: 28px 0 20px;
                padding: 22px 20px;
                text-align: center;
                border-radius: 18px;
                border: 1px solid rgba(59, 130, 246, 0.3);
                background: linear-gradient(180deg, rgba(59, 130, 246, 0.12), rgba(59, 130, 246, 0.05));
                box-shadow: inset 0 1px 0 rgba(255,255,255,0.03);
            }}

            .code-label {{
                margin: 0 0 10px;
                color: #a1a1aa;
                font-size: 11px;
                letter-spacing: 0.24em;
                text-transform: uppercase;
                font-family: "JetBrains Mono", Consolas, monospace;
            }}

            .code {{
                margin: 0;
                color: #f5f5f5;
                font-size: 40px;
                line-height: 1;
                font-weight: 700;
                letter-spacing: 0.32em;
                text-indent: 0.32em;
                font-family: "JetBrains Mono", Consolas, monospace;
            }}

            .meta {{
                margin-top: 18px;
                padding: 14px 16px;
                border-radius: 16px;
                background-color: rgba(34, 197, 94, 0.08);
                border: 1px solid rgba(34, 197, 94, 0.18);
                color: #bbf7d0;
                font-size: 14px;
            }}

            .warning {{
                margin-top: 18px;
                padding: 14px 16px;
                border-radius: 16px;
                background-color: rgba(239, 68, 68, 0.08);
                border: 1px solid rgba(239, 68, 68, 0.18);
                color: #fca5a5;
                font-size: 14px;
                line-height: 1.6;
            }}

            .footer {{
                margin-top: 18px;
                color: #71717a;
                font-size: 12px;
                text-align: center;
                line-height: 1.6;
            }}

            .footer a {{
                color: #93c5fd;
                text-decoration: none;
            }}

            @media only screen and (max-width: 600px) {{
                .card {{
                    padding: 24px;
                    border-radius: 20px;
                }}

                h1 {{
                    font-size: 24px;
                }}

                .code {{
                    font-size: 32px;
                    letter-spacing: 0.24em;
                    text-indent: 0.24em;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="wrapper">
            <div class="shell">
                <div class="brand">
                    <div class="brand-mark">R</div>
                    <p class="brand-name">Reviewly</p>
                    <p class="brand-copy">Structured async code review for engineering teams.</p>
                </div>

                <div class="card">
                    <div class="eyebrow">Email Verification</div>
                    <h1>Verify your email, {username}</h1>
                    <p>Use the 6-digit code below to finish signing in and secure your Reviewly workspace.</p>

                    <div class="code-block">
                        <p class="code-label">Verification Code</p>
                        <p class="code">{code}</p>
                    </div>

                    <div class="meta">
                        This code expires in <strong>15 minutes</strong>.
                    </div>

                    <div class="warning">
                        For your security, never share this code with anyone. Reviewly support will never ask for it.
                    </div>

                    <p style="margin-top: 24px;">
                        If you did not request this email, you can safely ignore it.
                    </p>
                </div>

                <div class="footer">
                    <p>&copy; 2026 Reviewly. All rights reserved.</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

        text_content = f"""Reviewly

Verify your email, {username}.

Use this 6-digit code to finish signing in to your Reviewly workspace:

{code}

This code expires in 15 minutes.

For your security, never share this code with anyone.
Reviewly support will never ask for it.

If you did not request this email, you can safely ignore it.

© 2026 Reviewly
"""

        self._queue_email(
            to_email=to_email,
            subject="Your verification code - Reviewly",
            html_content=html_content,
            text_content=text_content,
        )

    async def send_submission_accepted_email(
        self,
        to_email: str,
        submitter_name: str,
        submission_title: str,
        reviewer_name: str,
    ):
        html_content, text_content = self._build_submission_email(
            email_title="Submission accepted",
            eyebrow="Submission Accepted",
            heading=f"Your submission was accepted, {submitter_name}",
            intro=f"{reviewer_name} has accepted your submission and is ready to continue the review.",
            primary_label="Submission",
            primary_value=submission_title,
            secondary_label="Reviewer",
            secondary_value=reviewer_name,
            status_text="Your submission is now active under this reviewer.",
            note_text="No further action is needed from you right now. We will notify you when the review progresses.",
            status_class="meta",
            note_class="notice",
        )

        self._queue_email(
            to_email=to_email,
            subject=f"Your submission was accepted by {reviewer_name} - Reviewly",
            html_content=html_content,
            text_content=text_content,
        )

    async def send_submission_declined_email(
        self,
        to_email: str,
        submitter_name: str,
        submission_title: str,
        reviewer_name: str,
    ):
        html_content, text_content = self._build_submission_email(
            email_title="Submission declined",
            eyebrow="Submission Declined",
            heading=f"Your submission was declined, {submitter_name}",
            intro=f"{reviewer_name} declined this submission.",
            primary_label="Submission",
            primary_value=submission_title,
            secondary_label="Reviewer",
            secondary_value=reviewer_name,
            status_text="This reviewer will not continue with this submission.",
            note_text="Please return to Reviewly and choose another reviewer to continue your request.",
            status_class="warning",
            note_class="notice",
        )

        self._queue_email(
            to_email=to_email,
            subject=f"Your submission was declined by {reviewer_name} - Reviewly",
            html_content=html_content,
            text_content=text_content,
        )

    async def send_submission_canceled_by_submitter_email(
        self,
        to_email: str,
        reviewer_name: str,
        submission_title: str,
        submitter_name: str,
    ):
        html_content, text_content = self._build_submission_email(
            email_title="Submission canceled",
            eyebrow="Submission Canceled",
            heading=f"Submission canceled, {reviewer_name}",
            intro=f"{submitter_name} canceled a submission that had been sent to you for review.",
            primary_label="Submission",
            primary_value=submission_title,
            secondary_label="Submitter",
            secondary_value=submitter_name,
            status_text="This submission is no longer active in Reviewly.",
            note_text="No further action is required from you.",
            status_class="warning",
            note_class="notice",
        )

        self._queue_email(
            to_email=to_email,
            subject=f"Submission canceled by {submitter_name} - Reviewly",
            html_content=html_content,
            text_content=text_content,
        )
