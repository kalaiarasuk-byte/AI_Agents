
import json

JSON_FILE = "data/company_data.json"


def search_company(name):
    with open(JSON_FILE, "r", encoding="utf-8") as file:
        company_data = json.load(file)

    # Simulate a company with no search result
    if name in company_data.get("_no_result", []):
        return None

    # Use company-specific data if available
    result = company_data.get(name)

    # Otherwise use default mock research data
    if result is None:
        result = company_data.get("_default")

    if result is None:
        return None

    return {
        "company": name,
        "news": result["news"],
        "products": result["products"],
        "pain_points": result["pain_points"]
    }
