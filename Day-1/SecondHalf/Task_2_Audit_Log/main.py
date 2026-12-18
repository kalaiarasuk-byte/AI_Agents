
from agent import run_agent
from audit_logger import get_run


def main():

    print("=" * 55)
    print("MULTI-STEP SALES OUTREACH AGENT")
    print("AUDIT LOG TESTING")
    print("=" * 55)

    tasks = [
        {
            "task": "Research Acme company",
            "company": "Acme",
            "email": "john@acme.com"
        },
        {
            "task": "Research Zoho company",
            "company": "Zoho",
            "email": "raj@zoho.com"
        },
        {
            "task": "Research Acme products",
            "company": "Acme",
            "email": "test@example.com"
        }
    ]

    run_ids = []

    for item in tasks:

        run_id = run_agent(
            item["task"],
            item["company"],
            item["email"]
        )

        run_ids.append(run_id)

    print("\n" + "=" * 55)
    print("AUDIT VERIFICATION")
    print("=" * 55)

    for run_id in run_ids:

        records = get_run(run_id)

        print(
            f"Run {run_id}: "
            f"{len(records)} steps stored"
        )

    print("\nFIRST RUN COMPLETE AUDIT TRAIL")

    get_run(run_ids[0])


if __name__ == "__main__":
    main()
