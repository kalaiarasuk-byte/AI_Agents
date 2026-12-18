
import ast
import operator


MAX_ITERATIONS = 8


def search_company(name):
    companies = {
        "Zoho": {
            "employees": 18000
        }
    }

    return companies.get(name, None)


def calculate(expression):

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
            return allowed_operators[type(node.op)](
                evaluate(node.left),
                evaluate(node.right)
            )

        raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")
    return evaluate(tree.body)


tool_registry = {
    "search_company": search_company,
    "calculate": calculate
}


def llm(messages):

    task = messages[0]["content"]

    observations = [
        msg for msg in messages
        if msg["role"] == "observation"
    ]


    if "Zoho" in task:

        if len(observations) == 0:
            return {
                "thought": "First, I need to find Zoho's employee count.",
                "action": "search_company",
                "args": {"name": "Zoho"}
            }

        if len(observations) == 1:
            employees = observations[0]["content"]["employees"]

            return {
                "thought": "Now I will calculate 15% of the employees.",
                "action": "calculate",
                "args": {
                    "expression": f"{employees}*0.15"
                }
            }

        result = observations[-1]["content"]

        return {
            "thought": "The calculation is complete.",
            "final": f"15% of Zoho's employees is {result}."
        }

    return {
        "thought": "I am still trying to find the requested information.",
        "action": "search_company",
        "args": {"name": "Unknown Company"}
    }


def agent_loop(task):

    messages = [
        {"role": "user", "content": task}
    ]

    iterations = 0

    print("\nUser Task:", task)
    print("=" * 50)

    while iterations < MAX_ITERATIONS:

        iterations += 1

        # Get LLM response
        response = llm(messages)

        print(f"\nStep {iterations}:")

        print("Thought:", response["thought"])

        # Check final answer
        if "final" in response:
            print("Final answer:", response["final"])
            return response["final"]

        # Parse action
        tool_name = response["action"]
        args = response["args"]

        print(f"Action: {tool_name}({args})")

        # Check tool exists
        if tool_name not in tool_registry:
            observation = {
                "error": "Unknown tool",
                "terminal": True
            }
        else:
            result = tool_registry[tool_name](**args)

            # Terminal signal
            if result is None:
                observation = {
                    "error": "No result found",
                    "terminal": True
                }
            else:
                observation = result

        print("Observation:", observation)

        # Save observation
        messages.append({
            "role": "observation",
            "content": observation
        })

        # Stop if terminal
        if isinstance(observation, dict) and observation.get("terminal"):
            print("Agent stopped: Terminal signal received.")
            return observation

    print("\nAgent stopped: Maximum iterations reached.")
    return None


agent_loop(
    "Find the size of company Zoho (mock) "
    "and calculate 15% of its employee count"
)


agent_loop(
    "Find information about an unknown company"
)
