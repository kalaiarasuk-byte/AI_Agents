


def search_company(name):
    return f"Company search result for: {name}"


def get_weather(city):
    return f"Weather information for: {city}"



import ast
import operator

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = safe_eval(node.left)
        right = safe_eval(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent too large")

        return OPERATORS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](safe_eval(node.operand))

    raise ValueError("Invalid mathematical expression")


def calculate(expression):
    try:
        tree = ast.parse(expression, mode="eval")
        return safe_eval(tree.body)
    except (ValueError, TypeError, ZeroDivisionError) as e:
        return f"Calculation error: {e}"


def send_email(to, body):
    return f"Mock email prepared for {to}: {body}"


tool_registry = {

    "search_company": {
        "fn": search_company,
        "schema": {
            "name": "search_company",
            "description": "Search for a company",
            "parameters": {
                "name": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": False
    },

    "get_weather": {
        "fn": get_weather,
        "schema": {
            "name": "get_weather",
            "description": "Get weather information",
            "parameters": {
                "city": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": False
    },

    "calculate": {
        "fn": calculate,
        "schema": {
            "name": "calculate",
            "description": "Perform mathematical calculations",
            "parameters": {
                "expression": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": False
    },

    "send_email": {
        "fn": send_email,
        "schema": {
            "name": "send_email",
            "description": "Send an email",
            "parameters": {
                "to": {
                    "type": "string",
                    "required": True
                },
                "body": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": True
    }
}



def get_tool_schemas():
    schemas = []

    for name, tool in tool_registry.items():
        schemas.append(tool["schema"])

    return schemas




def execute_tool(name, args):

    # Check tool exists
    if name not in tool_registry:
        return "Error: unknown tool"

    tool = tool_registry[name]

    
    required_args = [
        key
        for key, value in tool["schema"]["parameters"].items()
        if value["required"]
    ]

    for arg in required_args:
        if arg not in args:
            return f"Error: missing required argument '{arg}'"

    
    if tool["requires_approval"]:
        return "Approval required before executing this tool"

    
    try:
        return tool["fn"](**args)
    except TypeError as e:
        return f"Error: invalid arguments - {e}"


print("Registered tools:", ", ".join(tool_registry.keys()),
      "(send_email approval required)")

print("\nTool schemas:")
print(get_tool_schemas())

print("\nTesting tools:")

print(execute_tool("search_company", {"name": "Google"}))

print(execute_tool("get_weather", {"city": "Chennai"}))

print(execute_tool("calculate", {"expression": "10 + 20 * 2"}))

print(execute_tool("send_email", {
    "to": "test@gmail.com",
    "body": "Hello!"
}))

print(execute_tool("delete_all", {}))
