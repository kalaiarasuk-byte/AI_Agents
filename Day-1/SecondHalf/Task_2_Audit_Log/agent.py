
import uuid

from tools.search_tool import search_company
from audit_logger import log_step


def run_agent(task, company, contact_email):

    run_id = str(uuid.uuid4())[:8]

    print(f"\nStarting Agent Run: {run_id}")
    print("Task:", task)

    # Step 1: Company research
    thought = f"I need to research {company}."

    action = "search_company"

    action_input = {
        "name": company,
        "contact_email": contact_email,
        "api_key": "sk-EXAMPLE_SECRET_123456"
    }

    print("\nStep 1")
    print("Thought:", thought)
    print("Action:", action)

    # Execute search tool
    observation = search_company(company)

    print("Observation:", observation)

    # Store audit record
    log_step(
        run_id=run_id,
        step=1,
        thought=thought,
        action=action,
        action_input=action_input,
        observation=observation,
        tokens=120
    )

    # Step 2: Generate summary
    thought = "I will prepare a summary from the research."

    action = "generate_summary"

    action_input = {
        "company": company
    }

    observation = {
        "summary": (
            f"Research completed for {company}. "
            "Company information collected."
        ),
        "status": "completed"
    }

    print("\nStep 2")
    print("Thought:", thought)
    print("Action:", action)
    print("Observation:", observation)

    log_step(
        run_id=run_id,
        step=2,
        thought=thought,
        action=action,
        action_input=action_input,
        observation=observation,
        tokens=80
    )

    print("\nAgent run completed:", run_id)

    return run_id
