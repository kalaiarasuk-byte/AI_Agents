
import json
from pydantic import BaseModel, Field


# Structured output validation
class EmailDraft(BaseModel):
    subject: str = Field(min_length=5)
    body: str = Field(min_length=20)
    personalisation_points: list[str] = Field(min_length=1)


# Fixed company pitch
COMPANY_PITCH = (
    "We help businesses improve sales workflows, "
    "manage customer follow-ups, and streamline sales processes."
)


def create_email_draft(prospect, research_notes):

    contact_name = prospect["contact_name"]
    company = prospect["company"]
    industry = prospect["industry"]

    # Parse saved research notes
    if isinstance(research_notes, str):
        research_notes = json.loads(research_notes)

    # Extract only available research information
    news = research_notes.get("news", [])
    products = research_notes.get("products", [])
    pain_points = research_notes.get("pain_points", [])

    personalisation_points = []

    if news:
        personalisation_points.append(
            f"Company news: {news[0]}"
        )

    if products:
        personalisation_points.append(
            f"Product: {products[0]}"
        )

    if pain_points:
        personalisation_points.append(
            f"Business challenge: {pain_points[0]}"
        )

    # No research available
    if not personalisation_points:
        personalisation_points.append(
            f"Industry: {industry}"
        )

    # Build email using only supplied information
    research_text = "\n".join(
        f"- {point}" for point in personalisation_points
    )

    body = f"""Hi {contact_name},

I hope you are doing well.

I came across the following information about {company}:

{research_text}

{COMPANY_PITCH}

Would you be open to a short conversation to explore whether
our solution could be relevant to your business?

Best regards,
Sales Team
"""

    # Validate structured output
    draft = EmailDraft(
        subject=f"Exploring sales workflow opportunities at {company}",
        body=body,
        personalisation_points=personalisation_points
    )

    return draft
