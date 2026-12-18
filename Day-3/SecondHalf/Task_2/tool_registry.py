
from tools.search_tool import search_company

tool_registry = {
    "search_company": {
        "fn": search_company,
        "risk": "READ",
        "description": "Search company news, products and pain points"
    }
}


def execute_tool(tool_name, args):
    if tool_name not in tool_registry:
        return {"error": f"Unknown tool: {tool_name}"}

    tool = tool_registry[tool_name]

    if tool["risk"] == "READ":
        return tool["fn"](**args)

    return {"error": "Unsupported risk level"}
