
import json

JSON_FILE = "data/company_data.json"

def search_company(name):
    with open(JSON_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if name in data.get("_no_result", []):
        return None

    result = data.get(name)

    if result is None:
        return None

    return {
        "company": name,
        "news": result["news"],
        "products": result["products"],
        "pain_points": result["pain_points"]
    }
