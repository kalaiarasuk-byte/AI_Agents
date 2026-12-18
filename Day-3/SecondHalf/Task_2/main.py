
from prospect_reader import read_prospects
from tool_registry import execute_tool


def main():
    print("===== SALES OUTREACH AGENT =====\n")

    # Step 1: Read and validate prospects CSV
    prospects = read_prospects()

    print("\n===== VALID PROSPECTS =====")

    for prospect in prospects:
        print(
            prospect["company"],
            "-",
            prospect["contact_name"],
            "-",
            prospect["email"]
        )

    # Step 2: Execute mock company search
    print("\n===== COMPANY SEARCH =====")

    result = execute_tool(
        "search_company",
        {"name": "Acme"}
    )

    print("search_company('Acme') ->")
    print(result)

    # Step 3: Display registered tool risk
    print("\n===== TOOL REGISTRY =====")
    print("Tool: search_company")
    print("Risk Level: READ")


if __name__ == "__main__":
    main()
