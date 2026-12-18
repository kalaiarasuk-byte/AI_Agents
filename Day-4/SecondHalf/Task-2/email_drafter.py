
import json
from pydantic import BaseModel, Field


class EmailDraft(BaseModel):
    subject: str = Field(min_length=5)
    body: str = Field(min_length=20)
    personalisation_points: list[str] = Field(min_length=1)


COMPANY_PITCH = (
    "We help businesses improve sales workflows, "
    "manage customer follow-ups, and streamline sales processes."
)


def create_email_draft(prospect, research_notes):
    if isinstance(research_notes, str):
        research_notes = json.loads(research_notes)

    company = prospect["company"]
    contact = prospect["contact_name"]

    news = research_notes.get("news", [])
    products = research_notes.get("products", [])
    pain_points = research_notes.get("pain_points", [])

    points = []

    if news:
        points.append(news[0])

    if products:
        points.append(products[0])

    if pain_points:
        points.append(pain_points[0])

    if not points:
        points = ["No company-specific research is available."]

    research_text = "\n".join(
        f"- {point}" for point in points
    )

    body = f"""Hi {contact},

I hope you are doing well.

I came across the following information about {company}:

{research_text}

{COMPANY_PITCH}

Would you be open to a short conversation?

Best regards,
Sales Team
"""

    return EmailDraft(
        subject=f"Sales workflow opportunities at {company}",
        body=body,
        personalisation_points=points
    )
