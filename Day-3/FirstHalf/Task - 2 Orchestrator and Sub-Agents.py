
def research_agent(context):

    company = context["company"]

    print("\n[Research Agent] Working...")
    print("Researching:", company)

    # Mock research data for assignment demonstration
    research = {
        "company": company,
        "industry": "Business Software / Technology",
        "target_audience": "Small and medium businesses",
        "possible_challenge": (
            "Managing customer information and sales activities "
            "efficiently"
        ),
        "potential_solution": (
            "A centralized customer management and sales platform"
        )
    }

    return research


def draft_agent(context):

    print("\n[Draft Agent] Working...")

    # Receives only research output and product information
    company = context["company"]
    research = context["research"]
    product = context["product"]

    draft = f"""
Subject: Improve Your Sales Workflow with {product}

Hello {company} Team,

We understand that businesses need efficient ways to
manage customer information and sales activities.

Our {product} can help your team organize customer
details and improve sales workflow management.

We would be happy to discuss how our solution
could support your business goals.

Would you be available for a short meeting?

Best Regards,
Sales Team
"""

    return {
        "company": company,
        "email_draft": draft,
        "research_used": research["industry"]
    }


def review_agent(context):

    print("\n[Review Agent] Working...")

    # Receives only the draft and review criteria
    draft = context["email_draft"]
    criteria = context["criteria"]

    checks = {
        "subject_present": "Subject:" in draft,
        "greeting_present": "Hello" in draft,
        "meeting_request_present": "meeting" in draft.lower(),
        "closing_present": "Best Regards" in draft
    }

    approved = all(checks.values())

    review = {
        "status": "APPROVED" if approved else "NEEDS REVISION",
        "checks": checks,
        "suggestion": (
            "Email is clear and professional."
            if approved
            else "Please revise the email using the review criteria."
        ),
        "criteria_used": criteria
    }

    return review


def orchestrator(goal):

    print("\n===================================")
    print("ORCHESTRATOR STARTED")
    print("Goal:", goal)
    print("===================================")

    # Extract company name from goal
    company = goal.replace(
        "Prepare an outreach brief for company",
        ""
    ).strip()

    if not company:
        company = "Acme"

    plan = [
        {
            "step": 1,
            "task": "Research company information",
            "agent": "Research Agent"
        },
        {
            "step": 2,
            "task": "Draft outreach email",
            "agent": "Draft Agent"
        },
        {
            "step": 3,
            "task": "Review outreach email",
            "agent": "Review Agent"
        }
    ]

    print("\nORCHESTRATOR PLAN")

    for item in plan:
        print(
            f'{item["step"]}. {item["task"]} '
            f'-> {item["agent"]}'
        )

   
    research_context = {
        "company": company
    }

    research_result = research_agent(research_context)

    draft_context = {
        "company": company,
        "research": research_result,
        "product": "Customer Management Platform"
    }

    draft_result = draft_agent(draft_context)

    
    review_context = {
        "email_draft": draft_result["email_draft"],
        "criteria": [
            "Professional tone",
            "Clear purpose",
            "Meeting request",
            "Proper closing"
        ]
    }

    review_result = review_agent(review_context)

   
    print("\n===================================")
    print("COLLECTING SUB-AGENT OUTPUTS")
    print("===================================")

    final_brief = {
        "company": company,
        "research": research_result,
        "email_draft": draft_result["email_draft"],
        "review": review_result
    }

   
    print("\n========== FINAL OUTREACH BRIEF ==========")

    print("\nCompany:", final_brief["company"])

    print("\nCompany Research:")
    print("Industry:", research_result["industry"])
    print("Target Audience:", research_result["target_audience"])
    print("Business Challenge:", research_result["possible_challenge"])
    print("Proposed Solution:", research_result["potential_solution"])

    print("\nOutreach Email:")
    print(draft_result["email_draft"])

    print("\nReview Status:", review_result["status"])
    print("Review Checks:", review_result["checks"])
    print("Review Suggestion:", review_result["suggestion"])

    print("\n===================================")
    print("ORCHESTRATOR COMPLETED")
    print("===================================")

    return final_brief




if __name__ == "__main__":

    goal = "Prepare an outreach brief for company Acme"

    result = orchestrator(goal)
